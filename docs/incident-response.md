# AI Agent Architecture — Responding to Attacks on Agents

This plan covers deliberate attacks on an agent: tricked, hijacked, or poisoned. For ordinary failures, such as a bad release, use the [general incident plan](operations.md#when-something-goes-wrong). To prevent attacks, see [Security](security.md).

## Table of Contents

- [What Is Different](#what-is-different)
- [Prepare Before Launch](#prepare-before-launch)
- [Signs of an Attack](#signs-of-an-attack)
- [How Serious Is It?](#how-serious-is-it)
- [The First Hour](#the-first-hour)
- [Response by Type of Attack](#response-by-type-of-attack)
- [Investigate](#investigate)
- [Clean Up and Restart](#clean-up-and-restart)
- [Who to Tell](#who-to-tell)
- [Practice](#practice)
- [Checklist](#checklist)
- [Sources](#sources)

---

## What Is Different

An attack on an agent differs from an ordinary security incident in four ways:

- **The way in may be plain text.** A web page, email, or ticket can carry the attack, so there may be no malware to find.
- **The agent used its own valid access.** Its actions can look normal in the logs.
- **The attack can stay behind.** Poisoned memory, documents, or scheduled tasks can start it again after a restart.
- **The agent is not a reliable witness.** Its explanation of what happened may be wrong or still under the attacker's influence. Rely on logs.

## Prepare Before Launch

You cannot build these during an incident:

- [ ] A kill switch that also stops sub-agents, queued actions, and scheduled runs
- [ ] A list of every credential, tool, and data store each agent can reach, and how to revoke each one
- [ ] A separate identity for each agent, so that you can revoke one without stopping the rest
- [ ] Logs of inputs, retrieved content, tool calls, approvals, and versions, stored where the agent cannot change them
- [ ] Dated backups of memory and search indexes that you can restore
- [ ] Contacts for security, legal, communications, and each model and tool vendor

## Signs of an Attack

| Sign | It may mean |
|---|---|
| Several denied tool calls in a row | Someone is testing the limits |
| A new destination, or more data than usual going out | Data theft |
| A tool call unrelated to what the user asked | Prompt injection |
| The same odd behavior for several users | Poisoned memory, document, or model |
| A tool's description or behavior changed without a release | Compromised tool server |
| Sudden rise in cost or number of steps | Abuse of the service, or a forced loop |
| Use of an agent's credentials from somewhere else | Stolen key |

## How Serious Is It?

| Level | Situation | Response |
|---|---|---|
| **High** | Data left, money moved, something was deleted, or credentials were exposed | Stop the agent now. Call security and legal |
| **Medium** | The agent followed hostile instructions, but limits stopped the harm | Pause the affected tool or data source. Investigate the same day |
| **Low** | An attempt was detected and had no effect | Log it, and add it to the test set |

If you are not sure, treat it as the higher level.

## The First Hour

Steps 1 to 3 may happen at the same time, by different people.

1. **Stop the agent.** Include sub-agents, queued actions, and schedules. Pause similar agents that share its tools or data.
2. **Revoke its access.** Cancel its keys, tokens, and active sessions. Replace every secret it could read, not only those you know were used.
3. **Save the evidence.** Take copies before you clean or restart anything. See [Investigate](#investigate).
4. **Block the source.** Quarantine the document, sender, tool server, or user session that carried the attack.
5. **Name one person in charge,** and start a timeline of what was found and decided.

Never delay stopping active harm to collect evidence. Where you can, pause or isolate the agent instead of deleting it, because deleting it can destroy its memory and state.

## Response by Type of Attack

| Attack | Contain | Clean up |
|---|---|---|
| **Prompt injection** | Stop the run. Quarantine the content that carried it | Find every other run that read the same content. Close the path in code, not only in the prompt |
| **Data theft** | Block the destination and all other outbound routes | List exactly what left. Replace exposed secrets. Tell legal straight away |
| **Hijacked tool or tool server** | Disconnect it from every agent, and revoke its credentials | Review what it returned and received. Reinstall a checked, pinned version, or replace it |
| **Poisoned memory or documents** | Switch off writing to memory. Isolate the affected store | Copy it, then remove the bad records or restore a clean backup. Rebuild the index. Check who else read it |
| **Tampered model or adapter** | Go back to the last checked version | Keep a copy of the bad files. Check where they came from. Rebuild from a trusted source, then test again |
| **Stolen key** | Revoke it | Review all use since it was issued. Move to short-lived credentials |
| **Runaway cost** | Cut the limit to zero for that user or agent | Tighten limits on single runs and totals |

## Investigate

Save these, with times, and restrict who can open them, because they may contain personal data:

- Full prompts, system instructions, and model settings
- Retrieved documents and tool results, as the agent saw them
- Tool calls with their arguments, results, and approvals
- A copy of memory and the search index
- Versions of the model, prompt, tools, and guardrails
- Network, sign-in, and billing logs from outside the agent

Then answer:

1. How did the attack get in, and when did it first appear?
2. What did the agent do, read, and send?
3. What else read the same source or shares the same access?
4. What did it leave behind: memory, files, scheduled tasks, accounts, code?
5. Which control should have stopped it?

You can use a model to help search logs. Treat those logs as untrusted, because they contain the attacker's text. Give the model no tools that can act, and have a person check its findings.

## Clean Up and Restart

Do not restart until all of these are true:

- [ ] The way in is closed by a limit in code, not only a new line in the prompt
- [ ] Everything left behind is removed, and memory and indexes are clean
- [ ] Secrets are replaced
- [ ] The original attack was replayed in a test environment, along with reworded versions, and failed
- [ ] Monitoring, outbound limits, and the kill switch were checked
- [ ] A named person approved the restart and wrote down any remaining risk

Restart with less autonomy than before, and watch closely. See [Staged Autonomy](operations.md#staged-autonomy). Add the attack to your [test set](security.md#adversarial-test-cases) for good.

## Who to Tell

Ask legal early, because some deadlines start when you become aware of the incident. Under [GDPR Article 33](https://gdpr-info.eu/art-33-gdpr/), for example, many personal data breaches must be reported to the authority within 72 hours. Other laws and contracts set their own limits.

- **People affected:** what happened, what it means for them, and what to do
- **Regulators and customers:** as law and contracts require
- **Vendors:** the model provider or tool maker, if their product was involved
- **Your own staff:** what to do while the agent is off

State what you know and what you do not know yet. See [Compliance](compliance.md).

## Practice

Run a drill at least twice a year. Start with these:

1. A support email contains hidden text, and the agent sends a customer list to an unknown address.
2. A tool server you use announces that it was compromised last week.
3. Several users report the same strange advice, and the cause is one poisoned document.

Time how long it takes to stop the agent, revoke its access, and list what it did. Fix whatever was slowest.

## Checklist

- [ ] Everything under [Prepare Before Launch](#prepare-before-launch) is in place
- [ ] Alerts exist for the signs of an attack
- [ ] On-call people can stop the agent without asking first
- [ ] Evidence is saved before cleaning, without delaying containment
- [ ] Restart needs a named approver and a replayed attack
- [ ] Drill completed in the last six months

## Sources

Checked on 2026-12-25. This guide adapts them for teams that use agents.

- NIST, NSA, and CISA, [Key Practices for Incident Readiness and Response](https://www.nist.gov/system/files/documents/2026/10/16/Key_Practices_for_Incident_Readiness_and_Response_in_Super_Intelligence%20_Training_and_Evaluation.pdf) (October 2026). Voluntary, and written mainly for organizations that train and evaluate highly capable agents. It says the practices may also apply to those who deploy them
- Coalition for Secure AI, [AI Incident Response Framework](https://www.coalitionforsecureai.org/wp-content/uploads/2026/03/AI-Incident-Response-1.pdf). Includes sample playbooks for prompt injection and for poisoned memory and documents
