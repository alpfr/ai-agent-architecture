# AI Agent Architecture — Flow Diagrams

Detailed Mermaid diagrams for every part of the architecture. GitHub renders these natively.

## Complete Agent Loop

```mermaid
flowchart TD
    START(["🟢 Input Received"]) --> PERCEIVE

    subgraph PERCEIVE ["📥 Step 1: Perceive"]
        P1["Receive raw input<br/>(text, voice, API, event)"]
        P2["Parse & normalize"]
        P3["Detect intent"]
        P4["Extract entities & constraints"]
        P5["Retrieve memory context"]
        P1 --> P2 --> P3 --> P4 --> P5
    end

    PERCEIVE --> REASON

    subgraph REASON ["⚙️ Step 2: Reason"]
        R1["Evaluate request + context"]
        R2{"Simple enough<br/>to answer directly?"}
        R3["Apply reasoning strategy<br/>(CoT, ReAct, ToT)"]
        R1 --> R2
        R2 -->|No| R3
    end

    R2 -->|"Yes (direct response)"| RESPOND
    R3 --> PLAN

    subgraph PLAN ["📋 Step 3: Plan"]
        PL1["Decompose into subtasks"]
        PL2["Define dependencies & order"]
        PL3["Select tools & agents"]
        PL4["Build execution plan"]
        PL1 --> PL2 --> PL3 --> PL4
    end

    PLAN --> ACT

    subgraph ACT ["🔧 Step 4: Act"]
        A1["Select next action"]
        A2{"Action type"}
        A3["Tool call<br/>(API, DB, code)"]
        A4["MCP connection<br/>(files, services)"]
        A5["Sub-agent<br/>delegation"]
        A6["Execute & capture result"]
        A1 --> A2
        A2 -->|Tool| A3
        A2 -->|MCP| A4
        A2 -->|Agent| A5
        A3 --> A6
        A4 --> A6
        A5 --> A6
    end

    ACT --> OBSERVE

    subgraph OBSERVE ["🔍 Step 5: Observe"]
        O1["Evaluate action result"]
        O2{"Goal met?"}
        O3{"Stuck?<br/>(repeated failures)"}
        O1 --> O2
        O2 -->|Partial / No| O3
        O3 -->|"No (keep trying)"| LOOP_BACK
        O3 -->|"Yes"| ESCALATE["Change strategy<br/>or ask user"]
    end

    O2 -->|"Yes"| RESPOND
    LOOP_BACK["Update context"] --> REASON
    ESCALATE --> REASON

    subgraph RESPOND ["📤 Step 6: Respond"]
        RS1["Format output"]
        RS2["Run output safety check"]
        RS3["Update long-term memory"]
        RS4["Deliver to user"]
        RS1 --> RS2 --> RS3 --> RS4
    end

    RESPOND --> END(["🔴 Done"])

    style START fill:#27ae60,stroke:#27ae60,color:#fff
    style END fill:#e74c3c,stroke:#e74c3c,color:#fff
    style PERCEIVE fill:#1a1a2e,stroke:#0f3460,color:#fff
    style REASON fill:#1a1a2e,stroke:#0f3460,color:#fff
    style PLAN fill:#1a1a2e,stroke:#0f3460,color:#fff
    style ACT fill:#1a1a2e,stroke:#0f3460,color:#fff
    style OBSERVE fill:#1a1a2e,stroke:#0f3460,color:#fff
    style RESPOND fill:#1a1a2e,stroke:#0f3460,color:#fff
```

## Cross-Cutting Layers — Detail

```mermaid
flowchart LR
    subgraph SAFETY ["🛡️ Safety & Guardrails"]
        S1["Auth & identity"]
        S2["Input filtering"]
        S3["Output filtering"]
        S4["Rate limiting"]
        S5["Human-in-the-loop gates"]
        S6["Grounding checks"]
    end

    subgraph MEMORY ["🧠 Memory System"]
        M1["Working memory<br/>(context window)"]
        M2["Short-term<br/>(session state)"]
        M3["Long-term<br/>(vector store / DB)"]
        M4["Episodic<br/>(past outcomes)"]
    end

    subgraph OBSERVE_LAYER ["📊 Observability & Control"]
        O1["Tracing & logging"]
        O2["Metrics & cost"]
        O3["Error detection"]
        O4["Alerting"]
        O5["Kill switch"]
        O6["Audit trail"]
    end

    SAFETY -.->|"active at every step"| LOOP["Agent Loop"]
    MEMORY -.->|"read & written at every step"| LOOP
    OBSERVE_LAYER -.->|"monitors every step"| LOOP

    style SAFETY fill:#e94560,stroke:#e94560,color:#fff
    style MEMORY fill:#0f3460,stroke:#0f3460,color:#fff
    style OBSERVE_LAYER fill:#533483,stroke:#533483,color:#fff
    style LOOP fill:#16213e,stroke:#2e86c1,color:#fff
```

## Error Handling Flow

