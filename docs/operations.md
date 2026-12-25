# AI Agent Architecture — Operations and Usage

The other guides cover how to design, test, and protect an agent. This one covers the work around it: getting ready to build, releasing, running it day to day, and using it well.

Unless a source is linked, this is general engineering practice. Adjust it to your risk and team size.

## Table of Contents

- [Before You Build](#before-you-build)
- [During Development](#during-development)
- [Staged Autonomy](#staged-autonomy)
- [Releasing](#releasing)
- [Running in Production](#running-in-production)
- [When Something Goes Wrong](#when-something-goes-wrong)
- [Data and Retention](#data-and-retention)
- [Using Agents Well](#using-agents-well)
- [Measuring Value and Retiring Agents](#measuring-value-and-retiring-agents)
- [Checklist](#checklist)

---

## Before You Build

Write one page and get it agreed before you write code. If you cannot fill it in, the task is not ready for an agent.

| Question | Example answer (support agent) |
|---|---|
| What is the task, and who is it for? | Answer order questions from signed-in customers |
| What does success look like, in numbers? | 70% resolved without a person, and under 2% wrong answers in weekly review |
| What must it never do? | Issue a refund, reveal another customer's data, promise a delivery date |
| Which decisions stay with people? | Refunds, complaints, legal threats |
| What happens when it fails? | Hands over to a person with the conversation so far |
| Who owns it? | One named person, with a backup |
| Why not something simpler? | See [Do You Need an Agent?](architecture.md#do-you-need-an-agent) |

Each "never" needs a control in code, not only a line in the prompt. See [Security](security.md#core-principle).

## During Development

- **Treat prompts and tool descriptions as code.** Keep them in version control, review changes, and run the [evaluation set](evaluation.md) on each one.
- **Change one thing at a time.** If you change the prompt, model, and tools together, you cannot tell which one helped.
- **Turn every real failure into a test case.** This is the cheapest source of good tests.
- **Use separate environments.** Development agents get test data and test credentials, never production ones.

## Staged Autonomy

Give an agent more freedom only as it earns it. This limits the damage from every other mistake.

| Stage | The agent may | A person | Move up when |
|---|---|---|---|
| **1. Read-only** | Look things up and answer | Reviews samples | Answers meet the quality target |
| **2. Suggest** | Draft actions | Carries out each one | People accept most drafts unchanged |
| **3. Act with approval** | Act after approval | Approves each action | Rejections are rare, and the reasons are understood |
| **4. Act alone, low risk** | Do reversible, low-value actions | Reviews samples and alerts | Stay here for most agents |

- **Set the stage per action, not per agent.** One agent can look up orders alone and still need approval for refunds.
- **Agree on the numbers for moving up in advance.** For example: 200 suggestions with at least 95% accepted unchanged.
- **Move down as easily as up.** Drop a stage after an incident, or after a change of model or tools, until the numbers recover.
- **Some actions never reach stage 4.** Large payments, deletions without a backup, and legal, medical, or employment decisions stay with people.

## Releasing

- **Release one bundle.** The model ID, prompt, tool definitions, limits, and harness version ship and roll back together. Log the bundle version in every trace.
- **Start small.** Use shadow mode, then internal users, then a small share of traffic. Compare each step with the current version.
- **Decide the rollback trigger before release.** For example: roll back if escalations rise by a fifth, or on any policy violation.
- **Practice the rollback.** One you have never tried is only a plan.
- **Plan for tasks in progress.** Let them finish on the old version, or stop them at a checkpoint. Do not switch versions halfway through a task.
- **Tell people.** Users should know they are dealing with an agent, what it can do, and how to reach a person.

## Running in Production

**Set targets and alerts:**

| Signal | Watch for |
|---|---|
| Task success rate (sampled review) | A drop below target |
| Escalation and correction rate | A sudden rise, or a slow climb over weeks |
| Cost per completed task | A spike, or steady growth |
| Time to complete (p50 and p95) | Slower than users will accept |
| Limit stops and stuck loops | Any cluster |
| Denied actions | Unusual patterns, which may mean an attack |

**Keep a routine:**

- **Weekly:** read a sample of traces, including successful ones. Add failures to the test set.
- **Monthly:** check cost, permissions, and provider deprecation notices.
- **On any change to the model, prompt, or tools:** run the evaluation set, then release in steps.

Quality can drift even when you change nothing, because users, data, and connected services change.

## When Something Goes Wrong

Write a one-page plan before launch:

1. **Stop.** Use the kill switch. Any on-call person can use it without asking first, and it must also stop sub-agents and scheduled runs.
2. **Contain.** Revoke the agent's credentials, and pause actions that are still queued.
3. **Assess.** Use the audit log to list every action taken and every person affected.
4. **Repair.** Undo what can be undone, and tell the people affected.
5. **Learn.** Find the cause, add a test that would have caught it, and fix it before you restart.
6. **Restart at a lower stage** of autonomy.

If someone attacked the agent on purpose, follow [Responding to Attacks on Agents](incident-response.md) instead. Save the evidence before you clean up, and check for poisoned memory before you restart.

Rehearse the kill switch at least twice a year. Make sure the work can carry on without the agent while it is off.

## Data and Retention

Traces and conversations often hold personal data, and they are easy to forget.

- Decide how long to keep traces, conversations, and memory, and delete them automatically.
- Remove secrets and unneeded personal data before writing logs.
- Limit who can read traces, and record who does.
- Include agent memory and logs when someone asks for their data to be deleted.
- Check your model provider's terms on retention, training use, and region.

Legal requirements vary by country and industry, so confirm these with whoever handles privacy for you. See [Compliance](compliance.md).

## Using Agents Well

For the people who give agents work.

**Give a complete brief:**

| Include | Example |
|---|---|
| Goal and reason | "Find why sign-ups fell in March, so we can decide whether to undo the new form" |
| Context | Files, links, and what you already tried |
| Limits | "Read-only. Do not contact customers" |
| Definition of done | "One page, the top three causes, each with the query behind it" |

**Check the work:**

- **Ask for evidence,** such as sources, test results, or the query used. "I'm confident" is not evidence.
- **Check in proportion to the risk.** Skim a draft email. Verify every number in a board report.
- **Break up large jobs,** and check the first piece before the rest runs.
- **Start fresh when it goes off track.** A new session with a better brief often beats a long string of corrections.
- **You own the result.** Work you send out is yours, whoever drafted it.

**Avoid approval fatigue.** Too many prompts teach people to click yes. Anthropic's [study of its coding agent](https://www.anthropic.com/research/measuring-agent-autonomy) found that experienced users approve more automatically and also interrupt more often. It concludes that requiring approval for every action adds friction without necessarily making things safer. So:

- Ask for approval only on risky or hard-to-undo actions.
- Show exactly what will happen, in plain words.
- Make it easy to see what the agent is doing, and to stop it.

## Measuring Value and Retiring Agents

- **Compare with how the work was done before.** Count people's time spent reviewing and correcting, not only model cost.
- **Track cost per completed task** and how often people correct or redo the work.
- **Review every agent each quarter.** Improve it, narrow its job, or retire it.
- **Retire it properly.** Revoke its credentials, stop its schedules, delete or archive its data, and tell its users. A forgotten agent with working credentials is a security risk.

## Checklist

**Before launch**
- [ ] One-page brief agreed, including what the agent must never do
- [ ] Named owner and backup
- [ ] Autonomy stage set for each action, with agreed numbers for moving up
- [ ] Model, prompt, tools, and limits versioned as one bundle
- [ ] Rollback and kill switch both tested
- [ ] Incident plan written, and on-call people know it
- [ ] Retention periods set and automated
- [ ] Users told what it does and how to reach a person

**While it runs**
- [ ] Targets and alerts for success, cost, speed, and corrections
- [ ] Traces sampled every week, with failures added to the test set
- [ ] Permissions and deprecation notices checked every month
- [ ] Value reviewed every quarter

## Further Reading

- OpenAI, [Practices for Governing Agentic AI Systems](https://cdn.openai.com/papers/practices-for-governing-agentic-ai-systems.pdf): suitability, approvals, monitoring, and the ability to interrupt
- UC Berkeley CLTC, [Agentic AI Risk-Management Standards Profile](https://cltc.berkeley.edu/agentic-ai-risk-management-standards-profile): roles, monitoring, shutdown, incident response, and decommissioning
- Anthropic, [Measuring agent autonomy](https://www.anthropic.com/research/measuring-agent-autonomy): how oversight changes as people gain experience
