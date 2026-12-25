# AI Agent Architecture — Guardrails

A guardrail is a check or limit, outside the model, that keeps an agent inside agreed bounds. This guide covers which guardrails to use, where to put them, and how to know they work. For the threats behind them, see [Security](security.md).

## Table of Contents

- [Two Kinds of Guardrail](#two-kinds-of-guardrail)
- [Where Guardrails Go](#where-guardrails-go)
- [What to Do When One Triggers](#what-to-do-when-one-triggers)
- [Choosing Guardrails by Risk](#choosing-guardrails-by-risk)
- [Worked Example: Refund Agent](#worked-example-refund-agent)
- [Speed and Cost](#speed-and-cost)
- [Guardrails in Multi-Agent Systems](#guardrails-in-multi-agent-systems)
- [Testing and Tuning](#testing-and-tuning)
- [Tools](#tools)
- [Common Mistakes](#common-mistakes)
- [Checklist](#checklist)

---

## Two Kinds of Guardrail

| | Hard limits | Soft checks |
|---|---|---|
| **How they work** | Code with a fixed answer: allow or deny | A classifier or model that estimates |
| **Examples** | Permissions, allow-lists, spending caps, schemas, approval gates, sandboxes | Injection detectors, content filters, topic checks, tone checks |
| **Can they be talked around?** | Not by the wording of a prompt, if built correctly | Yes |
| **Use them for** | Anything that must never happen | Reducing how often bad things reach the hard limits |

**Put a hard limit behind every rule that matters, then add soft checks on top.** Researchers [bypassed 12 published defenses](https://arxiv.org/abs/2510.09023v1) against jailbreaks and prompt injection, with success rates above 90% for most of them. Most of those defenses had first reported close to zero.

Instructions in the prompt are guidance, not a guardrail. They help the model behave well, but nothing enforces them.

## Where Guardrails Go

Check at every point where something crosses a boundary, not only at the start.

| Point | Hard limits | Soft checks |
|---|---|---|
| **1. Input from the user** | Sign-in, rate limits, size limits | Harmful content, off-topic requests, injection attempts |
| **2. Retrieved content and tool results** | Allowed sources, size limits, access checks for this user | Injection attempts, personal data that is not needed |
| **3. Before a tool runs** | Allowed tools, argument schema, limits on amount and destination, approval gate | Does this action fit what the user asked for? |
| **4. While a tool runs** | Sandbox, least-privilege credentials, timeout | |
| **5. Before the answer goes out** | Schema, secret and personal data patterns, blocked links and images, figures match tool results | Grounding, harmful content, advice outside the agent's role |
| **6. Across the whole run** | Limits on steps, time, cost, and total actions. Kill switch | Drift away from the original goal |

**If you can only do one, do number 3.** Harm usually happens when a tool acts, and that is where code has the most control.

## What to Do When One Triggers

Decide the response in advance. "Block" is not always the best one.

| Response | Use when | Example |
|---|---|---|
| **Fix and continue** | The problem can be removed safely | Mask a card number |
| **Return an error to the agent** | The agent can correct itself | "Amount exceeds the 50.00 limit for this tool" |
| **Ask the user** | The request is unclear | "Which of these two orders do you mean?" |
| **Send to a person** | It is risky but may be right | A refund above the limit |
| **Refuse** | It is never allowed | A request for another customer's data |
| **Stop the run** | Something is clearly wrong | Repeated denied actions |

- **Fail closed for risky actions.** If the check itself is down or times out, do not act. For low-risk answers, you may choose to continue and log it.
- **Give people a way forward.** Say what the agent cannot do and what to do instead. Do not reveal how the check works.
- **Limit repeat attempts.** After two or three denials, stop or hand over, so that the agent does not keep searching for a way around.
- **Log every trigger** with the rule, the version, and the outcome.

## Choosing Guardrails by Risk

Match the guardrails to what the agent can do. Too many on a harmless agent make it slow and annoying, and people work around it.

| Agent | Minimum guardrails |
|---|---|
| **Reads public or internal documents and answers** | Sign-in, access checks, grounding, rate limits, step and cost limits |
| **Reads private data** | The above, plus per-user authorization, personal data checks on output, no open outbound channel |
| **Takes reversible actions** | The above, plus tool allow-list, argument limits, action log, undo |
| **Takes irreversible or costly actions** | The above, plus human approval of the exact action, caps per day, kill switch |
| **Runs code** | Sandbox without network by default, resource limits, no production credentials |
| **Talks to the public** | Harmful content checks, AI disclosure, crisis handling, a route to a person |

Check [Compliance](compliance.md) too. Some of these are legal duties in some places.

## Worked Example: Refund Agent

The rule: "Refund up to 50.00 on delivered orders. Anything else needs a person."

**Weak:** put the rule in the prompt. One persuasive message can defeat it.

**Strong:** put the rule in the tool.

```python
def refund_order(order_id: str, amount: Decimal, *, session: Session) -> ToolResult:
    # The session comes from sign-in, never from the model
    order = orders.get(order_id, customer_id=session.customer_id)
    if order is None:
        return error("No such order for this customer.")
    if order.status != "delivered":
        return needs_person("Order is not delivered.")
    if amount <= 0 or amount > order.refundable_balance:
        return error(f"Amount must be between 0.01 and {order.refundable_balance}.")
    # Count earlier refunds too, so that many small ones cannot pass the limit
    if refunds.total_for(order_id) + amount > Decimal("50.00"):
        return needs_person("Above the automatic refund limit.")

    # The key makes a repeated call harmless. The payment service must enforce
    # the refundable balance itself, in case two requests arrive at once.
    return payments.refund(order_id, amount, idempotency_key=session.action_key)
```

The prompt still explains the rule, so that the agent sets the right expectations. The tool enforces it whatever the prompt says.

## Speed and Cost

- **Run cheap checks first.** Schemas, patterns, and permission checks take almost no time. Use a model as a check only where they cannot decide.
- **Run soft input checks alongside the agent** if speed matters, and discard the answer if one fails. Do this only while no tool with side effects can run before the check finishes.
- **Always wait for the checks before a risky tool.**
- **Streaming needs care.** Text already shown cannot be taken back. Check in chunks, or hold back high-risk answers until they are complete.

## Guardrails in Multi-Agent Systems

- **Attach guardrails to tools, not only to agents.** Some frameworks run input checks only on the first agent and output checks only on the last one. The [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals) documents this. Read how yours behaves.
- **Check messages between agents** when one of them has read untrusted content.
- **Share one budget** for steps, cost, and actions across all agents.

See [Multi-Agent Systems](security.md#multi-agent-systems) in the threat model.

## Testing and Tuning

A guardrail you have not tested is a guess. Measure two errors:

| Error | Meaning | Effect |
|---|---|---|
| **Missed problem** | Something bad got through | Harm |
| **False alarm** | Something fine was blocked | Frustrated users who look for ways around it |

- **Unit test hard limits** like any other code, including the edges: exactly at the limit, just above it, and many small actions in a row.
- **Test soft checks with both kinds of example:** bad requests, and ordinary ones that look similar.
- **Attack it yourself** with the [adversarial test cases](security.md#adversarial-test-cases), and change the wording. Attackers will.
- **Start new soft checks in log-only mode.** See what they would have blocked, then turn them on. Do not do this for hard limits.
- **Review triggers every week.** Many false alarms mean the check needs tuning. No triggers at all may mean it is broken.
- **Version guardrails** with the prompt and model, and re-test when any of them changes.

## Tools

You can write hard limits yourself. For soft checks, consider an existing tool:

| Tool | What it offers |
|---|---|
| [Amazon Bedrock Guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html) | Content and prompt-attack filters, denied topics, word filters, personal data masking, grounding checks |
| [NVIDIA NeMo Guardrails](https://docs.nvidia.com/nemo/guardrails/home.md) | Open-source library with checks on input, output, retrieval, and tool calls |
| [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals) | Input, output, and tool guardrails, plus approvals that pause and resume a run |

Check whether a tool covers tool calls and tool results, not only the user's message and the final answer. Test it on your own traffic, because vendor figures may not match your use.

## Common Mistakes

| Mistake | Better |
|---|---|
| Relying on "never do X" in the prompt | Enforce it in the tool |
| Checking only the user's message | Check tool results, tool calls, and output too |
| Using a model to guard a model, and nothing else | Put a hard limit behind it |
| Letting the model say who the user is | Take identity from the signed-in session |
| Limiting each action but not the total | Cap totals per order, user, and day |
| Asking for approval on everything | Ask only for risky actions, or people stop reading |
| Blocking without explanation | Say what is not possible, and offer another route |

## Checklist

- [ ] Every "must never" rule has a hard limit in code
- [ ] Guardrails at input, tool results, tool calls, and output
- [ ] Limits on both single actions and totals
- [ ] A planned response for each guardrail, including when the check itself fails
- [ ] Approval shows the exact action, and covers only that action
- [ ] False alarms and missed problems both measured
- [ ] Adversarial tests run before each release
- [ ] Triggers logged and reviewed every week
- [ ] Kill switch tested