```mermaid
flowchart TD
    A["Action fails"] --> B{"Error type"}
    B -->|Transient| T{"Safe to repeat?<br/>(read or idempotent)"}
    T -->|Yes| C["Retry with backoff"]
    T -->|No| V["Check whether the<br/>action went through"]
    V --> L
    B -->|Tool unavailable| D["Fallback to alternative tool"]
    B -->|Permission denied| E["Escalate to user"]
    B -->|Unknown| F["Log & change strategy"]

    C --> G{"Retry limit?"}
    G -->|Under limit| H["Retry action"]
    G -->|Over limit| D

    D --> I{"Fallback available?"}
    I -->|Yes| J["Use fallback"]
    I -->|No| K["Return partial result"]

    H --> L["Back to Observe"]
    J --> L
    K --> L
    E --> L

    style A fill:#e74c3c,stroke:#c0392b,color:#fff
    style B fill:#e94560,stroke:#e94560,color:#fff
    style G fill:#e94560,stroke:#e94560,color:#fff
    style T fill:#e94560,stroke:#e94560,color:#fff
    style I fill:#e94560,stroke:#e94560,color:#fff
    style L fill:#27ae60,stroke:#27ae60,color:#fff
```

## Multi-Agent Pattern

```mermaid
flowchart TD
    USER["User Request"] --> COORD["🎯 Coordinator Agent"]
    COORD --> DECOMPOSE["Decompose task"]
    DECOMPOSE --> DELEGATE

    subgraph DELEGATE ["Parallel Delegation"]
        direction LR
        AG1["🔍 Research agent<br/>(topic 1)"]
        AG2["🔍 Research agent<br/>(topic 2)"]
        AG3["🔍 Research agent<br/>(topic 3)"]
    end

    AG1 -->|"summary"| COLLECT["Coordinator combines results<br/>and writes the draft"]
    AG2 -->|"summary"| COLLECT
    AG3 -->|"summary"| COLLECT
    COLLECT --> REVIEW["🔎 Review Agent"]
    REVIEW -->|"Gaps found"| COORD
    REVIEW -->|"Approved"| FINAL["Final Response"]

    style USER fill:#2d3436,stroke:#636e72,color:#fff
    style COORD fill:#0f3460,stroke:#0f3460,color:#fff
    style DELEGATE fill:#1a1a2e,stroke:#533483,color:#fff
    style REVIEW fill:#e94560,stroke:#e94560,color:#fff
    style FINAL fill:#27ae60,stroke:#27ae60,color:#fff
```

Only independent subtasks run in parallel. Work that depends on earlier results, such as writing the report, stays with the coordinator. See [when multi-agent helps](architecture.md#multi-agent-delegation).

## Reasoning Strategies

```mermaid
flowchart TD
    INPUT["Input"] --> STRATEGY{"Select Strategy"}

    STRATEGY -->|Simple Q&A| DIRECT["Direct Response"]
    STRATEGY -->|Step-by-step needed| COT["Chain of Thought<br/>(CoT)"]
    STRATEGY -->|Tools needed| REACT["ReAct<br/>(Reason + Act loop)"]
    STRATEGY -->|Multiple paths| TOT["Tree of Thought<br/>(explore branches)"]
    STRATEGY -->|Self-correction| REFLECT["Reflection<br/>(critique & revise)"]

    COT --> OUTPUT["Output"]
    REACT --> OUTPUT
    TOT --> OUTPUT
    REFLECT --> OUTPUT
    DIRECT --> OUTPUT

    style INPUT fill:#2d3436,stroke:#636e72,color:#fff
    style STRATEGY fill:#e94560,stroke:#e94560,color:#fff
    style OUTPUT fill:#27ae60,stroke:#27ae60,color:#fff
```

## Model vs Harness Boundary

```mermaid
flowchart LR
    subgraph HARNESS ["Harness (you build this)"]
        IN["Input parsing<br/>and validation"] --> PROMPT["Prompt builder<br/>and model router"]
        PROMPT --> MODEL
        MODEL --> PARSE["Response parser"]
        PARSE --> GATE["Tool call gate<br/>(permissions, approval)"]
        GATE --> TOOLS["Tool execution<br/>(retry, timeout, circuit breaker)"]
        TOOLS --> EVAL["Result evaluation<br/>and loop control"]
        EVAL -->|"continue"| PROMPT
        EVAL -->|"done"| OUT["Output filter<br/>and formatter"]
    end

    MODEL["Model<br/>(you call this)"]

    style HARNESS fill:#0d1117,stroke:#30363d,color:#fff
    style MODEL fill:#0f3460,stroke:#2e86c1,color:#fff
```

See [Harness Engineering](harness-engineering.md) for the components in each box.

## Multi-Model Routing

```mermaid
flowchart TD
    REQ["Incoming request"] --> ROUTER["Router<br/>(small, fast model)"]
    ROUTER -->|"Simple"| SMALL["Small model"]
    ROUTER -->|"Medium"| MID["Balanced model"]
    ROUTER -->|"Complex"| BIG["Frontier model"]
    SMALL --> CHECK["Result check<br/>(small model)"]
    MID --> CHECK
    BIG --> CHECK
    CHECK -->|"Failed"| BIG
    CHECK -->|"Done"| RESP["Respond"]

    style ROUTER fill:#e94560,stroke:#e94560,color:#fff
    style SMALL fill:#27ae60,stroke:#27ae60,color:#fff
    style MID fill:#f39c12,stroke:#f39c12,color:#fff
    style BIG fill:#e74c3c,stroke:#e74c3c,color:#fff
```

A failed check moves the task up to the frontier model instead of back to the router, which would likely make the same choice again. Cap the number of attempts. Most agents should start with one model. See [Using More Than One Model](models.md#using-more-than-one-model).
