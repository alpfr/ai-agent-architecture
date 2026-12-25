# AI Agent Architecture — Quick Reference

A one-page cheat sheet.

## The Loop

```
📥 Perceive → ⚙️ Reason → 📋 Plan → 🔧 Act → 🔍 Observe ──┐
     ▲                                                        │
     └────────────── (goal not met? loop back) ───────────────┘
                            │
                      (goal met?)
                            │
                       📤 Respond
```

## Cross-Cutting Layers

| Layer | Purpose | Key Principle |
|---|---|---|
| 🛡️ Safety & Guardrails | Prevent harm | Active at every step, not just input |
| 🧠 Memory | Retain context | Read and written throughout the loop |
| 📊 Observability | Monitor health | Continuous, not just at the end |

## Loop Steps at a Glance

| Step | What It Does | Key Question |
|---|---|---|
| **1. Perceive** | Parse input, detect intent, retrieve context | What is being asked? |
| **2. Reason** | Evaluate complexity, decide approach | Can I answer directly, or do I need a plan? |
| **3. Plan** | Decompose task, select tools, order steps | What's the sequence of actions? |
| **4. Act** | Execute tools, APIs, code, sub-agents | Do the work |
| **5. Observe** | Evaluate results against the goal | Did it work? Am I done? |
| **6. Respond** | Format and deliver the final output | Present the result |

## Reasoning Strategies

| Strategy | When to Use | How It Works |
|---|---|---|
| **Direct** | Simple factual questions | Answer immediately, no planning |
| **Chain of Thought** | Multi-step reasoning | Think step-by-step, then answer |
| **ReAct** | Tasks needing external data | Alternate: Thought → Action → Observation |
| **Tree of Thought** | Ambiguous problems | Explore multiple reasoning paths |
| **Reflection** | High-stakes outputs | Generate → Critique → Revise |

## Memory Types

| Type | Lifespan | Example |
|---|---|---|
| **Working** | Current request | Context window contents |
| **Short-term** | Current session | Chat history, scratchpad |
| **Long-term** | Persistent | Vector stores, databases |
| **Episodic** | Historical | Past task outcomes, learned patterns |

## Error Handling Playbook

```
Transient error     → Retry with backoff (max 3 attempts)
Tool unavailable    → Fallback to alternative tool
Permission denied   → Escalate to user
Repeated failure    → Change strategy entirely
Unknown error       → Log, return partial result, notify
```

## Model vs Harness

| | Model | Harness |
|---|---|---|
| Role | Reasons and generates | Orchestrates, connects, constrains, observes |
| You build it? | No, you call it | Yes |
| Examples | Claude, GPT, Gemini, Llama | Loop control, tool registry, memory, guardrails, retries, routing, tracing |

Full detail: [Harness Engineering](harness-engineering.md).

## Harness Maturity

| Level | Name | Typical traits |
|---|---|---|
| L0 | Script | One LLM call, no loop |
| L1 | Basic agent | Simple loop, 1-3 tools, session memory |
| L2 | Production agent | Retries, safety filters, tracing |
| L3 | Multi-model agent | Model routing, context management, cost controls |
| L4 | Multi-agent system | Delegation, shared memory |
| L5 | Autonomous platform | Continuous evaluation, self-healing, human oversight |

## Model Tier by Task

| Task complexity | Tier | Examples (verify current names) |
|---|---|---|
| Simple: routing, classification, extraction | Small and fast | Claude Haiku, GPT-4o mini, Gemini Flash |
| Medium: Q&A, summarization, single-tool use | Balanced | Claude Sonnet, GPT-4o, Llama 70B |
| Complex: multi-step planning, multi-tool | Frontier | Claude Opus, o-series, Gemini Pro |

Model names, prices, and context windows change often. Check each provider's documentation. See [Model Selection](models.md) and [Use Cases](use-cases.md).

## Anti-Patterns to Avoid

| Don't | Do Instead |
|---|---|
| Loop forever on failures | Set max iterations, change strategy after 2 attempts |
| Over-plan simple tasks | Direct response for simple questions |
| Call tools without checking results | Always evaluate in the Observe step |
| Stuff everything into context | Summarize old context, use retrieval |
| Check safety only at input | Apply guardrails at every stage |
| Single tool, no fallback | Build retry + fallback + graceful degradation |

## Key Insight

> An agent is a **loop**, not a pipeline. The reasoning engine sits at the center, repeatedly observing, thinking, acting, and checking. Everything else — safety, memory, monitoring — wraps around that loop.
