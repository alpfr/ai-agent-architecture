# AI Agent Architecture — Compliance

> **This is general information, not legal advice.** It was checked on **2026-12-25** and covers a selection of rules in the EU and the United States, not all of them. AI law is changing quickly. Ask a lawyer which rules apply to you before you rely on this.

Most laws regulate what an AI system does and whom it affects, not whether it is called an agent. An agent that schedules meetings has few duties. The same technology screening job applicants has many.

## Table of Contents

- [Start Here: Five Questions](#start-here-five-questions)
- [European Union](#european-union)
- [United States: Federal](#united-states-federal)
- [United States: States](#united-states-states)
- [Laws That Already Apply](#laws-that-already-apply)
- [Controls That Cover Most Rules](#controls-that-cover-most-rules)
- [Agent Inventory](#agent-inventory)
- [Frameworks and Certification](#frameworks-and-certification)
- [Checklist](#checklist)
- [Sources](#sources)

---

## Start Here: Five Questions

Answer these for each agent. They decide most of what applies.

| Question | Why it matters |
|---|---|
| **1. Does it affect decisions about people?** Jobs, loans, housing, insurance, education, healthcare, or public services | The strictest rules are here |
| **2. Does it talk to people directly?** | You may have to say it is AI |
| **3. Could minors or people in distress use it?** | Chatbot safety rules may apply |
| **4. What personal data does it use?** | Privacy, health, and financial laws apply |
| **5. Where are the people it affects?** | Rules often follow the person's location, not yours |

If you answered yes to question 1, get legal advice before you build.

## European Union

The [EU AI Act](https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act) applies in stages. A 2026 amendment moved some dates.

| Date | What applies |
|---|---|
| 2 February 2025 | Bans on certain uses |
| 2 August 2025 | Duties for providers of general-purpose AI models |
| **2 August 2026** | Most rules, including transparency. Enforcement begins |
| 2 December 2026 | New bans on AI that generates non-consensual sexual deepfakes or child sexual abuse material. End of the extra time to mark AI-generated content, for systems on the market before 2 August 2026 |
| **2 December 2027** | Rules for high-risk uses listed in Annex III |
| 2 August 2028 | Rules for high-risk AI inside regulated products |

**In force now, transparency (Article 50):**

- **Providers** must design systems that talk to people so that those people are told it is AI, at the start of the first interaction, unless it is obvious. The Commission's [guidance](https://digital-strategy.ec.europa.eu/en/faqs/transparency-obligations-under-article-50-ai-act) names AI agents as an example. Agents that work only in the background are not covered by this duty.
- **Providers** of systems that generate content must mark it in a machine-readable way.
- **Deployers** must label deepfakes. They must also label AI-written text published to inform the public, unless a person has reviewed it and takes editorial responsibility.

**Coming, high-risk uses.** [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3) lists eight areas: biometrics, critical infrastructure, education, employment, essential services and benefits, law enforcement, migration, and justice and democratic processes. Under [Article 26](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26), organizations that use such systems must, among other things:

- assign trained people with real authority to oversee it
- keep automatic logs for at least six months
- inform workers before using it at work
- tell people when it is used to make or help make decisions about them

## United States: Federal

As of December 2026, we found no federal law that sets general rules for AI or that overrides state AI laws. Proposals to override them [have not passed](https://counterfactual.blog/p/what-happened-to-the-pre-emption). Plan on the state rules applying, and watch for change.

## United States: States

This is a selection. Other states have rules too.

| State | Status | Applies to | Main duties |
|---|---|---|---|
| **Colorado** ([SB 26-189](https://leg.colorado.gov/bills/sb26-189)) | Duties start 1 January 2027 | Automated tools that materially influence decisions on education, jobs, housing, lending, insurance, healthcare, or essential government services | Notice before use. Plain-language explanation within 30 days of an adverse outcome. Correction of wrong data. Human review on request, where commercially reasonable. Records for three years |
| **Colorado** ([HB 26-1263](https://leg.colorado.gov/bills/HB26-1263)) | Requirements start 1 January 2027 | Conversational AI offered to consumers | Say it is AI. Estimate age, and protect minors. Follow a protocol for suicide and self-harm. Report yearly to the Attorney General |
| **California** ([privacy agency rules](https://cppa.ca.gov/faq.html)) | Automated decision rules apply by 1 January 2027 | Businesses covered by the state privacy law that use such tools for significant decisions on finance, housing, education, jobs, or healthcare | Notice before use, a right to opt out in some cases, and access to information about how the tool was used |
| **Illinois** ([Public Act 103-0804](https://dhr.illinois.gov/about-us/legislative-updates/artificial-intelligence-in-employment.html)) | In force since 1 January 2026 | Employers using AI in employment decisions | Notice, and no discriminatory effect. Detailed notice rules were [proposed in December 2026](https://www.duanemorris.com/alerts/illinois_proposes_rules_implementing_ai_notice_requirements_employers_1226.html) and are not final |
| **Texas** ([HB 149](https://capitol.texas.gov/tlodocs/89R/billtext/pdf/HB00149F.pdf)) | In force since 1 January 2026 | People who develop or deploy AI in Texas. Some parts cover only government and healthcare | Bans certain intentional harms, including unlawful discrimination. Government agencies and healthcare providers must disclose AI |

**Colorado is still moving.** The Attorney General's [December 11 letter](https://coag.gov/app/uploads/2026/12/2026.12.11-ADMT-Chatbot-Cover-Letter_.pdf) says the detailed rules under SB 26-189 take effect on 14 January 2027, and that the office will not enforce that law for the first three months. It gives no such pause for the chatbot law. A [court order in a lawsuit by xAI](https://labs.cloudsecurityalliance.org/research/csa-research-note-colorado-admt-chatbot-final-rules-20261222/) also limits enforcement for now, according to a secondary source. A pause in enforcement does not remove the duties. Check the [official page](https://coag.gov/ai/) for updates.

## Laws That Already Apply

Using an agent does not change your existing duties. The usual ones to check are:

- **Privacy:** GDPR in the EU, and state privacy laws in the US
- **Discrimination:** employment, housing, and lending law
- **Health and finance:** HIPAA, and lending and consumer credit rules
- **Consumer protection:** false or misleading statements by an agent can be treated as yours
- **Contracts and professional rules:** confidentiality, licensing, and client terms

## Controls That Cover Most Rules

The rules above ask for similar things. Build these once, and adapt them per place.

| Control | What to do | More detail |
|---|---|---|
| **Know what you have** | Keep an inventory with an owner and risk level | [Below](#agent-inventory) |
| **Tell people** | Say it is AI at the start. Give notice before it influences a decision about them | [Releasing](operations.md#releasing) |
| **Explain** | Record the main reasons for each decision, so that you can explain it in plain words within the deadline | [Observability](harness-engineering.md#observability-harness) |
| **Human review** | Give a trained person the information, time, and authority to overturn the result | [Staged Autonomy](operations.md#staged-autonomy) |
| **Correct** | Let people see and fix wrong data, then reconsider the decision | |
| **Test for unfair outcomes** | Compare results across groups before launch and regularly after | [Evaluation](evaluation.md) |
| **Keep records** | Log versions, inputs, actions, approvals, and notices | [Data and Retention](operations.md#data-and-retention) |
| **Set limits** | Enforce prohibited actions in code | [Guardrails](guardrails.md) |
| **Protect vulnerable users** | Handle minors and crisis situations on purpose, and test it | [Guardrails](guardrails.md#choosing-guardrails-by-risk) |
| **Check vendors** | Put data use, retention, incident notice, and documentation in the contract | [What You Send to the Model](llm-guidelines.md#what-you-send-to-the-model) |

**A person clicking "approve" is not always human review.** California's rules, for example, expect the reviewer to understand the output, look at other relevant information, and have the authority to change the decision.

**Retention pulls both ways.** Some rules set a minimum, such as three years in Colorado, while privacy law expects you not to keep personal data longer than needed. Set a period for each type of record, and write down why.

**Explanations need care.** Record the facts and rules that drove a decision. Do not rely on the model's own account of its reasoning, which may not match how it got there.

## Agent Inventory

Keep one row for each agent, and review it every quarter.

| Field | Example |
|---|---|
| Name and purpose | Résumé screener: ranks applicants for recruiters |
| Owner | Head of recruiting, with a backup |
| People affected, and where | Applicants in Illinois, Colorado, and Germany |
| Affects decisions about people? | Yes, hiring |
| Personal data used | CV and application form |
| Model and vendors | Provider, model version, contract link |
| Autonomy stage | Suggest only |
| Risk level | High |
| Rules that apply | Confirmed by legal, with the date |
| Last review and test | Date and result |

## Frameworks and Certification

These are voluntary, but they give you structure and evidence.

- **[NIST AI Risk Management Framework](https://nist.gov/itl/ai-risk-management-framework):** free, and organized around govern, map, measure, and manage. Texas law gives some protection to organizations that substantially comply with NIST's generative AI profile or another recognized framework.
- **[ISO/IEC 42001](https://www.iso.org/home/insights-news/resources/iso-42001-explained-what-it-is.html):** an international standard for managing AI. Independent bodies can certify you against it, which helps if customers ask for proof.
- **[NIST AI Agent Standards Initiative](https://www.nist.gov/artificial-intelligence/ai-agent-standards-initiative):** work in progress on agent security and identity. Worth following, but not something to comply with yet.

Neither a framework nor a certificate proves that you comply with a law.

For the dates ahead, see the [2027 Outlook](outlook-2027.md).

## Checklist

- [ ] Every agent is in the inventory, with an owner
- [ ] Five questions answered for each agent, and high-risk ones reviewed by a lawyer
- [ ] People told when they are dealing with AI
- [ ] Notice, explanation, correction, and human review in place wherever decisions about people are involved
- [ ] Outcomes tested for unfair differences between groups
- [ ] Retention set for each record type, with the reason
- [ ] Vendor contracts checked
- [ ] Minors and crisis situations handled, if the public can use it
- [ ] Someone assigned to follow legal changes, with a review date set

## Sources

Official sources were used where we could read them. The federal status and the court order in the Colorado case rest on secondary sources, and so do the details of the proposed Illinois rules. All are linked above. Confirm dates and duties against the law itself before you act.
