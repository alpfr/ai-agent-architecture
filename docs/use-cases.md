# AI Agent Architecture — Use Cases, Applications & Model Selection

> **Model guidance here is by tier** (small, balanced, frontier). Current model names, prices, and context windows are in [Model Selection](models.md), so there is one place to keep up to date. The tiers are starting points, not benchmark results. Test candidates on your own tasks.

> **Many of these use cases do not need an agent.** Rows without an Observe step are often a single model call or a fixed workflow. See [Do You Need an Agent?](architecture.md#do-you-need-an-agent)

> For the engineering that surrounds the model in each of these use cases, see [Harness Engineering](harness-engineering.md).

## Table of Contents

- [Use Cases by Domain](#use-cases-by-domain)
  - [Software Engineering](#software-engineering)
  - [Customer Operations](#customer-operations)
  - [Data & Analytics](#data--analytics)
  - [Content & Creative](#content--creative)
  - [Business Operations](#business-operations)
  - [Security & Compliance](#security--compliance)
  - [Healthcare & Life Sciences](#healthcare--life-sciences)
  - [Finance & Trading](#finance--trading)
  - [Education & Research](#education--research)
- [Model Selection](#model-selection)
- [Reference Architectures](#reference-architectures)
- [Worked Example: Ask-the-Data Assistant](#worked-example-ask-the-data-assistant)

---

## Use Cases by Domain

### Software Engineering

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Code Generation & Refactoring | Perceive → Reason → Plan → Act → Observe | Read codebase, understand requirements, generate code, run tests, iterate on failures |
| Automated Code Review | Perceive → Reason → Respond | Analyze diffs, detect bugs/vulnerabilities/style issues, provide feedback |
| CI/CD Debugging | Perceive → Reason → Act → Observe | Read build logs, identify root cause, suggest or apply fixes, verify pipeline passes |
| Dependency Management | Perceive → Plan → Act → Observe | Scan dependencies, identify vulnerabilities, plan upgrades, test compatibility |
| Infrastructure as Code | Perceive → Reason → Plan → Act | Translate requirements into Terraform/CloudFormation, validate, deploy |
| Incident Response | Perceive → Reason → Act → Observe → Act (loop) | Detect anomaly, correlate logs/metrics, run diagnostics, apply remediation |

**Example — Coding Agent:**
```
User: "Add pagination to the /users API endpoint"

Perceive:  Read existing route handler, data layer, and test files
Reason:    Endpoint uses offset-based queries, tests use Jest
Plan:      1. Add limit/offset to query layer
           2. Update route handler for page/pageSize params
           3. Return pagination metadata
           4. Add tests
Act:       Write code for each step
Observe:   Run tests → 2 failures → loop back
Act:       Fix edge case in offset calculation
Observe:   All tests pass → respond
Respond:   "Added pagination with page/pageSize params. All 12 tests pass."
```

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced for everyday changes, frontier for large or multi-file work | Tool use, long-context code reasoning, ability to run tests | Run generated code in a sandbox. Tests are the Observe step, so weak tests mean weak agents |

---

### Customer Operations

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Intelligent Support Agent | Full loop | Understand issue, search knowledge base, attempt resolution, escalate if needed |
| Order Management | Perceive → Reason → Act → Respond | Look up orders, process returns/exchanges, update shipping |
| Appointment Scheduling | Perceive → Act → Observe → Respond | Check availability, book slots, handle conflicts, send confirmations |
| Complaint Resolution | Full loop with human gate | Classify severity, investigate, propose resolution, escalate high-value cases |
| Multilingual Support | Perceive → Reason → Respond | Detect language, translate, respond in user's language |

**Example — Support Agent:**
```
User: "My order hasn't arrived and it's been 2 weeks"

Perceive:  Extract: order inquiry, 2-week delay concern
           (customer_id comes from the signed-in session, not from the message)
Act:       query_orders(customer_id="C-4521") → Order #8812, shipped Dec 10
Act:       track_shipment(tracking="TRK-99281") → Stuck at distribution center
Reason:    Shipment is stuck, customer has been waiting too long, offer reshipment
Act:       create_reshipment(order="8812") → Harness checks policy: over 10 days in transit
           and under the value limit, so no human approval needed → TRK-10442
Observe:   Reshipment confirmed
Respond:   "Your order #8812 appears stuck in transit at [location]. I've initiated
            a replacement shipment with expedited delivery. New tracking: TRK-10442.
            Expected arrival: 2-3 business days."
```

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Small or balanced | Low latency, tone, reliable tool use | Refunds, reshipments, and account changes go through policy checks in code, not the model's judgment |

---

### Data & Analytics

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Natural Language → SQL | Perceive → Reason → Act → Observe | Translate questions to queries, run against DB, validate results |
| Automated Reporting | Perceive → Plan → Act → Respond | Gather data from multiple sources, aggregate, generate charts and narrative |
| Data Quality Monitoring | Perceive → Act → Observe (continuous) | Profile data, detect anomalies, alert on schema drift or null spikes |
| ETL Pipeline Debugging | Perceive → Reason → Act → Observe | Read pipeline logs, identify failed transforms, suggest fixes |
| Exploratory Data Analysis | Full loop | Generate hypotheses, run analyses, visualize, refine questions |

**Example — Text-to-SQL Agent:**
```
User: "What were our top 5 products by revenue last quarter?"

Perceive:  Intent: revenue ranking, entities: top 5, last quarter, products
Act:       query_schema("products", "orders") → understand table structure
Reason:    Need to join orders with products, filter by date range, aggregate
           "Last quarter" = 2026-07-01 up to 2026-10-01 (from the server date, Dec 2026)
Act:       run_sql("SELECT p.name, SUM(o.amount) AS revenue FROM orders o
            JOIN products p ON o.product_id = p.id
            WHERE o.created_at >= '2026-07-01' AND o.created_at < '2026-10-01'
            GROUP BY p.name
            ORDER BY revenue DESC LIMIT 5")
Observe:   5 rows returned, total is within the quarter's known revenue
Respond:   Table with top 5 products + a bar chart visualization
```

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced, or frontier for complex schemas | SQL accuracy, structured output | Use a read-only database role with row limits and query timeouts. Show the query with the answer |

---

### Content & Creative

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Blog/Article Generation | Perceive → Plan → Act → Observe → Respond | Research topic, outline, draft sections, self-review, refine |
| Social Media Management | Perceive → Reason → Act → Respond | Analyze brand voice, generate posts, adapt per platform |
| Translation & Localization | Perceive → Act → Observe → Respond | Translate, verify cultural context, adapt formatting |
| SEO Content Optimization | Perceive → Act → Reason → Respond | Analyze keywords, audit existing content, suggest improvements |
| Image + Text Campaigns | Perceive → Plan → Act → Respond | Generate copy and image prompts together, ensure brand consistency |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced or frontier | Writing quality, following a style guide, image input if needed | Human review before publishing. Check facts and rights |

---

### Business Operations

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Document Processing (Invoices, Contracts) | Perceive → Act → Reason → Respond | Extract fields from PDFs, validate against rules, route for approval |
| Meeting Summarization & Action Items | Perceive → Reason → Respond | Transcribe, identify decisions and action items, distribute notes |
| Procurement & Vendor Management | Full loop | Compare quotes, check compliance, generate purchase orders |
| HR Onboarding Automation | Perceive → Plan → Act → Observe | Provision accounts, schedule orientation, track completion |
| Legal Document Review | Perceive → Reason → Respond | Flag risk clauses, compare against templates, suggest edits |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Small for extraction, balanced for review | Document and image input, structured output | Validate extracted fields against rules. Send low-confidence cases to a person |

---

### Security & Compliance

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Threat Detection & Response | Perceive → Reason → Act → Observe (loop) | Analyze alerts, correlate indicators, isolate threats, verify containment |
| Vulnerability Assessment | Perceive → Plan → Act → Respond | Scan systems, prioritize CVEs, recommend patches |
| Compliance Auditing | Perceive → Act → Reason → Respond | Check configurations against frameworks (SOC2, HIPAA), generate reports |
| Phishing Analysis | Perceive → Reason → Act → Respond | Analyze email headers/content/URLs, classify threat level, block or flag |
| Access Review Automation | Perceive → Act → Observe → Respond | Audit IAM policies, flag excessive permissions, suggest least-privilege changes |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Frontier for investigation, small for alert triage. Open-weight if air-gapped | Careful reasoning, low false-negative rate | Logs and emails are attacker-controlled input. Containment actions need approval or a tested rollback |

---

### Healthcare & Life Sciences

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Clinical Documentation | Perceive → Reason → Respond | Summarize patient encounters, structure into standard formats |
| Drug Interaction Checking | Perceive → Act → Reason → Respond | Query drug databases, identify interactions, explain risks |
| Medical Literature Review | Full loop | Search PubMed/trials, extract findings, synthesize evidence |
| Patient Triage Assistant | Perceive → Reason → Respond (with human gate) | Assess symptoms, suggest urgency level, route to appropriate care |
| Lab Result Interpretation | Perceive → Act → Reason → Respond | Pull reference ranges, flag abnormals, generate plain-language summary |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced or frontier, under a suitable data agreement. Open-weight if data must stay in-house | Grounding in cited sources, calibrated uncertainty | Confirm that the provider and the specific features you use are covered by your HIPAA or local agreement |

> ⚠️ **Healthcare agents must always include human-in-the-loop for clinical decisions. AI assists; clinicians decide.**

---

### Finance & Trading

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Financial Report Analysis | Perceive → Act → Reason → Respond | Parse 10-K/10-Q filings, extract metrics, compare against sector |
| Risk Assessment | Full loop | Gather market data, run models, evaluate exposure, generate reports |
| Fraud Detection | Perceive → Reason → Act → Observe | Analyze transaction patterns, flag anomalies, investigate, escalate |
| Portfolio Rebalancing | Perceive → Plan → Act → Observe (with human gate) | Analyze drift, propose trades, seek approval, execute |
| Regulatory Compliance (KYC/AML) | Perceive → Act → Reason → Respond | Screen entities, check watchlists, generate compliance reports |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced or frontier | Numerical work through code or tools, long documents | Do arithmetic in code, never in model text. Keep a full audit trail |

> ⚠️ **Financial agents should never execute trades without human approval. Always include a human gate for irreversible financial actions.**

---

### Education & Research

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Personalized Tutoring | Full loop | Assess knowledge level, explain concepts, generate practice problems, adapt difficulty |
| Research Literature Review | Full loop | Search papers, extract key findings, identify gaps, synthesize |
| Automated Grading | Perceive → Reason → Respond | Read submissions, evaluate against rubric, provide feedback |
| Curriculum Design | Perceive → Plan → Act → Respond | Analyze learning objectives, generate lesson plans, create materials |
| Lab Experiment Assistant | Perceive → Reason → Act → Observe | Guide experimental setup, log observations, suggest next steps |

**Choosing a model:**
| Starting tier | What to test for | Main control |
|---|---|---|
| Balanced | Clear explanation, image input for diagrams and handwriting | Check age and student-data rules. A person reviews grades that count |

---

## Model Selection

Current models by tier, how to choose, multi-model setups, and cost reduction are in [Model Selection](models.md).

---

## Reference Architectures

### Simple Single-Agent (Starter)

Best for: MVPs, narrow-domain assistants, internal tools.

```mermaid
graph LR
    USER["User"] --> AGENT["Agent<br/>(Single Model)"]
    AGENT --> TOOLS["Tools<br/>(2-5 tools)"]
    AGENT --> MEMORY["Memory<br/>(Session only)"]
    TOOLS --> AGENT
    AGENT --> USER

    style USER fill:#2d3436,stroke:#636e72,color:#fff
    style AGENT fill:#0f3460,stroke:#0f3460,color:#fff
    style TOOLS fill:#e94560,stroke:#e94560,color:#fff
    style MEMORY fill:#533483,stroke:#533483,color:#fff
```

**Model:** One balanced model
**Tools:** 2-5 focused tools (e.g., database query, API call, file read)
**Memory:** Conversation history only
**Harness maturity:** L1 (basic agent)
**Complexity:** Low — ship in days

---

### Production Multi-Tool Agent

Best for: Customer support, internal operations, data analysis.

```mermaid
graph TD
    USER["User"] --> ROUTER["Router<br/>(Fast model)"]
    ROUTER -->|Simple| FAST["Fast Path<br/>(Mid-tier model)"]
    ROUTER -->|Complex| PLANNER["Planner<br/>(Frontier model)"]

    PLANNER --> TOOLS

    subgraph TOOLS ["Tool Layer"]
        T1["APIs"]
        T2["Database"]
        T3["Search"]
        T4["Code Exec"]
    end

    TOOLS --> EVALUATOR["Evaluator<br/>(Fast model)"]
    EVALUATOR -->|"Not done"| PLANNER
    EVALUATOR -->|"Done"| RESPOND["Respond<br/>(Mid-tier model)"]
    FAST --> RESPOND

    RESPOND --> USER

    PLANNER -.-> MEMORY[("Vector Store +<br/>Session Memory")]
    MEMORY -.-> PLANNER

    style USER fill:#2d3436,stroke:#636e72,color:#fff
    style ROUTER fill:#27ae60,stroke:#27ae60,color:#fff
    style FAST fill:#f39c12,stroke:#f39c12,color:#fff
    style PLANNER fill:#e94560,stroke:#e94560,color:#fff
    style EVALUATOR fill:#27ae60,stroke:#27ae60,color:#fff
    style RESPOND fill:#0f3460,stroke:#0f3460,color:#fff
    style MEMORY fill:#533483,stroke:#533483,color:#fff
```

**Models:** Shown with a router and a separate evaluator. Start with one model for the whole loop, and split only when evaluation shows a gain
**Tools:** 5-15 tools via MCP or function calling
**Memory:** Vector store + session history + user preferences
**Harness maturity:** L2 to L3 (production, multi-model)
**Complexity:** Medium — weeks to production

---

### Enterprise Multi-Agent System

Best for: Broad work that splits into independent parts. Use it only after a single agent has hit a measured limit. See [when multi-agent helps](architecture.md#multi-agent-delegation).

```mermaid
graph TD
    USER["User"] --> ORCHESTRATOR["🎯 Orchestrator Agent"]

    ORCHESTRATOR --> AG1["🔍 Research Agent"]
    ORCHESTRATOR --> AG2["💻 Code Agent"]
    ORCHESTRATOR --> AG3["📊 Data Agent"]
    ORCHESTRATOR --> AG4["✍️ Writing Agent"]

    AG1 --> SHARED_MEMORY[("Shared Memory<br/>(Vector DB + Graph DB)")]
    AG2 --> SHARED_MEMORY
    AG3 --> SHARED_MEMORY
    AG4 --> SHARED_MEMORY

    AG1 --> TOOLS1["Web Search<br/>Document Store"]
    AG2 --> TOOLS2["Code Exec<br/>Git<br/>CI/CD"]
    AG3 --> TOOLS3["BigQuery<br/>APIs<br/>Dashboards"]
    AG4 --> TOOLS4["Templates<br/>Style Guide<br/>Publishing"]

    ORCHESTRATOR --> REVIEW["🔎 Review Agent"]
    AG1 --> REVIEW
    AG2 --> REVIEW
    AG3 --> REVIEW
    AG4 --> REVIEW

    REVIEW --> ORCHESTRATOR
    ORCHESTRATOR --> USER

    SAFETY["🛡️ Safety Layer"] -.-> ORCHESTRATOR
    SAFETY -.-> AG1
    SAFETY -.-> AG2
    SAFETY -.-> AG3
    SAFETY -.-> AG4
    OBS["📊 Observability"] -.-> ORCHESTRATOR

    style USER fill:#2d3436,stroke:#636e72,color:#fff
    style ORCHESTRATOR fill:#0f3460,stroke:#0f3460,color:#fff
    style REVIEW fill:#e94560,stroke:#e94560,color:#fff
    style SHARED_MEMORY fill:#533483,stroke:#533483,color:#fff
    style SAFETY fill:#e94560,stroke:#e94560,color:#fff
    style OBS fill:#533483,stroke:#533483,color:#fff
```

**Models:** Mix of frontier, mid-tier, and specialized models per agent
**Tools:** 20+ tools across agents, MCP servers, custom integrations
**Memory:** Shared vector DB + graph DB + per-agent working memory
**Harness maturity:** L4 (multi-agent system)
**Complexity:** High — months to build, requires dedicated infrastructure

---

## Worked Example: Ask-the-Data Assistant

A small, read-only agent for a church attendance dashboard (FastAPI on Amazon EKS behind an ALB with Cognito sign-in, DynamoDB for data). Executives ask questions such as "How did Sunday attendance trend in Q3?" and get answers computed from stored counts. The full spec is in [`.kiro/specs/attendance-data-assistant/`](../.kiro/specs/attendance-data-assistant/) (requirements, design, tasks). The implementation target is a separate repository. The spec also covers moving that dashboard from Google Cloud to AWS (EKS, ALB, Cognito, DynamoDB, Bedrock).

| Loop step | How the example uses it |
|---|---|
| Perceive | Resolve display names to config keys, resolve "last month" or "Q3" to dates using the server date, fill missing slots from session memory |
| Reason and Plan | Answer single-lookup questions directly. Plan only when several tool calls are needed. Re-plan at most once |
| Act | Four read-only tools (`list_counts`, `summarize`, `weekly_series`, `compare_ranges`) validated against a schema before they run |
| Observe | Stop at 5 iterations or a token or time budget. Skip repeated identical calls. Retry transient errors twice |
| Respond | Grounding check rejects any figure the tools did not return. Fall back to raw figures if a revision still fails |

| Layer | How the example uses it |
|---|---|
| Safety | Input filter, tool gate, tool output treated as data, output redaction, 20 questions per user per hour, kill switch |
| Memory | Last 5 question and answer pairs per user session, in process, never persisted |
| Observability | One structured trace per question in Amazon CloudWatch Logs, with token counts and outcome |

**Models:** A model on Amazon Bedrock through an EKS Pod Identity role (no API key). Verify the current model id and that it is enabled in the Region first.
**Tools:** 4 read-only functions over the existing cached counts
**Harness maturity:** L2 (single agent, bounded loop, evaluation set)
**Complexity:** Low to medium. The numbers come from deterministic code, so the main risks are grounding and prompt injection. See [Security](security.md) and [Evaluation](evaluation.md).
