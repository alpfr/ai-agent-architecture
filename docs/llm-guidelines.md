# AI Agent Architecture — Using LLMs in Agents

An agent is a large language model (LLM) inside a harness. This guide covers the model side: what to give it, how to instruct it, and how to handle what comes back. It links to the other guides instead of repeating them.

## Table of Contents

- [The Guidelines in Brief](#the-guidelines-in-brief)
- [What to Give the LLM and What to Keep in Code](#what-to-give-the-llm-and-what-to-keep-in-code)
- [Writing Instructions](#writing-instructions)
- [Setting Reasoning and Other Parameters](#setting-reasoning-and-other-parameters)
- [Getting Reliable Output](#getting-reliable-output)
- [Reducing Made-Up Answers](#reducing-made-up-answers)
- [Handling Every Response](#handling-every-response)
- [When the Model Service Fails](#when-the-model-service-fails)
- [What You Send to the Model](#what-you-send-to-the-model)
- [Common Mistakes](#common-mistakes)
- [Checklist](#checklist)
- [Sources](#sources)

---

## The Guidelines in Brief

| # | Guideline | More detail |
|---|---|---|
| 1 | Use an LLM only for the parts that need judgment or language | [Below](#what-to-give-the-llm-and-what-to-keep-in-code) |
| 2 | Use an agent only when the steps cannot be fixed in advance | [Do You Need an Agent?](architecture.md#do-you-need-an-agent) |
| 3 | Choose the model by testing it on your own tasks | [Model Selection](models.md#how-to-choose) |
| 4 | Say what you want plainly, with the reason, once | [Below](#writing-instructions) |
| 5 | Give the model tools that are easy to tell apart | [Tool Design](harness-engineering.md#tool-design) |
| 6 | Send only the context the next step needs | [Context Window Manager](harness-engineering.md#context-window-manager) |
| 7 | Enforce output format with a schema, then check the content | [Below](#getting-reliable-output) |
| 8 | Make answers rest on sources or tool results | [Below](#reducing-made-up-answers) |
| 9 | Check why the model stopped before you use its output | [Below](#handling-every-response) |
| 10 | Enforce limits in code, never only in the prompt | [Guardrails](guardrails.md) |
| 11 | Measure every change to the model, prompt, or tools | [Evaluation](evaluation.md) |
| 12 | Keep a person responsible for the result | [Operations and Usage](operations.md#using-agents-well) |

## What to Give the LLM and What to Keep in Code

LLMs handle language and ambiguity well. They are a poor fit for anything that must be exact, repeatable, or guaranteed.

| Task | Who does it |
|---|---|
| Understand a free-text request | LLM |
| Choose which tool to use next | LLM, from a set your code allows |
| Summarize, draft, classify, translate | LLM |
| Weigh unclear or conflicting information | LLM, with a person for high stakes |
| Arithmetic, totals, and date calculations | Code. The LLM can call it as a tool |
| Permissions and spending limits | Code |
| Look up facts such as prices, balances, and policies | A database or search tool |
| Apply a fixed business rule | Code |
| Final decisions that seriously affect a person | A person, informed by the agent |

**Test:** if you can write the rule down exactly, write it in code.

## Writing Instructions

An agent's system prompt is the brief it works from. A useful one covers:

1. **Role and audience.** What it does, and for whom.
2. **Goal.** What a good result looks like, and when the work is done.
3. **Facts it cannot know.** Your product, terms, and environment.
4. **Boundaries.** What it must not do, with the reason. Back each one with a control in code.
5. **When to ask or hand over.** Which situations need a person.
6. **Output.** Length, tone, and format.

**Example:**

```text
You help signed-in customers of an online shop with questions about their orders.

A good answer states the current order status and what happens next, in three
sentences or fewer. Customers often read on a phone.

Take order facts only from the order tools. If a tool returns nothing, say you
could not find the order and offer to connect the customer to a person.

Do not promise delivery dates. Carriers miss them, and customers hold us to them.

Hand over to a person for refunds, complaints, or legal threats.
```

**Guidelines:**

- **Describe the result, not every step.** Current models usually plan better than a long script. Number the steps only when the order truly matters.
- **Give the reason for a rule.** It helps the model apply the rule to cases you did not foresee.
- **Use normal emphasis.** When everything is marked CRITICAL, nothing is, and the model may over-apply the rule.
- **Remove contradictions.** Read the system prompt and tool descriptions together as one text. Conflicts often sit between the two.
- **Test examples before you rely on them.** Providers differ: Google recommends always including a few, while OpenAI suggests trying without them first on reasoning models. If you use them, vary them, because models copy their length and style.
- **Separate instructions from data.** Put documents and user content inside clear markers. This helps the model, but it is not a security control. See [Security](security.md).
- **Prune often.** After a model upgrade, remove one old instruction at a time and re-run your tests.

## Setting Reasoning and Other Parameters

- **Use the effort or thinking setting** to control how much the model reasons. OpenAI advises against "think step by step" prompts for its reasoning models, because they are unnecessary and can hurt results.
- **Start at the provider's default effort.** Raise it for hard planning or coding, and lower it for lookups and classification. Measure both.
- **Do not depend on temperature for consistency.** Several current models ignore or reject temperature and similar settings. Even at zero, output is not guaranteed to be identical. Use schemas and tests instead.
- **Leave room for the output.** On many models the output limit includes reasoning tokens, so a low limit cuts answers short.

## Getting Reliable Output

1. **Use the provider's structured output or strict tool schemas** when code will read the result. Do not ask for JSON in the prompt and hope.
2. **Then check the meaning.** A schema guarantees shape, not truth. An order ID can be well formed and still not exist.
3. **Include a way out.** Allow values such as `unknown` or `needs_review`, or the model will be pushed to guess.
4. **Limit repair attempts.** On a failed check, return the specific error and try once or twice. Then stop, or hand over to a person.

## Reducing Made-Up Answers

No method removes these completely, so match the effort to the stakes.

- **Give it the source.** Fetch the relevant record or document instead of relying on the model's memory. Its training has a cutoff date, so tell it today's date too.
- **Allow "I don't know".** Say plainly that it is an acceptable answer.
- **Ask for quotes or citations,** then check in code that each one exists in the source.
- **Compare figures in code.** Reject any number that no tool returned. The [worked example](use-cases.md#worked-example-ask-the-data-assistant) does this.
- **Do not treat confidence as evidence.** A model can sound just as sure when it is wrong, and its explanation of its reasoning may not match how it got there.
- **Send high-stakes answers to a person** before anyone acts on them.

## Handling Every Response

Check why the model stopped before you read what it wrote. Names differ by provider.

| Why it stopped | What to do |
|---|---|
| Finished normally | Validate the output, then use it |
| Wants to call tools | Validate and run every call, then return every result, including errors |
| Hit the output limit | Treat it as incomplete. Do not run its tool calls. Raise the limit or split the task |
| Refused or was blocked by a safety filter | Tell the user plainly, or hand over. Do not retry the same request in a loop |
| Context window is full | Compact or clear old content, then continue |

The [example agent](../examples/README.md) shows this in code.

## When the Model Service Fails

The LLM is an outside service. Plan for it to be slow, limited, or down.

- **Retry rate limits and overload errors** with growing, randomized delays, and follow any wait time the provider sends. Many official SDKs already do this, so do not add a second retry loop on top.
- **Do not retry invalid requests.** They fail the same way every time.
- **Set timeouts to match the work.** Hard reasoning can take minutes. Stream the response so that users see progress and connections stay open.
- **Test your fallback model in advance.** Prompts, tools, and reasoning data may not carry over, so run your evaluation set on it.
- **Degrade honestly.** If nothing works, say so, save the progress, and offer another route.

## What You Send to the Model

Everything in the prompt goes to the model provider, unless you host the model yourself.

- **Send the minimum.** Remove personal data the task does not need, and never send passwords or keys.
- **Know the terms.** Check whether the provider keeps your data, trains on it, and where it is processed. Terms can differ between features of one provider.
- **Use approved accounts.** Staff should not paste company or customer data into personal accounts.
- **Assume the system prompt can leak.** Do not put secrets or anything embarrassing in it.

See [Data and Retention](operations.md#data-and-retention).

## Common Mistakes

| Mistake | Better |
|---|---|
| Trusting the prompt to enforce a rule | Enforce it in code, and use the prompt to explain it |
| Fixing every failure with another line in the prompt | First check the tools, the context, and the task itself |
| Judging a prompt by one good answer | Run a test set several times |
| Filling a large context window because you can | Send what the next step needs |
| Letting the model do the maths | Give it a calculation tool |
| Using the largest model at the highest effort everywhere | Tune by route, and compare cost per completed task |
| Assuming a new model is a drop-in replacement | Re-test prompts, tools, cost, and speed |

## Checklist

- [ ] Exact rules, arithmetic, and permissions live in code
- [ ] System prompt covers goal, facts, boundaries, handover, and output
- [ ] System prompt and tool descriptions read together, with no contradictions
- [ ] Effort setting chosen by testing, not by guesswork
- [ ] Structured output used wherever code reads the result, with content checks after it
- [ ] "Unknown" is an allowed answer
- [ ] Facts and figures traced to a source or tool result
- [ ] Every stop reason handled
- [ ] Rate limits, timeouts, and outages tested
- [ ] Provider data terms checked, and personal data kept to a minimum

## Sources

- OpenAI, [Reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices)
- Anthropic, [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- Google, [Prompt design strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies)

Provider advice was checked on 2026-12-25 and changes with each model generation. The rest is general engineering practice.
