# AI Agent Architecture — 2027 Outlook

What is scheduled for AI agents in 2027, what people predict, and what to do about it.

> **Written on 2026-12-25.** Scheduled dates come from laws and regulators, and can still change. Predictions are opinions, not facts. Review this page every quarter, and retire it at the end of 2027.

## Table of Contents

- [In Short](#in-short)
- [What Is Scheduled](#what-is-scheduled)
- [What People Predict](#what-people-predict)
- [Checklist for 2027](#checklist-for-2027)

---

## In Short

Expect more agents, and more pressure to show that they are worth the cost and under control. The work that prepares you is the same whichever predictions come true: know which agents you have, limit what they can do, and measure their results.

## What Is Scheduled

See [Compliance](compliance.md) for who each rule applies to. This is not legal advice.

| Date | What happens |
|---|---|
| **1 January** | Colorado's duties on [automated decisions](https://leg.colorado.gov/bills/sb26-189) and [consumer chatbots](https://leg.colorado.gov/bills/HB26-1263) start. California's [automated decision rules](https://cppa.ca.gov/faq.html) apply |
| **14 January** | Colorado's detailed rules take effect. The state [says it will not enforce](https://coag.gov/app/uploads/2026/12/2026.12.11-ADMT-Chatbot-Cover-Letter_.pdf) the automated decisions law for the first three months, and gives no such pause for chatbots |
| **About 1 February** | Comments close on Illinois's [proposed notice rules](https://www.duanemorris.com/alerts/illinois_proposes_rules_implementing_ai_notice_requirements_employers_1226.html) for AI in employment |
| **About mid-April** | Colorado's stated pause in enforcement ends |
| **2 December** | The EU's rules for [high-risk uses](https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act), such as hiring and education, start to apply |

## What People Predict

Weigh who is speaking. Many of these people sell products for the problem they describe.

| Prediction | Who says so | How to read it |
|---|---|---|
| Spending on AI agents and assistants more than doubles, from $30 billion in 2026 to $67 billion in 2027 | [Gartner](https://www.gartner.com/en/newsroom/press-releases/2026-11-12-gartner-forecasts-artificial-intelligence-infrastructure-spending-to-represent-59-percent-of-total-global-artificial-intelligence-spending-in-2027), November 2026 | An analyst forecast. Spending does not show value |
| Over 40% of agentic AI projects are canceled by the end of 2027, because of cost, unclear value, or weak risk controls | [Gartner](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027), June 2025 | An older forecast that is still widely quoted |
| Cost per completed task and error rates matter more than the number of agents | A technology leader quoted by [CIO](https://www.cio.com/article/4258856/ai-agents-in-2027-major-growth-scrutiny-and-outages-ahead.html), December 2026 | Opinion, and good practice in any case |
| Well-meaning agents that lack context cause a major outage or incident | Vendor executives quoted by CIO, in the same article | Opinion, partly from companies that sell related products |
| Attackers aim emails, tickets, and documents at agents instead of people | Security vendors quoted by [StarCIO](https://drive.starcio.com/2026/12/securing-and-governing-ai-agents-predictions-cios-cisos-and-caios-cant-ignore/), December 2026 | Opinion from sellers, but the method is already well known. See [Security](security.md) |

One point is firmer than a forecast. The UK's National Cyber Security Centre [warned in 2025](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection) that prompt injection may never be totally mitigated. Plan to limit the damage, not only to block the attack.

## Checklist for 2027

**Now**
- [ ] Check whether any agent talks to consumers, or influences decisions about people, in Colorado or California
- [ ] If so, get legal advice on notices, explanations, human review, and records

**January to March**
- [ ] List every agent, with an owner, purpose, data, and risk level ([inventory](compliance.md#agent-inventory))
- [ ] Give each agent its own identity and only the access it needs
- [ ] Turn off agents that nobody owns
- [ ] Run a first [attack drill](incident-response.md#practice)

**April to June**
- [ ] Measure cost per completed task, error rate, and human corrections for each agent
- [ ] Improve or retire agents that do not pay off ([Measuring Value](operations.md#measuring-value-and-retiring-agents))
- [ ] Check the [origin of models, data, and tools](security.md#tampered-models-and-training-data)
- [ ] Review Colorado's enforcement position again

**July to September**
- [ ] List any high-risk uses in the EU, and find the gaps
- [ ] Put human oversight, logs, and worker notices in place for them
- [ ] Run a second attack drill

**October to December**
- [ ] Finish the EU high-risk work before 2 December
- [ ] Check what came true on this page, and replace it with a plan for 2028
