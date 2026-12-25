# AI Agent Architecture — Full Guide

## Table of Contents

- [Overview](#overview)
- [Do You Need an Agent?](#do-you-need-an-agent)
- [Cross-Cutting Layers](#cross-cutting-layers)
  - [Layer A: Safety & Guardrails](#layer-a-safety--guardrails)
  - [Layer B: Memory](#layer-b-memory)
  - [Layer C: Observability & Control](#layer-c-observability--control)
- [The Agent Loop](#the-agent-loop)
  - [Step 1: Perceive](#step-1-perceive)
  - [Step 2: Reason](#step-2-reason)
  - [Step 3: Plan](#step-3-plan)
  - [Step 4: Act](#step-4-act)
  - [Step 5: Observe](#step-5-observe)
  - [Step 6: Respond](#step-6-respond)
- [Harness Responsibilities by Step](#harness-responsibilities-by-step)
- [Common Patterns](#common-patterns)
- [Anti-Patterns](#anti-patterns)

> 📖 **Looking for real-world applications and model recommendations?** See [Use Cases](use-cases.md) and [Model Selection](models.md).
>
> 💬 **Working on the model side: instructions, output, and failures?** See [Using LLMs in Agents](llm-guidelines.md).
>
> 🔩 **Want to understand the engineering that wraps the model?** See [Harness Engineering](harness-engineering.md).
>
> ✅ **Testing and protecting an agent?** See [Evaluation](evaluation.md) and [Security](security.md).
>
> 🚦 **Releasing, running, or using an agent?** See [Operations and Usage](operations.md) and [Compliance](compliance.md).

---

## Overview

An AI agent is a system that **perceives** its environment, **reasons** about what to do, **takes actions**, and **observes** the results — repeating this cycle until a goal is met.

This is fundamentally different from a single LLM call. A chatbot generates one response. An agent loops: it thinks, acts, checks, and adapts.

```
┌──────────────────────────────────────────────────────────────┐
│              CROSS-CUTTING LAYERS (always active)            │
│    Safety & Guardrails  |  Memory  |  Observability          │
│                                                              │
│  ┌──────────┐     ┌──────────┐     ┌──────────┐              │
│  │ Perceive │────▶│  Reason  │────▶│   Plan   │              │
│  └──────────┘     └──┬────▲──┘     └────┬─────┘              │
│                      │    │             │                    │
│             (simple) │    │ (goal       │                    │
│         ┌────────────┘    │  not met)   │                    │
│         ▼                 │             ▼                    │
│  ┌──────────┐     ┌───────┴──┐     ┌──────────┐              │
│  │ Respond  │◀────│ Observe  │◀────│   Act    │              │
│  └──────────┘     └──────────┘     └──────────┘              │
│             (goal met)                                       │
└──────────────────────────────────────────────────────────────┘
```

**The six steps are responsibilities, not six model calls.** In most agents built today, one model turn covers Reason, Plan, and the choice of action, and the next turn covers Observe. Start with a single loop: call the model, run the tools it asks for, return the results, repeat. Split a step into its own call or model only when an [evaluation](evaluation.md) shows that it helps.

---

## Do You Need an Agent?

Use the simplest design that does the job. Each step up this table adds cost, latency, and ways to fail.

| Design | Who controls the steps | Use when |
|---|---|---|
| **Single model call** (with retrieval or examples if needed) | Your code | The task is one transformation: classify, extract, summarize, answer from given text |
| **Workflow** | Your code, with model calls at fixed points | You can write the steps down in advance |
| **Single agent** | The model, inside harness limits | The steps depend on what the agent finds along the way |
| **Multi-agent system** | A coordinating model | Subtasks are independent, and one context window cannot hold the work |

Choose an agent only if all four answers are yes:

1. **Is the path unpredictable?** If you can draw the flowchart, build the flowchart.
2. **Is the task worth the extra tokens and time?**
3. **Can the model do each part reliably?** Test the hardest part by itself first.
4. **Can mistakes be caught and undone?** If not, add tests, approvals, or rollback before adding autonomy.

**Workflow patterns to try first:**

| Pattern | How it works | Example |
|---|---|---|
| Prompt chaining | Each call works on the previous output, with checks between | Outline, check, then draft |
| Routing | Classify the input, then send it to a specialized path | Refund, technical, and general support queues |
| Parallelization | Run independent parts, or several attempts, at once | Review one diff for security, style, and tests |
| Orchestrator-workers | One call splits the work, workers do it, one call merges | Edits across a number of files not known in advance |
| Evaluator-optimizer | One call drafts, another critiques, repeat | Translation with a clear quality rubric |

These pattern names come from Anthropic's [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents).

---

## Cross-Cutting Layers

These are not steps. They run continuously across every cycle of the loop.

### Layer A: Safety & Guardrails

| Capability | Description |
|---|---|
| Identity & Auth | Verify who is making the request and what they're allowed to do |
| Input Filtering | Block prompt injection, adversarial inputs, and unsafe content |
| Output Filtering | Prevent the agent from returning harmful or hallucinated content |
| Rate Limiting | Control usage to prevent abuse and runaway costs |
| Human-in-the-Loop | Gate critical or irreversible actions behind human approval |
| Grounding Checks | Validate LLM outputs against source data to reduce hallucination |

**Why it's a layer, not a step:** A safety check only at input misses unsafe tool calls, hallucinated outputs, or prompt injection via retrieved documents. Safety must wrap every stage. See [Guardrails](guardrails.md) for what to check at each point.

### Layer B: Memory

| Type | Scope | Example |
|---|---|---|
| Working Memory | Current request | Active conversation context, context window contents |
| Short-Term Memory | Current session | Recent messages, intermediate results, scratchpad |
| Long-Term Memory | Persistent | Vector stores, databases, knowledge bases |
| Episodic Memory | Historical | Outcomes of past tasks, learned strategies, user preferences |

**Why it's a layer, not a step:** Memory is accessed during perception (retrieving context), during reasoning (RAG — retrieval-augmented generation), during planning (recalling what worked before), and after actions (storing results). It's not a one-time lookup.

**Key architectural concern:** Context is a limited budget even when the window is large. Recall gets worse as the window fills, so a million-token window is not a reason to load everything. The memory system must decide what to include, what to summarize, and what to leave in external storage. See [Context Window Manager](harness-engineering.md#context-window-manager).

### Layer C: Observability & Control

| Capability | Description |
|---|---|
| Tracing | Log every reasoning step, tool call, and decision for debugging |
| Metrics | Track latency, token usage, cost per task, success rates |
| Error Detection | Identify failures, infinite loops, and degraded performance |
| Alerting | Notify operators when thresholds are breached |
| Kill Switch | Ability to halt the agent mid-execution |
| Audit Trail | Immutable record of all actions for compliance and review |

**Why it's a layer, not a step:** Monitoring only at the end means you discover a runaway loop after it's burned through your token budget. Observability must be continuous.

---

## The Agent Loop

The core cycle. Repeats until the goal is satisfied or a termination condition is reached (max iterations, timeout, unrecoverable error).

### Step 1: Perceive

**Goal:** Turn raw input into a rich, understood request.

```mermaid
graph LR
    A["Raw Input"] --> B["Parse & Normalize"]
    B --> C["Detect Intent"]
    C --> D["Extract Entities"]
    D --> E["Retrieve Memory Context"]
    E --> F["Enriched Request"]

    style A fill:#2d3436,stroke:#636e72,color:#fff
    style F fill:#0f3460,stroke:#0f3460,color:#fff
```

**What happens:**
- Receive input from any channel — text, voice, API call, event trigger, another agent
- Parse and normalize into a structured format
- Detect intent — what the user actually wants
- Extract entities and constraints — names, dates, parameters, requirements
- Retrieve relevant context from memory — past conversations, user preferences, domain knowledge

**Key consideration:** The quality of perception directly limits everything downstream. A misunderstood intent leads to a correct plan for the wrong problem.

### Step 2: Reason

**Goal:** The brain. Decides what to do and how.

```mermaid
graph TD
    A["Enriched Request"] --> B{"Simple enough to answer directly?"}
    B -->|Yes| C["Generate Direct Response"]
    B -->|No| D["Move to Planning"]
    C --> E["Step 6: Respond"]
    D --> F["Step 3: Plan"]

    style A fill:#2d3436,stroke:#636e72,color:#fff
    style B fill:#e94560,stroke:#e94560,color:#fff
    style C fill:#0f3460,stroke:#0f3460,color:#fff
    style D fill:#0f3460,stroke:#0f3460,color:#fff
```

**What happens:**
- Evaluate the request against current context and capabilities
- Decide: can this be answered directly, or does it need a multi-step plan?
- If simple → generate response and skip to Step 6
- If complex → move to Step 3
- Set how much the model reasons. Most current models reason internally and expose an effort or thinking setting. Tune that setting first
- Apply explicit strategies where they still add something:
  - **ReAct** — interleave reasoning and action. This is what a tool-calling loop does by default
  - **Reflection** — critique a draft before committing. It works best against something concrete, such as test results or a rubric
  - **Chain of Thought (CoT)** — prompt the model to think step by step. Useful for models without built-in reasoning, usually redundant for the rest
  - **Tree of Thought** — explore multiple reasoning paths. Costly, so reserve it for search-like problems

**Key consideration:** The "simple vs complex" decision is itself a skill. Over-planning simple tasks wastes resources. Under-planning complex tasks leads to failures.

### Step 3: Plan

**Goal:** Turn a complex goal into an executable sequence.

```mermaid
graph TD
    A["Complex Task"] --> B["Decompose into Subtasks"]
    B --> C["Identify Dependencies"]
    C --> D["Select Tools & Agents"]
    D --> E["Estimate Feasibility"]
    E --> F{"Multi-agent needed?"}
    F -->|Yes| G["Delegate to Sub-agents"]
    F -->|No| H["Execute Sequentially"]
    G --> I["Execution Plan"]
    H --> I

    style A fill:#2d3436,stroke:#636e72,color:#fff
    style F fill:#e94560,stroke:#e94560,color:#fff
    style I fill:#0f3460,stroke:#0f3460,color:#fff
```

**What happens:**
- Decompose the task into subtasks
- Define dependencies and execution order
- Identify which tools, APIs, or agents are needed for each subtask
- Estimate feasibility and flag risks
- For multi-agent systems — delegate subtasks to specialized agents
- Build an execution plan with clear success criteria for each step

**Key consideration:** Plans should be lightweight and adaptive. Over-specified plans break on first contact with reality. The agent should be able to re-plan when a step fails.

### Step 4: Act

**Goal:** Do real work in the outside world.

```mermaid
graph TD
    A["Execution Plan"] --> B["Select Next Action"]
    B --> C{"Action Type"}
    C -->|Tool Call| D["APIs, Databases, Code Exec"]
    C -->|MCP| E["File I/O, External Services"]
    C -->|Sub-agent| F["Delegate to Specialist"]
    D --> G["Handle Result"]
    E --> G
    F --> G
    G -->|Success| H["Record & Continue"]
    G -->|Failure| I{"Retry Strategy"}
    I -->|Retry| B
    I -->|Fallback| J["Alternative Approach"]
    I -->|Escalate| K["Ask User / Human Review"]

    style A fill:#2d3436,stroke:#636e72,color:#fff
    style C fill:#e94560,stroke:#e94560,color:#fff
    style I fill:#e94560,stroke:#e94560,color:#fff
```

**What happens:**
- Execute the next step in the plan
- Call tools — APIs, databases, code execution, file I/O
- Handle several tool calls in one turn. Run independent reads in parallel, keep writes in order, and return every result
- Connect through protocols — MCP (Model Context Protocol), function calling, plugin systems
- Handle errors with a strategy:
  - **Retry** with backoff for transient failures, but only if repeating the action is safe (see below)
  - **Fallback** to alternative tools or approaches
  - **Degrade gracefully** — return partial results rather than nothing
  - **Escalate** — ask the user when stuck
- Record action results and feed them back into memory

**Retries and side effects:** A timeout on a write does not mean the write failed. Retrying a payment or an email can do it twice. Retry reads freely. Retry writes only with an idempotency key, or after checking whether the first attempt went through.

**Key consideration:** MCP is a protocol for tool integration, not a separate architectural layer. It belongs here alongside function calling and other tool interfaces.

### Step 5: Observe

**Goal:** Close the feedback loop. This is what makes an agent an agent.

```mermaid
graph TD
    A["Action Result"] --> B["Evaluate Output"]
    B --> C{"Goal Met?"}
    C -->|Yes| D["Step 6: Respond"]
    C -->|Partial| E["Update Context & Re-plan"]
    C -->|No| F{"Stuck?"}
    F -->|No| G["Loop to Step 2"]
    F -->|Yes| H["Change Strategy or Escalate"]
    E --> G

    style A fill:#2d3436,stroke:#636e72,color:#fff
    style C fill:#e94560,stroke:#e94560,color:#fff
    style F fill:#e94560,stroke:#e94560,color:#fff
```

**What happens:**
- Evaluate the result — did the action succeed?
- Check against the original goal — is the task complete?
- If complete → move to Step 6
- If partially complete → update context, possibly re-plan, continue
- If failed → loop back to Step 2 with new context
- If stuck (repeated failures) → change strategy, try a different approach, or ask the user

**Key consideration:** Without observation, you have automation, not agency. The observe step is the difference between "do this list of things" and "achieve this goal."

### Step 6: Respond

**Goal:** Deliver a clear, complete result.

**What happens:**
- Format the final output for the user and channel
- Adapt presentation — text, structured data, UI components, files
- Summarize actions taken if relevant to the user
- Run final safety checks on the output
- Update long-term memory with outcomes and learnings

---

## Harness Responsibilities by Step

The model does the reasoning in each step. The harness is the code that surrounds it. Details and code sketches are in [Harness Engineering](harness-engineering.md).

| Step | What the model does | What the harness does |
|---|---|---|
| Perceive | Interprets intent and entities | Parses and validates input, adapts channels, triggers memory retrieval |
| Reason | Thinks through the problem | Builds the prompt, picks the reasoning strategy and model, enforces token budgets |
| Plan | Proposes subtasks | Builds the task graph, resolves dependencies, maps subtasks to tools |
| Act | Chooses which tool to call | Registers tools, validates arguments, manages credentials, retries, timeouts, circuit breakers |
| Observe | Judges whether the result looks right | Counts iterations, detects stuck loops, enforces budgets and termination, triggers re-planning |
| Respond | Drafts the answer | Formats output, adapts to the channel, runs final safety checks, writes back to memory |

---

## Common Patterns

### ReAct (Reason + Act)

The most common agent pattern. The agent alternates between reasoning and acting in a tight loop:

```
Thought: I need to find the user's order status
Action: query_database(order_id="12345")
Observation: Order shipped on Dec 20, tracking #ABC123
Thought: I have the info, I can respond
Response: Your order shipped on Dec 20. Tracking: ABC123
```

### Multi-Agent Delegation

A coordinator agent breaks the task apart and delegates to specialists:

```
Coordinator → Research Agent A (topic 1) ─┐
            → Research Agent B (topic 2) ─┼→ Coordinator writes the report → Review Agent
            → Research Agent C (topic 3) ─┘
```

**When it helps:** subtasks are independent and mostly read-only (research, search, review), or they produce a lot of text that the coordinator does not need to see. Each sub-agent works in a clean context and returns a short summary.

**When it hurts:** subtasks depend on each other or edit the same thing. Agents that cannot see each other's decisions make conflicting ones. Cost also rises: Anthropic [reported](https://www.anthropic.com/engineering/multi-agent-research-system) that its agents used about 4 times the tokens of a chat, and its multi-agent systems about 15 times.

**Rules of thumb:** start with one agent. Give each sub-agent a goal, an output format, the tools it may use, and clear boundaries. Keep writes in one agent.

### Human-in-the-Loop

For high-stakes actions, the agent pauses and asks for approval:

```
Agent: I'm about to delete 1,500 records from the production database.
       Here's the query I'll run: [shows query]
       Approve? [Yes / No / Modify]
```

Approve the exact call, not the general idea. If the arguments change after approval, ask again. Keep approvals rare enough that people still read them.

### Long-Running Tasks

Work that outlasts one context window or one process needs state outside the model:

- **Save progress as you go.** Record finished steps and tool results so that a crash resumes from the last step instead of repeating side effects.
- **Keep notes the next session can use.** A task list with pass or fail status, a short progress log, and version control work well.
- **Do one piece at a time** and leave the work in a clean state after each one.
- **Verify end to end** before marking a piece done. Do not rely on the agent's own claim that it finished.

---

## Anti-Patterns

| Anti-Pattern | Problem | Fix |
|---|---|---|
| Agent by default | A loop is used where one call or a fixed workflow would do | Start with the [simplest design](#do-you-need-an-agent) |
| Infinite loops | Agent retries the same failing action forever | Set max iterations, detect repeated failures, change strategy after 2 attempts |
| Over-planning | Agent spends more time planning than executing | Use lightweight plans, re-plan adaptively |
| Blind tool calling | Agent calls tools without checking if the result makes sense | Always evaluate results in the Observe step |
| Memory bloat | Stuffing everything into context | Summarize old context, use retrieval over stuffing |
| Unsafe retries | A timed-out write is repeated and applied twice | Retry only idempotent actions, otherwise check state first |
| Too many overlapping tools | The model picks the wrong one | Offer a small set of distinct tools |
| Treating cut-off output as final | A truncated or refused turn is returned as the answer | Check why the model stopped before using its output |
| Outdated scaffolding | Workarounds for an older model hold back a newer one | Re-test each workaround on every model upgrade, and delete those that no longer help |
| Safety as afterthought | Only checking safety at input | Apply guardrails at every stage |
| Single point of failure | No fallback when a tool or API is unavailable | Build retry, fallback, and graceful degradation into the Act step |
