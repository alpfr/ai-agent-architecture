# AI Agent Architecture — Harness Engineering

## Table of Contents

- [What Is Harness Engineering?](#what-is-harness-engineering)
- [Harness vs Model — Where the Work Lives](#harness-vs-model--where-the-work-lives)
- [Harness Mapping to the Agent Loop](#harness-mapping-to-the-agent-loop)
  - [Perceive Harness](#perceive-harness)
  - [Reason Harness](#reason-harness)
  - [Plan Harness](#plan-harness)
  - [Act Harness](#act-harness)
  - [Observe Harness](#observe-harness)
  - [Respond Harness](#respond-harness)
- [Cross-Cutting Harness Layers](#cross-cutting-harness-layers)
  - [Safety Harness](#safety-harness)
  - [Memory Harness](#memory-harness)
  - [Observability Harness](#observability-harness)
- [Harness Engineering Patterns](#harness-engineering-patterns)
  - [Orchestration Loop](#orchestration-loop)
  - [Tool Registry](#tool-registry)
  - [Model Router](#model-router)
  - [Context Window Manager](#context-window-manager)
  - [Circuit Breaker](#circuit-breaker)
- [Harness Maturity Model](#harness-maturity-model)
- [Common Frameworks & Tools](#common-frameworks--tools)
- [Building Your Own Harness — Checklist](#building-your-own-harness--checklist)

---

## What Is Harness Engineering?

The **harness** is everything you build around the model to make it function as an agent. The model reasons and generates text. The harness orchestrates, connects, constrains, and controls.

```
┌──────────────────────────────────────────────────────────────┐
│                HARNESS  (you engineer this)                   │
│                                                              │
│   Orchestration loop        Tool integration (MCP, FC)       │
│   Memory management         Safety & guardrails              │
│   Error handling & retry    Multi-agent coordination         │
│   Observability & cost      Input/output processing          │
│   Model routing             Context window management        │
│                                                              │
│              ┌──────────────────────────┐                    │
│              │     LLM / Foundation     │                    │
│              │        Model             │                    │
│              │  (you call this — you    │                    │
│              │   don't engineer it)     │                    │
│              └──────────────────────────┘                    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

**Key insight:** In a production agent, most of the engineering effort goes into the harness rather than the model. As a rule of thumb (an estimate, not a measured figure), the model is a small fraction of the system and the harness is the large majority. That is where most bugs and operational complexity live.

**Analogy:** The model is the engine. The harness is the car — chassis, steering, brakes, transmission, dashboard, and safety systems. You don't build the engine, but you build everything that makes it drivable.

---

## Harness vs Model — Where the Work Lives

```mermaid
pie title Engineering Effort Distribution (illustrative rule of thumb, not measured)
    "Tool Integration & Act Layer" : 25
    "Memory & Context Management" : 20
    "Orchestration Loop & Control Flow" : 15
    "Safety & Guardrails" : 15
    "Observability & Monitoring" : 10
    "Input/Output Processing" : 10
    "Model Prompting & Selection" : 5
```

| Concern | Model Handles | Harness Handles |
|---|---|---|
| **Understanding language** | ✅ Intent, entities, meaning | Parsing raw input, normalizing formats |
| **Reasoning** | ✅ Logic, inference, planning | Prompt construction, strategy selection, token budgets |
| **Generating text** | ✅ Responses, code, SQL | Output formatting, validation, channel adaptation |
| **Tool use decisions** | ✅ Deciding which tool to call | Registering tools, executing calls, handling auth, retries, timeouts |
| **Memory retrieval** | Deciding what's relevant | Indexing, embedding, storage, retrieval pipelines, context window packing |
| **Safety** | Following system instructions | Input/output filters, rate limits, approval gates, audit logs |
| **Multi-step execution** | Generating the next step | Loop control, termination conditions, error recovery, re-planning |
| **Multi-agent coordination** | — | Delegation, message passing, result aggregation, shared memory |
| **Cost control** | — | Model routing, token budgets, caching, batch processing |

---

## Harness Mapping to the Agent Loop

```mermaid
flowchart TD
    subgraph HARNESS ["🔩 HARNESS ENGINEERING — Where it applies"]
        direction TB

        subgraph P ["📥 Perceive Harness"]
            P1["Input parsers & normalizers"]
            P2["Channel adapters (API, voice, event)"]
            P3["Schema validation"]
            P4["Retrieval pipeline trigger"]
        end

        subgraph R ["⚙️ Reason Harness"]
            R1["Prompt template engine"]
            R2["Reasoning strategy selector"]
            R3["Token budget enforcer"]
            R4["Model router"]
        end

        subgraph PL ["📋 Plan Harness"]
            PL1["Task graph builder"]
            PL2["Dependency resolver"]
            PL3["Tool/agent selector logic"]
            PL4["Feasibility estimator"]
        end

        subgraph A ["🔧 Act Harness"]
            A1["Tool registry & schema validation"]
            A2["Auth & credential manager"]
            A3["Retry, fallback, circuit breaker"]
            A4["Timeout & concurrency control"]
        end

        subgraph O ["🔍 Observe Harness"]
            O1["Result evaluator"]
            O2["Loop counter & termination logic"]
            O3["Stuck detector"]
            O4["Re-planning trigger"]
        end

        subgraph RS ["📤 Respond Harness"]
            RS1["Output formatter"]
            RS2["Channel adapter (text, UI, file)"]
            RS3["Memory writeback"]
            RS4["Final safety filter"]
        end

        P --> R --> PL --> A --> O
        O -->|"loop"| R
        O -->|"done"| RS
    end

    style HARNESS fill:#0d1117,stroke:#30363d,color:#fff
    style P fill:#1a2332,stroke:#2e86c1,color:#fff
    style R fill:#1a2332,stroke:#2e86c1,color:#fff
    style PL fill:#1a2332,stroke:#2e86c1,color:#fff
    style A fill:#1a2332,stroke:#e94560,color:#fff
    style O fill:#1a2332,stroke:#f39c12,color:#fff
    style RS fill:#1a2332,stroke:#27ae60,color:#fff
```

### Perceive Harness

The scaffolding that turns raw input into something the model can reason about.

| Component | What It Does | Example Tech |
|---|---|---|
| Input Parser | Normalize raw text, extract structured fields | Custom parsers, Zod/Pydantic schemas |
| Channel Adapter | Accept input from different sources | REST API, WebSocket, Slack webhook, voice-to-text |
| Schema Validator | Ensure input meets expected format | JSON Schema, protocol buffers |
| Retrieval Trigger | Kick off memory retrieval based on input | Vector search query, keyword extraction |
| Rate Limiter | Throttle incoming requests | Token bucket, sliding window |

**Harness code example (pseudo):**
```python
def perceive(raw_input: RawInput) -> EnrichedRequest:
    # Harness: parse and normalize
    parsed = input_parser.parse(raw_input)
    validated = schema_validator.validate(parsed)

    # Harness: retrieve relevant memory
    context = memory.retrieve(
        query=validated.text,
        top_k=5,
        filters={"user_id": validated.user_id}
    )

    # Harness: construct enriched request
    return EnrichedRequest(
        intent=validated.intent,
        entities=validated.entities,
        context=context,
        metadata=validated.metadata
    )
```

### Reason Harness

Controls how the model is invoked — not what it thinks, but how you ask it to think.

| Component | What It Does | Example Tech |
|---|---|---|
| Prompt Template Engine | Assemble system prompt, context, user input | Jinja2, Handlebars, custom builders |
| Strategy Selector | Choose reasoning approach (CoT, ReAct, direct) | Rule-based or classifier |
| Model Router | Pick which model to use based on task complexity | Custom router, LLM-as-judge |
| Token Budget Enforcer | Cap input/output tokens, truncate context if needed | Token counters, context window packers |
| Response Parser | Extract structured output from model response | JSON parsing, regex, function call extraction |

**Harness code example (pseudo):**
```python
def reason(request: EnrichedRequest) -> ReasoningResult:
    # Harness: select strategy
    strategy = strategy_selector.pick(request)  # "direct" | "cot" | "react"

    # Harness: select model
    model = model_router.route(request, strategy)  # opus | sonnet | haiku

    # Harness: build prompt
    prompt = prompt_builder.build(
        template=strategy.template,
        system=SYSTEM_PROMPT,
        context=request.context,
        user_input=request.text,
        max_tokens=token_budget.remaining()
    )

    # Model does the actual reasoning
    response = model.generate(prompt)

    # Harness: parse response
    return response_parser.parse(response, expected_format=strategy.output_format)
```

### Plan Harness

Structures the model's planning output into an executable graph.

| Component | What It Does | Example Tech |
|---|---|---|
| Task Graph Builder | Convert model's plan into a DAG of subtasks | Custom graph, NetworkX |
| Dependency Resolver | Determine execution order | Topological sort |
| Tool Selector | Map subtasks to available tools | Tool registry lookup |
| Feasibility Estimator | Predict if plan is achievable with current tools/budget | Heuristics, cost estimation |
| Plan Validator | Check plan for loops, missing deps, impossible steps | Static analysis |

### Act Harness

The heaviest harness engineering. This is where agents interact with the real world.

| Component | What It Does | Example Tech |
|---|---|---|
| Tool Registry | Catalog of available tools with schemas | MCP server registry, OpenAPI specs |
| Schema Validator | Validate tool call arguments before execution | JSON Schema, Pydantic |
| Auth Manager | Handle API keys, OAuth tokens, service accounts | Vault, credential stores |
| Execution Engine | Actually run the tool call | HTTP client, subprocess, SDK calls |
| Retry Handler | Retry transient failures with backoff | Exponential backoff, jitter |
| Circuit Breaker | Stop calling a tool that's consistently failing | Threshold-based, half-open checks |
| Timeout Manager | Kill long-running tool calls | Deadline-based, per-tool config |
| Concurrency Controller | Manage parallel tool calls | Thread pool, async semaphores |
| Result Normalizer | Standardize tool outputs for the model | Custom adapters per tool |

**Harness code example (pseudo):**
```python
def act(action: PlannedAction) -> ActionResult:
    tool = tool_registry.get(action.tool_name)

    # Harness: validate arguments
    validated_args = schema_validator.validate(action.args, tool.input_schema)

    # Harness: get credentials
    credentials = auth_manager.get_credentials(tool.auth_config)

    # Harness: execute with retry and circuit breaker
    for attempt in retry_handler.attempts(max=3, backoff="exponential"):
        if circuit_breaker.is_open(tool.name):
            return fallback_handler.handle(action)

        try:
            result = execution_engine.run(
                tool=tool,
                args=validated_args,
                credentials=credentials,
                timeout=timeout_manager.get_timeout(tool.name)
            )
            # Harness: normalize result
            return result_normalizer.normalize(result, tool.output_schema)

        except TransientError as e:
            attempt.retry(e)
        except PermanentError as e:
            circuit_breaker.record_failure(tool.name)
            return fallback_handler.handle(action, error=e)
```

### Observe Harness

Controls the agent's self-awareness — when to continue, when to stop, when to change course.

| Component | What It Does | Example Tech |
|---|---|---|
| Result Evaluator | Assess if the action achieved its goal | Rule-based checks, LLM-as-judge |
| Loop Counter | Track iterations, enforce max loops | Simple counter with threshold |
| Stuck Detector | Identify repeated failures or circular reasoning | Pattern matching on recent actions |
| Re-planning Trigger | Decide when to discard the current plan and re-plan | Failure count threshold, goal drift detection |
| Termination Logic | Multiple exit conditions (success, max loops, timeout, budget) | Composite condition checker |

**Harness code example (pseudo):**
```python
def observe(result: ActionResult, goal: Goal, state: LoopState) -> Decision:
    # Harness: check termination conditions
    if state.iterations >= MAX_ITERATIONS:
        return Decision.TERMINATE_MAX_LOOPS

    if state.total_cost >= COST_BUDGET:
        return Decision.TERMINATE_BUDGET

    # Harness: evaluate result
    evaluation = result_evaluator.evaluate(result, goal)

    if evaluation.goal_met:
        return Decision.RESPOND

    # Harness: detect stuck state
    if stuck_detector.is_stuck(state.recent_actions):
        return Decision.REPLAN_NEW_STRATEGY

    # Harness: continue loop
    state.iterations += 1
    return Decision.LOOP_BACK_TO_REASON
```

### Respond Harness

Formats and delivers the final output.

| Component | What It Does | Example Tech |
|---|---|---|
| Output Formatter | Structure response (markdown, JSON, HTML) | Template engines, serializers |
| Channel Adapter | Deliver via the right medium | Slack API, email, REST response, WebSocket push |
| Citation Attacher | Link claims to source documents | Reference tracking from retrieval step |
| Memory Writer | Persist outcomes to long-term memory | Vector store upsert, database write |
| Feedback Collector | Capture user satisfaction signals | Thumbs up/down, explicit ratings |

---

## Cross-Cutting Harness Layers

### Safety Harness

```mermaid
flowchart LR
    INPUT["Raw Input"] --> IF["Input Filter"]
    IF --> AGENT["Agent Loop"]
    AGENT --> TG["Tool Call Gate"]
    TG --> TOOL["Tool Execution"]
    TOOL --> AGENT
    AGENT --> OF["Output Filter"]
    OF --> USER["User"]

    HG["Human Gate"] -.->|"high-risk actions"| TG
    RL["Rate Limiter"] -.->|"all requests"| IF
    GC["Grounding Check"] -.->|"before output"| OF

    style IF fill:#e94560,stroke:#e94560,color:#fff
    style TG fill:#e94560,stroke:#e94560,color:#fff
    style OF fill:#e94560,stroke:#e94560,color:#fff
    style HG fill:#f39c12,stroke:#f39c12,color:#fff
    style RL fill:#f39c12,stroke:#f39c12,color:#fff
    style GC fill:#f39c12,stroke:#f39c12,color:#fff
```

| Checkpoint | When | What It Does |
|---|---|---|
| **Input filter** | Before Perceive | Block prompt injection, profanity, PII leakage, oversized payloads |
| **Tool call gate** | Before Act | Validate tool calls, check permissions, require approval for destructive actions |
| **Output filter** | Before Respond | Block hallucinated content, PII in responses, unsafe recommendations |
| **Rate limiter** | On every request | Prevent abuse, control cost, enforce fair usage |
| **Human gate** | Before irreversible actions | Pause and require human approval (delete, deploy, financial transactions) |
| **Grounding check** | Before Respond | Verify claims against retrieved sources, flag unsupported statements |

### Memory Harness

```mermaid
flowchart TD
    subgraph MEMORY_HARNESS ["🧠 Memory Harness"]
        direction TB
        EMBED["Embedding Pipeline<br/>(text → vectors)"]
        INDEX["Indexing Strategy<br/>(chunking, metadata)"]
        RETRIEVE["Retrieval Pipeline<br/>(query → ranked results)"]
        PACK["Context Packer<br/>(fit into token budget)"]
        WRITE["Writeback Pipeline<br/>(store outcomes)"]
        SUMMARIZE["Summarization<br/>(compress old context)"]
    end

    INPUT["Input"] --> RETRIEVE
    RETRIEVE --> PACK
    PACK --> MODEL["Model Context Window"]
    MODEL --> WRITE
    WRITE --> INDEX
    INDEX --> EMBED

    SUMMARIZE -->|"when context too large"| PACK

    style MEMORY_HARNESS fill:#1a1a2e,stroke:#0f3460,color:#fff
    style MODEL fill:#0f3460,stroke:#0f3460,color:#fff
```

| Component | What It Does | Key Decisions |
|---|---|---|
| **Embedding Pipeline** | Convert text to vectors for semantic search | Which embedding model? Chunk size? Overlap? |
| **Indexing Strategy** | Organize stored knowledge for fast retrieval | Metadata filters? Hierarchical chunking? Hybrid search? |
| **Retrieval Pipeline** | Find relevant context for the current request | Top-k? Re-ranking? MMR for diversity? |
| **Context Packer** | Fit retrieved context into the model's token budget | Priority ordering? Truncation strategy? Summary vs raw? |
| **Writeback Pipeline** | Store new knowledge after task completion | What to store? How to deduplicate? TTL? |
| **Summarization** | Compress old context to free up token budget | When to summarize? What fidelity to maintain? |

### Observability Harness

| Component | What It Does | Example Tech |
|---|---|---|
| **Trace Logger** | Record every step: input → reasoning → action → result | OpenTelemetry, LangSmith, Arize Phoenix |
| **Token Meter** | Track input/output tokens per step and per request | Custom counters, provider usage APIs |
| **Cost Calculator** | Real-time cost tracking against budgets | Per-model pricing tables, budget alerts |
| **Latency Tracker** | Measure time per step and end-to-end | Span-based tracing |
| **Error Classifier** | Categorize failures (transient, permanent, model, tool) | Error taxonomy, automatic tagging |
| **Dashboard** | Visualize agent health, success rates, cost trends | Grafana, Datadog, custom UI |
| **Alert Manager** | Fire alerts on anomalies (cost spike, error burst, stuck loop) | PagerDuty, Slack webhooks |

---

## Harness Engineering Patterns

### Orchestration Loop

The core pattern — a while loop that drives the entire agent.

```python
def run_agent(input: str, max_iterations: int = 10) -> str:
    state = AgentState(input=input)

    # Perceive (once)
    request = perceive(state.input)

    while state.iterations < max_iterations:
        # Reason
        reasoning = reason(request, state)

        # Short-circuit for simple tasks
        if reasoning.can_respond_directly:
            return respond(reasoning.response, state)

        # Plan (if needed)
        if reasoning.needs_planning:
            plan = plan_tasks(reasoning, state)
        else:
            plan = single_step_plan(reasoning)

        # Act
        for action in plan.next_actions():
            result = act(action)
            state.record_action(result)

            # Observe
            decision = observe(result, state.goal, state)

            if decision == Decision.RESPOND:
                return respond(result, state)
            elif decision == Decision.REPLAN:
                break  # Exit action loop, re-plan
            elif decision == Decision.TERMINATE:
                return respond_with_partial(state)

        state.iterations += 1

    # Max iterations reached
    return respond_with_timeout(state)
```

### Tool Registry

A central catalog of available tools with schemas, permissions, and metadata.

```python
class ToolRegistry:
    def register(self, tool: Tool):
        """Register a tool with its schema, auth, and constraints."""
        self.validate_schema(tool.input_schema)
        self.tools[tool.name] = ToolEntry(
            tool=tool,
            input_schema=tool.input_schema,
            output_schema=tool.output_schema,
            auth_config=tool.auth_config,
            rate_limit=tool.rate_limit,
            timeout=tool.timeout,
            requires_approval=tool.is_destructive,
            description=tool.description  # For model to understand when to use
        )

    def get_tool_descriptions(self) -> list[dict]:
        """Return schemas for the model's function calling interface."""
        return [entry.to_function_schema() for entry in self.tools.values()]
```

### Model Router

Route requests to different models based on task characteristics.

```mermaid
flowchart TD
    REQ["Incoming Request"] --> CLASSIFIER["Complexity Classifier<br/>(fast model)"]
    CLASSIFIER -->|"Simple"| FAST["Haiku / Flash<br/>💲"]
    CLASSIFIER -->|"Medium"| MID["Sonnet / GPT-4o<br/>💲💲💲"]
    CLASSIFIER -->|"Complex"| FRONTIER["Opus / o3<br/>💲💲💲💲💲"]
    CLASSIFIER -->|"Code-heavy"| CODE["Sonnet / GPT-4o<br/>💲💲💲"]
    CLASSIFIER -->|"Large context"| CONTEXT["Gemini 2.5 Pro<br/>💲💲💲💲"]

    style CLASSIFIER fill:#e94560,stroke:#e94560,color:#fff
    style FAST fill:#27ae60,stroke:#27ae60,color:#fff
    style MID fill:#f39c12,stroke:#f39c12,color:#fff
    style FRONTIER fill:#e74c3c,stroke:#e74c3c,color:#fff
    style CODE fill:#0f3460,stroke:#0f3460,color:#fff
    style CONTEXT fill:#533483,stroke:#533483,color:#fff
```

### Context Window Manager

The most underappreciated harness component. Manages what goes into the model's finite context.

```
Context Window Budget: 128,000 tokens
├── System Prompt:              2,000 tokens (fixed)
├── Tool Schemas:               3,000 tokens (fixed)
├── Retrieved Context (RAG):   15,000 tokens (dynamic)
├── Conversation History:      10,000 tokens (sliding window)
├── Current Request:            1,000 tokens (dynamic)
├── Scratchpad / Chain-of-Thought: 5,000 tokens (dynamic)
└── Reserved for Output:       10,000 tokens (reserved)
                               ───────
                        Used:  46,000 / 128,000
                     Remaining: 82,000 (buffer for long responses)
```

**Strategies when budget is tight:**
1. **Summarize** old conversation turns instead of including raw text
2. **Truncate** retrieved context to most relevant chunks
3. **Drop** tool schemas for tools unlikely to be needed
4. **Compress** scratchpad by keeping only key conclusions
5. **Upgrade** to a larger-context model (Gemini 2.5 Pro at 1M tokens)

### Circuit Breaker

Prevents cascading failures when a tool is down.

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: Failure threshold exceeded
    Open --> HalfOpen: Cooldown timer expires
    HalfOpen --> Closed: Probe request succeeds
    HalfOpen --> Open: Probe request fails

    Closed: Normal operation
    Closed: All calls go through
    Open: Tool is down
    Open: All calls go to fallback
    HalfOpen: Testing recovery
    HalfOpen: One probe call allowed
```

---

## Harness Maturity Model

Where does your agent harness sit today?

| Level | Name | Characteristics | Typical Setup |
|---|---|---|---|
| **L0** | Script | Single LLM call, no loop, no tools | `openai.chat.completions.create()` and that's it |
| **L1** | Basic Agent | Simple loop, 1-3 tools, conversation memory | LangChain/CrewAI quickstart, single model |
| **L2** | Production Agent | Retry logic, error handling, observability, safety filters | Custom harness or mature framework, CI/CD, monitoring |
| **L3** | Multi-Model Agent | Model routing, context management, cost optimization | Router + multiple models, budget controls, caching |
| **L4** | Multi-Agent System | Agent delegation, shared memory, coordinated planning | Orchestrator + specialists, graph DB, shared state |
| **L5** | Autonomous Platform | Self-improving, auto-scaling, self-healing, human oversight | Full MLOps, A/B testing, continuous evaluation, guardrail tuning |

**Most teams are at L1-L2.** The jump from L1 to L2 is where harness engineering becomes critical — that's when agents move from demos to production.

---

## Common Frameworks & Tools

These frameworks provide pre-built harness components. You can use them or build your own.

| Framework | Type | Strengths | Good For |
|---|---|---|---|
| **LangChain / LangGraph** | Full harness | Rich tool ecosystem, graph-based flows | Complex multi-step agents, rapid prototyping |
| **CrewAI** | Multi-agent | Easy agent delegation, role-based agents | Multi-agent workflows |
| **AutoGen** | Multi-agent | Conversational agents, group chat patterns | Research, collaborative agent systems |
| **Semantic Kernel** | Enterprise harness | .NET/Python, Microsoft ecosystem integration | Enterprise agents on Azure |
| **Haystack** | RAG-focused | Strong retrieval pipelines, modular | Search and QA agents |
| **LlamaIndex** | RAG-focused | Data connectors, indexing strategies | Knowledge-heavy agents |
| **Vercel AI SDK** | Frontend harness | Streaming, React integration, edge-ready | Web-based agent UIs |
| **MCP (Model Context Protocol)** | Tool standard | Universal tool connection protocol | Standardizing tool integration across agents |
| **OpenTelemetry + LangSmith** | Observability | Tracing, evaluation, debugging | Production monitoring and debugging |

**Build vs buy decision:**
- **Use a framework** when: prototyping, standard patterns, small team, speed matters
- **Build custom** when: unique requirements, high scale, need full control, framework overhead is unacceptable

---

## Building Your Own Harness — Checklist

A practical checklist for building a production-grade agent harness.

### Phase 1: Foundation (Week 1)
- [ ] Orchestration loop with max iteration limit
- [ ] Single model integration with prompt template
- [ ] 2-3 tool integrations with basic error handling
- [ ] Conversation history (session-scoped)
- [ ] Basic input/output logging

### Phase 2: Reliability (Week 2-3)
- [ ] Retry with exponential backoff for tool calls
- [ ] Timeout enforcement per tool
- [ ] Circuit breaker for external dependencies
- [ ] Fallback responses when tools fail
- [ ] Stuck detection (repeated identical actions)
- [ ] Input validation and sanitization

### Phase 3: Safety (Week 3-4)
- [ ] Input content filter (prompt injection, unsafe content)
- [ ] Output content filter (PII, hallucination flags)
- [ ] Human approval gate for destructive actions
- [ ] Rate limiting per user/session
- [ ] Audit logging for all tool calls and decisions

### Phase 4: Memory (Week 4-5)
- [ ] Vector store for long-term knowledge retrieval
- [ ] Context window packer with priority-based truncation
- [ ] Conversation summarization for long sessions
- [ ] Memory writeback after task completion

### Phase 5: Optimization (Week 5-8)
- [ ] Model router (cheap model for simple tasks, frontier for complex)
- [ ] Token usage tracking and cost dashboard
- [ ] Caching layer for repeated tool calls and embeddings
- [ ] Latency monitoring and optimization
- [ ] A/B testing framework for prompt variants

### Phase 6: Scale (Ongoing)
- [ ] Multi-agent delegation and coordination
- [ ] Shared memory across agents
- [ ] Auto-scaling based on load
- [ ] Continuous evaluation pipeline
- [ ] Self-healing (auto-restart, auto-fallback on degradation)

---

## Related

- [Example agent](../examples/README.md): a runnable version of the core harness pieces
- [Evaluation and Testing](evaluation.md): measuring whether the agent works
- [Security Threat Model](security.md): threats and the harness controls that address them
