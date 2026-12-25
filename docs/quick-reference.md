# AI Agent Architecture — Quick Reference

A one-page cheat sheet.

## The Loop

```
📥 Perceive → ⚙️ Reason → 📋 Plan → 🔧 Act → 🔍 Observe → (goal met) → 📤 Respond
                 ▲  │                              │              ▲
                 │  └──────── (simple task) ───────┼──────────────┘
                 └──────── (goal not met) ─────────┘
```

These are responsibilities, not separate model calls. A plain tool-calling loop covers most of them.

## Do You Need an Agent?

| If... | Use |
|---|---|
| One transformation of given input | A single model call |
| You can write the steps down in advance | A workflow |
| The steps depend on what is found along the way | A single agent |
| Subtasks are independent and too big for one context | Multiple agents |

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
| **Built-in reasoning** | Multi-step problems on current models | Raise or lower the effort setting |
| **Chain of Thought** | Models without built-in reasoning | Prompt to think step by step, then answer |
| **ReAct** | Tasks needing external data | Alternate: Thought → Action → Observation |
| **Tree of Thought** | Search-like problems (costly) | Explore multiple reasoning paths |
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
Transient error     → Retry with backoff (max 3 attempts), reads and idempotent writes only
Write timed out     → Check whether it went through before trying again
Tool unavailable    → Fallback to alternative tool
Permission denied   → Escalate to user
Repeated failure    → Change strategy entirely
Cut-off or refusal  → Not an answer: do not run its tool calls or return its text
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

Higher means more complex, not better.

## Model Tier by Task

| Task complexity | Tier |
|---|---|
| Simple: routing, classification, extraction | Small |
| Medium: Q&A, summarization, most tool-using agents | Balanced |
| Complex: long multi-step work, hard reasoning | Frontier |

Current model names and prices are in [Model Selection](models.md). Start with one model, and tune its effort setting before you add a router.

## Guardrails

| Check | Must have |
|---|---|
| User input | Sign-in, rate and size limits |
| Tool results | Treat as untrusted |
| Tool calls | Allow-list, argument limits, approval for risky actions |
| Output | Data checks, grounding |
| Whole run | Step, time, and cost limits, kill switch |

Enforce rules in code. Filters and prompts only reduce how often the limits are tested. See [Guardrails](guardrails.md).

## Context and Cost

- Keep the prompt prefix stable (tools, system prompt, history) so that caching works
- Load content just in time, and clear old tool results
- Compare cost per completed task, not per token

## Anti-Patterns to Avoid

| Don't | Do Instead |
|---|---|
| Build an agent when a workflow would do | Start with the simplest design |
| Retry every failed call | Retry only what is safe to repeat |
| Loop forever on failures | Set max iterations, change strategy after 2 attempts |
| Over-plan simple tasks | Direct response for simple questions |
| Call tools without checking results | Always evaluate in the Observe step |
| Stuff everything into context | Summarize old context, use retrieval |
| Check safety only at input | Apply guardrails at every stage |
| Single tool, no fallback | Build retry + fallback + graceful degradation |

## Key Insight

> An agent is a **loop**, not a pipeline. The reasoning engine sits at the center, repeatedly observing, thinking, acting, and checking. Everything else — safety, memory, monitoring — wraps around that loop.
