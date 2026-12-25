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
  - [Tool Design](#tool-design)
  - [Model Router](#model-router)
  - [Context Window Manager](#context-window-manager)
  - [Prompt Caching](#prompt-caching)
  - [Durable Execution](#durable-execution)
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
| **Multi-agent coordination** | Splitting work, writing sub-agent instructions | Delegation, message passing, result aggregation, shared memory |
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
| Response Parser | Extract structured output from model response, and check why the model stopped | Provider structured outputs or strict tool schemas first, JSON parsing as a fallback |

**Harness code example (pseudo):**
```python
def reason(request: EnrichedRequest) -> ReasoningResult:
    # Harness: select strategy
    strategy = strategy_selector.pick(request)  # "direct" | "react", plus an effort level

    # Harness: select model
    model = model_router.route(request, strategy)  # small | balanced | frontier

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

    # Harness: approval covers these exact arguments
    if tool.requires_approval and not approvals.granted(tool.name, validated_args):
        return ActionResult.denied("needs human approval")

    # Harness: get credentials (never shown to the model)
    credentials = auth_manager.get_credentials(tool.auth_config)

    # Harness: repeat only what is safe to repeat
    max_attempts = 3 if tool.read_only or tool.idempotent else 1

    for attempt in range(max_attempts):
        if circuit_breaker.is_open(tool.name):
            return fallback_handler.handle(action)

        try:
            result = execution_engine.run(
                tool=tool,
                args=validated_args,
                credentials=credentials,
                timeout=timeout_manager.get_timeout(tool.name)
            )
            circuit_breaker.record_success(tool.name)
            # Harness: normalize result
            return result_normalizer.normalize(result, tool.output_schema)

        except TransientError:
            # Outages show up as transient errors, so these must trip the breaker
            circuit_breaker.record_failure(tool.name)
            if attempt + 1 < max_attempts:
                sleep(backoff_with_jitter(attempt))
        except PermanentError as e:
            # Bad input or missing permission: the tool is healthy, so tell the model
            return ActionResult.error(e)

    if max_attempts == 1:
        return ActionResult.error("outcome unknown: check state before trying again")
    return fallback_handler.handle(action)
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
    # Harness: evaluate the result first, so a success on the last step still counts
    if result_evaluator.evaluate(result, goal).goal_met:
        return Decision.RESPOND

    # Harness: check hard limits (the loop itself counts iterations)
    if state.total_cost >= COST_BUDGET or state.elapsed >= TIME_BUDGET:
        return Decision.TERMINATE

    # Harness: detect stuck state
    if stuck_detector.is_stuck(state.recent_actions):
        return Decision.REPLAN

    return Decision.CONTINUE
```

In a simple tool-calling loop you do not need a separate evaluator. The model sees the tool result and either calls another tool or answers. Add an evaluator when you have a check the model cannot talk its way past, such as tests, a schema, or a database lookup.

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

Filters reduce risk but can be bypassed, so back them with limits in code. See [Guardrails](guardrails.md).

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

    for state.iteration in range(max_iterations):
        # Reason
        reasoning = reason(request, state)

        # Cut off or refused: not an answer, and any tool call in it may be incomplete
        if not reasoning.finished_normally:
            return respond_with_partial(state, reason=reasoning.stop_reason)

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
            state.record_action(action, result)  # save before moving on

            # Observe
            decision = observe(result, state.goal, state)

            if decision == Decision.RESPOND:
                return respond(result, state)
            if decision == Decision.TERMINATE:
                return respond_with_partial(state, reason="budget")
            if decision == Decision.REPLAN:
                break  # exit the action loop and reason again
            # Decision.CONTINUE: next action

    # Max iterations reached
    return respond_with_partial(state, reason="max_iterations")
```

For a version that runs, see the [example agent](../examples/README.md).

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
            read_only=tool.read_only,
            idempotent=tool.idempotent,  # safe to retry?
            requires_approval=tool.is_destructive,
            description=tool.description  # For model to understand when to use
        )

    def get_tool_descriptions(self) -> list[dict]:
        """Return schemas for the model's function calling interface."""
        return [entry.to_function_schema() for entry in self.tools.values()]
```

### Tool Design

Tool definitions are prompts. The model chooses tools by name, description, and schema, so unclear tools cause wrong calls that no amount of loop logic fixes.

- **Offer few, distinct tools.** If a person cannot say which of two tools fits, the model cannot either.
- **Build around tasks, not endpoints.** One `schedule_meeting` tool beats `list_users`, `list_events`, and `create_event`.
- **Name things plainly.** Use `customer_id`, not `id`. Group related tools with a prefix, such as `orders_search` and `orders_refund`.
- **Return what the next step needs.** Prefer readable fields over raw identifiers. Paginate, filter, or truncate long results, and say when you did.
- **Write errors that help.** "`date` must be YYYY-MM-DD, got 12/25" lets the model fix the call. A stack trace does not.
- **Give risky actions their own tool.** A typed `send_email` tool can be gated and logged. The same action inside a general shell tool is hard to spot.
- **Load large tool sets on demand.** With dozens of tools, let the agent search for the ones it needs instead of sending every schema each time.

Improve tools the way you improve prompts: run realistic tasks, read the transcripts, and fix what confused the model.

### Model Router

Route requests to different models based on task characteristics. Measure one model at a lower effort setting before you build a router. It is simpler, and it keeps the prompt cache, which is lost when a conversation changes models. If you do route, do it per task or per sub-agent, not in the middle of a conversation.

```mermaid
flowchart TD
    REQ["Incoming Request"] --> CLASSIFIER["Complexity Classifier<br/>(fast model)"]
    CLASSIFIER -->|"Simple"| FAST["Small model"]
    CLASSIFIER -->|"Medium"| MID["Balanced model"]
    CLASSIFIER -->|"Complex"| FRONTIER["Frontier model"]

    style CLASSIFIER fill:#e94560,stroke:#e94560,color:#fff
    style FAST fill:#27ae60,stroke:#27ae60,color:#fff
    style MID fill:#f39c12,stroke:#f39c12,color:#fff
    style FRONTIER fill:#e74c3c,stroke:#e74c3c,color:#fff
```

See [Model Selection](models.md) for current models in each tier.

### Context Window Manager

The most underappreciated harness component. Manages what goes into the model's finite context.

Aim for the smallest set of high-value tokens that lets the model do the next step. Recall drops as the window fills, so set your own budget well below the model's limit. An illustrative split:

```
Working budget: 100,000 tokens (your choice, not the model's maximum)
├── System prompt:               2,000  (fixed, cached)
├── Tool schemas:                3,000  (fixed, cached)
├── Retrieved context:          15,000  (dynamic)
├── History and tool results:   50,000  (grows, so compact it)
├── Current request:             1,000  (dynamic)
└── Reserved for output:        16,000  (includes reasoning tokens on many models)
                                ───────
                         Used:  87,000   Headroom: 13,000
```

**Strategies, roughly in the order to try them:**
1. **Load just in time.** Keep file paths, IDs, and queries in context, and fetch the content with a tool when it is needed
2. **Clear old tool results.** They are usually the largest and least useful part of a long history
3. **Keep notes outside the window.** Write decisions and progress to a file or store, and read them back later
4. **Compact.** Summarize the conversation and continue from the summary. Keep decisions, open problems, and exact identifiers
5. **Isolate.** Give a noisy subtask to a sub-agent that returns only a short summary
6. **Load fewer tools.** Decide the tool set at the start, or use on-demand tool search

A larger window postpones the problem. It does not solve it.

### Prompt Caching

An agent resends its whole history on every step, so caching is often the largest cost and latency saving available. Providers match caches on an exact prefix, and any change invalidates everything after it.

- Put stable content first: tool schemas, then the system prompt, then the conversation.
- Append to history. Do not edit or reorder earlier turns, except when you compact on purpose.
- Keep timestamps, request IDs, and other changing values out of the system prompt.
- Serialize tools in a fixed order, and do not add or remove them mid-conversation.
- Track the cache hit rate. If it is near zero across steps, something in the prefix is changing.

### Durable Execution

An in-memory loop loses everything when the process restarts. For tasks that run longer than a request, or that wait for a human:

- **Checkpoint after every step.** Store the history, the plan, and each tool result.
- **Record intent before a write, and the result after it.** On resume, you can then tell "never started" from "outcome unknown".
- **Send idempotency keys** on writes, derived from the task and step, so that a replay is harmless.
- **Release resources while waiting for approval.** Save the pending call, stop, and resume when the answer arrives.

A workflow engine or a framework with checkpointing gives you most of this. Build it yourself only for simple cases.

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
| **L0** | Script | Single LLM call, no loop, no tools | One API call and that's it |
| **L1** | Basic Agent | Simple loop, 1-3 tools, conversation memory | LangChain/CrewAI quickstart, single model |
| **L2** | Production Agent | Retry logic, error handling, observability, safety filters | Custom harness or mature framework, CI/CD, monitoring |
| **L3** | Multi-Model Agent | Model routing, context management, cost optimization | Router + multiple models, budget controls, caching |
| **L4** | Multi-Agent System | Agent delegation, shared memory, coordinated planning | Orchestrator + specialists, graph DB, shared state |
| **L5** | Autonomous Platform | Continuously evaluated, auto-scaling, self-healing, human oversight | Full MLOps, A/B testing, continuous evaluation, guardrail tuning |

**Higher is not better.** The levels describe complexity, not quality. A well-tested L2 agent is the right end point for many products. Move up only when an evaluation shows the current level is the limit. The jump from L1 to L2 is where harness engineering becomes critical, because that is when agents move from demos to production.

---

## Common Frameworks & Tools

These frameworks provide pre-built harness components. You can use them or build your own.

| Framework | Type | Strengths | Good For |
|---|---|---|---|
| **LangChain / LangGraph** | Full harness | Rich tool ecosystem, graph-based flows | Complex multi-step agents, rapid prototyping |
| **CrewAI** | Multi-agent | Easy agent delegation, role-based agents | Multi-agent workflows |
| **Microsoft Agent Framework** | Enterprise harness | .NET/Python, successor to AutoGen and Semantic Kernel | Enterprise agents on Azure |
| **Provider agent SDKs** (Claude Agent SDK, OpenAI Agents SDK, Google ADK) | Full harness | Maintained by the model provider, built-in loop and tools | Teams committed mainly to one provider |
| **Haystack** | RAG-focused | Strong retrieval pipelines, modular | Search and QA agents |
| **LlamaIndex** | RAG-focused | Data connectors, indexing strategies | Knowledge-heavy agents |
| **Vercel AI SDK** | Frontend harness | Streaming, React integration, edge-ready | Web-based agent UIs |
| **MCP (Model Context Protocol)** | Tool standard | Universal tool connection protocol | Standardizing tool integration across agents |
| **OpenTelemetry + LangSmith** | Observability | Tracing, evaluation, debugging | Production monitoring and debugging |

> **AutoGen:** its repository says it is no longer maintained by Microsoft and points to Microsoft Agent Framework. Do not start new projects on it.

**Build vs buy decision:**
- **Use a framework** when: prototyping, standard patterns, small team, speed matters
- **Build custom** when: unique requirements, high scale, need full control, framework overhead is unacceptable

---

## Building Your Own Harness — Checklist

A practical checklist for building a production-grade agent harness. The order matters more than the pace. Evaluation and approval gates come first, because they are hard to add later and everything after them depends on them. Skip phases 4 to 6 until you have evidence that you need them.

### Phase 1: Foundation
- [ ] Confirmed that a single call or a workflow is not enough ([decision guide](architecture.md#do-you-need-an-agent))
- [ ] Orchestration loop with iteration, time, and token limits
- [ ] Single model integration, with the stop reason checked on every response
- [ ] 2-3 well-described tools with argument validation and helpful errors
- [ ] Human approval gate for destructive actions, denied by default
- [ ] Least-privilege credentials, kept out of prompts and logs
- [ ] A trace of every model call and tool call
- [ ] 20 or more realistic test cases with a recorded baseline ([Evaluation](evaluation.md))

### Phase 2: Reliability
- [ ] Retry with exponential backoff, for reads and idempotent writes only
- [ ] Timeout enforcement per tool
- [ ] Circuit breaker for external dependencies
- [ ] Fallback responses when tools fail
- [ ] Stuck detection (repeated identical actions)
- [ ] Checkpoints and resume for long or interruptible tasks
- [ ] Prompt caching, with the hit rate tracked

### Phase 3: Safety in Depth
- [ ] Review against the [threat model](security.md), including untrusted tool results
- [ ] Input and output filters as a second layer
- [ ] Rate limiting per user/session
- [ ] Tamper-resistant audit log and a kill switch
- [ ] Adversarial test cases in the evaluation set

### Phase 4: Memory and Context
- [ ] Clearing of old tool results, and compaction for long sessions
- [ ] Notes or files that persist across sessions
- [ ] Retrieval over your own content. Start with plain search, and add a vector store if recall is not good enough
- [ ] Validated memory writeback, isolated per user or tenant

### Phase 5: Optimization
- [ ] Token usage and cost per completed task on a dashboard
- [ ] Effort settings tuned per route
- [ ] Model router, if one model at lower effort is not enough
- [ ] Caching for repeated tool calls and embeddings
- [ ] A/B testing for prompt and model changes

### Phase 6: Scale
- [ ] Sub-agents for independent, read-heavy work
- [ ] Auto-scaling based on load
- [ ] Continuous evaluation on production samples
- [ ] Automatic restart and fallback on degradation

---

## Related

- [Example agent](../examples/README.md): a runnable version of the core harness pieces
- [Evaluation and Testing](evaluation.md): measuring whether the agent works
- [Security Threat Model](security.md): threats and the harness controls that address them
- [Using LLMs in Agents](llm-guidelines.md): instructions, reliable output, and model failures
- [Operations and Usage](operations.md): releasing, running, and using the agent
