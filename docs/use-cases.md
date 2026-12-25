# AI Agent Architecture — Use Cases, Applications & Model Selection

> **Note on model information.** Model names, versions, prices, context windows, and availability change frequently. Treat the model tables here as starting points and confirm current details in each provider's documentation before choosing. Fit ratings are general guidance, not benchmark results. Evaluate candidates on your own tasks.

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
- [Model Selection Guide](#model-selection-guide)
  - [Model Comparison Matrix](#model-comparison-matrix)
  - [Choosing by Task Type](#choosing-by-task-type)
  - [Multi-Model Architectures](#multi-model-architectures)
  - [Cost vs Performance Tradeoffs](#cost-vs-performance-tradeoffs)
- [Reference Architectures](#reference-architectures)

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

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Opus / Claude Sonnet | ⭐ Primary | Strong at complex multi-file code reasoning, long context, tool use |
| GPT-4o | ⭐ Primary | Reliable code generation, strong function calling |
| Gemini 2.5 Pro | ⭐ Primary | 1M token context for large codebases, strong code understanding |
| DeepSeek-R1 | Good | Strong code reasoning at lower cost |
| Codestral / Mistral Large | Good | Fast code completion, good for simpler tasks |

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
Act:       query_orders(customer_id="C-4521") → Order #8812, shipped Dec 10
Act:       track_shipment(tracking="TRK-99281") → Stuck at distribution center
Reason:    Shipment is stuck, customer has been waiting too long, offer reshipment
Respond:   "Your order #8812 appears stuck in transit at [location]. I've initiated
            a replacement shipment with expedited delivery. New tracking: TRK-10442.
            Expected arrival: 2-3 business days."
```

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Sonnet | ⭐ Primary | Balanced cost/performance, empathetic tone, strong tool use |
| GPT-4o mini | ⭐ Primary | Cost-effective for high-volume support, fast responses |
| Gemini 2.0 Flash | ⭐ Primary | Low latency, good for real-time chat, affordable |
| Llama 3.1 70B | Good | Self-hosted option for data-sensitive environments |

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
Act:       run_sql("SELECT p.name, SUM(o.amount) AS revenue FROM orders o
            JOIN products p ON o.product_id = p.id
            WHERE o.created_at >= '2024-10-01' GROUP BY p.name
            ORDER BY revenue DESC LIMIT 5")
Observe:   5 rows returned, revenue values look reasonable
Respond:   Table with top 5 products + a bar chart visualization
```

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Opus / Sonnet | ⭐ Primary | Excellent at complex SQL, strong analytical reasoning |
| GPT-4o | ⭐ Primary | Reliable SQL generation, good with structured output |
| Gemini 2.5 Pro | ⭐ Primary | Handles massive schemas with 1M context window |
| Qwen 2.5 72B | Good | Strong data reasoning, self-hostable |

---

### Content & Creative

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Blog/Article Generation | Perceive → Plan → Act → Observe → Respond | Research topic, outline, draft sections, self-review, refine |
| Social Media Management | Perceive → Reason → Act → Respond | Analyze brand voice, generate posts, adapt per platform |
| Translation & Localization | Perceive → Act → Observe → Respond | Translate, verify cultural context, adapt formatting |
| SEO Content Optimization | Perceive → Act → Reason → Respond | Analyze keywords, audit existing content, suggest improvements |
| Image + Text Campaigns | Perceive → Plan → Act → Respond | Generate copy and image prompts together, ensure brand consistency |

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Opus | ⭐ Primary | Strongest long-form writing quality and nuance |
| GPT-4o | ⭐ Primary | Versatile creative output, multimodal for image understanding |
| Gemini 2.5 Pro | Good | Multimodal (text + image + video understanding) |
| Llama 3.1 405B | Good | Open-source option for high-volume content pipelines |

---

### Business Operations

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Document Processing (Invoices, Contracts) | Perceive → Act → Reason → Respond | Extract fields from PDFs, validate against rules, route for approval |
| Meeting Summarization & Action Items | Perceive → Reason → Respond | Transcribe, identify decisions and action items, distribute notes |
| Procurement & Vendor Management | Full loop | Compare quotes, check compliance, generate purchase orders |
| HR Onboarding Automation | Perceive → Plan → Act → Observe | Provision accounts, schedule orientation, track completion |
| Legal Document Review | Perceive → Reason → Respond | Flag risk clauses, compare against templates, suggest edits |

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Sonnet | ⭐ Primary | Strong document understanding, careful with sensitive content |
| GPT-4o | ⭐ Primary | Reliable structured extraction, good with forms and tables |
| Gemini 2.5 Flash | Good | Fast document processing at scale, cost-effective |
| Mistral Large | Good | Good European data residency option, solid reasoning |

---

### Security & Compliance

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Threat Detection & Response | Perceive → Reason → Act → Observe (loop) | Analyze alerts, correlate indicators, isolate threats, verify containment |
| Vulnerability Assessment | Perceive → Plan → Act → Respond | Scan systems, prioritize CVEs, recommend patches |
| Compliance Auditing | Perceive → Act → Reason → Respond | Check configurations against frameworks (SOC2, HIPAA), generate reports |
| Phishing Analysis | Perceive → Reason → Act → Respond | Analyze email headers/content/URLs, classify threat level, block or flag |
| Access Review Automation | Perceive → Act → Observe → Respond | Audit IAM policies, flag excessive permissions, suggest least-privilege changes |

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Opus | ⭐ Primary | Careful reasoning for high-stakes security decisions |
| GPT-4o | ⭐ Primary | Strong structured analysis, good pattern recognition |
| Llama 3.1 70B/405B | ⭐ Primary | Self-hosted for air-gapped or classified environments |
| Mistral Large | Good | EU-hosted option for GDPR-sensitive security operations |

---

### Healthcare & Life Sciences

| Use Case | Agent Loop Steps Used | Description |
|---|---|---|
| Clinical Documentation | Perceive → Reason → Respond | Summarize patient encounters, structure into standard formats |
| Drug Interaction Checking | Perceive → Act → Reason → Respond | Query drug databases, identify interactions, explain risks |
| Medical Literature Review | Full loop | Search PubMed/trials, extract findings, synthesize evidence |
| Patient Triage Assistant | Perceive → Reason → Respond (with human gate) | Assess symptoms, suggest urgency level, route to appropriate care |
| Lab Result Interpretation | Perceive → Act → Reason → Respond | Pull reference ranges, flag abnormals, generate plain-language summary |

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Med-PaLM 2 / Gemini | ⭐ Primary | Medical-domain research models. Access is restricted, so confirm availability first |
| GPT-4o (with medical prompting) | Good | Strong medical knowledge, requires careful guardrails |
| Llama 3.1 (fine-tuned) | Good | Self-hosted for HIPAA compliance, fine-tunable on medical data |
| BioMistral | Niche | Open-source, biomedical domain-specific |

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

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Opus | ⭐ Primary | Nuanced reasoning for financial analysis, long document understanding |
| GPT-4o | ⭐ Primary | Strong numerical reasoning, reliable structured output |
| Bloomberg GPT (domain) | Niche | Financial-domain model. Not generally available, so confirm access first |
| Llama 3.1 70B (fine-tuned) | Good | Self-hosted for proprietary trading data |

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

**Suggested Models:**
| Model | Fit | Why |
|---|---|---|
| Claude Sonnet | ⭐ Primary | Clear explanations, patient teaching style, accurate |
| GPT-4o | ⭐ Primary | Broad knowledge, good at adapting difficulty level |
| Gemini 2.5 Pro | Good | Multimodal (can understand diagrams, charts, handwriting) |
| Llama 3.1 70B | Good | Self-hosted for student data privacy |

---

## Model Selection Guide

### Model Comparison Matrix

| Model | Provider | Context Window | Strengths | Best For | Relative Cost |
|---|---|---|---|---|---|
| **Claude Opus 4** | Anthropic | 200K | Deep reasoning, careful safety, long-form quality | Complex multi-step agents, writing, analysis | $$$$$ |
| **Claude Sonnet 4** | Anthropic | 200K | Balanced performance/cost, strong tool use | Production agents, coding, support | $$$ |
| **Claude Haiku 3.5** | Anthropic | 200K | Fast, cheap, surprisingly capable | High-volume simple tasks, classification | $ |
| **GPT-4o** | OpenAI | 128K | Versatile, reliable, multimodal | General-purpose agents, creative tasks | $$$$ |
| **GPT-4o mini** | OpenAI | 128K | Cost-effective, fast | High-volume production, routing | $ |
| **o3** | OpenAI | 200K | Advanced reasoning, chain-of-thought | Math, science, complex planning | $$$$$ |
| **Gemini 2.5 Pro** | Google | 1M | Massive context, multimodal, code | Large codebase analysis, long documents | $$$$ |
| **Gemini 2.0 Flash** | Google | 1M | Very fast, affordable, multimodal | Real-time applications, chat, routing | $ |
| **Llama 3.1 405B** | Meta (open) | 128K | Open-source, self-hostable, strong | Air-gapped environments, fine-tuning | Self-hosted |
| **Llama 3.1 70B** | Meta (open) | 128K | Open-source, good balance | Self-hosted production agents | Self-hosted |
| **Mistral Large** | Mistral | 128K | EU-hosted, strong reasoning | GDPR-sensitive applications | $$$ |
| **DeepSeek-R1** | DeepSeek | 128K | Strong reasoning at low cost | Coding, math, budget-conscious agents | $$ |
| **Qwen 2.5 72B** | Alibaba (open) | 128K | Strong multilingual, open-source | Multilingual agents, Asian language support | Self-hosted |

### Choosing by Task Type

```mermaid
graph TD
    START["What does your agent need to do?"] --> COMPLEXITY{"Task complexity?"}

    COMPLEXITY -->|"Simple (classification, routing, extraction)"| SIMPLE
    COMPLEXITY -->|"Medium (Q&A, summarization, single-tool)"| MEDIUM
    COMPLEXITY -->|"Complex (multi-step, multi-tool, planning)"| COMPLEX

    SIMPLE --> FAST["Fast & cheap models"]
    FAST --> F1["Claude Haiku 3.5"]
    FAST --> F2["GPT-4o mini"]
    FAST --> F3["Gemini 2.0 Flash"]

    MEDIUM --> BALANCED["Balanced models"]
    BALANCED --> B1["Claude Sonnet 4"]
    BALANCED --> B2["GPT-4o"]
    BALANCED --> B3["Llama 3.1 70B"]

    COMPLEX --> POWERFUL["Frontier models"]
    POWERFUL --> P1["Claude Opus 4"]
    POWERFUL --> P2["o3"]
    POWERFUL --> P3["Gemini 2.5 Pro"]

    style START fill:#2d3436,stroke:#636e72,color:#fff
    style COMPLEXITY fill:#e94560,stroke:#e94560,color:#fff
    style SIMPLE fill:#27ae60,stroke:#27ae60,color:#fff
    style MEDIUM fill:#f39c12,stroke:#f39c12,color:#fff
    style COMPLEX fill:#e74c3c,stroke:#e74c3c,color:#fff
```

### Multi-Model Architectures

Production agents often use multiple models for different parts of the loop. This optimizes cost and latency.

```
┌─────────────────────────────────────────────────────────────────┐
│                     MULTI-MODEL AGENT                           │
│                                                                 │
│  📥 Perceive ──→ Small model (Haiku/Flash)                     │
│     Intent classification, entity extraction                    │
│     Fast, cheap, handles 70% of routing decisions               │
│                                                                 │
│  ⚙️ Reason ───→ Frontier model (Opus/GPT-4o/o3)               │
│     Complex planning, multi-step reasoning                      │
│     Only invoked for tasks that need it                          │
│                                                                 │
│  🔧 Act ──────→ Specialized models per tool                    │
│     Code generation: Sonnet or GPT-4o                           │
│     SQL generation: Gemini 2.5 Pro (large schema context)       │
│     Translation: Qwen 2.5 (multilingual strength)               │
│                                                                 │
│  🔍 Observe ──→ Small model (Haiku/Flash)                      │
│     Result validation, success/failure classification            │
│                                                                 │
│  📤 Respond ──→ Mid-tier model (Sonnet/GPT-4o)                 │
│     Final response formatting, tone adjustment                  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Why multi-model?**
- A frontier model for every step is expensive and slow
- Classification and routing don't need GPT-4o — Haiku or Flash handles them fine
- Specialized models outperform generalists on domain tasks
- You can upgrade individual steps without rebuilding the whole agent

### Cost vs Performance Tradeoffs

| Strategy | When to Use | Example |
|---|---|---|
| **Single frontier model** | Prototyping, low volume, maximum quality | Research agent using Claude Opus for everything |
| **Single mid-tier model** | Production MVP, balanced needs | Support agent on Claude Sonnet |
| **Multi-model routing** | High volume, cost-sensitive production | Router (Flash) → Reasoning (Opus) → Validation (Haiku) |
| **Self-hosted open-source** | Data sovereignty, air-gapped, custom fine-tuning | Llama 3.1 on private infrastructure |
| **Fine-tuned small model** | High volume, narrow domain, predictable tasks | Fine-tuned Llama 8B for specific classification |

**Cost optimization tips:**
1. **Route first, reason second** — Use a cheap model to classify intent, only invoke expensive models for complex tasks
2. **Cache aggressively** — Cache tool results, embeddings, and common reasoning paths
3. **Prompt-engineer down** — Before upgrading models, try better prompts on cheaper models
4. **Batch where possible** — Group non-urgent tasks for batch API pricing (often 50% cheaper)
5. **Set token budgets** — Cap max tokens per step to prevent runaway costs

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

**Model:** Claude Sonnet or GPT-4o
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

**Models:** Flash (router/evaluator) + Opus (planner) + Sonnet (responder)
**Tools:** 5-15 tools via MCP or function calling
**Memory:** Vector store + session history + user preferences
**Harness maturity:** L2 to L3 (production, multi-model)
**Complexity:** Medium — weeks to production

---

### Enterprise Multi-Agent System

Best for: Complex workflows, cross-functional automation, enterprise platforms.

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
