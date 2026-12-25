# AI Agent Architecture — Full Guide

## Table of Contents

- [Overview](#overview)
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
> 🔩 **Want to understand the engineering that wraps the model?** See [Harness Engineering](harness-engineering.md).
>
> ✅ **Testing and protecting an agent?** See [Evaluation](evaluation.md) and [Security](security.md).

---

## Overview

An AI agent is a system that **perceives** its environment, **reasons** about what to do, **takes actions**, and **observes** the results — repeating this cycle until a goal is met.

This is fundamentally different from a single LLM call. A chatbot generates one response. An agent loops: it thinks, acts, checks, and adapts.

```
┌─────────────────────────────────────────────────────┐
│           CROSS-CUTTING LAYERS (always active)       │
│  ┌─────────────┐ ┌──────────┐ ┌───────────────────┐ │
│  │   Safety &   │ │  Memory  │ │  Observability &  │ │
│  │  Guardrails  │ │  System  │ │     Control       │ │
│  └─────────────┘ └──────────┘ └───────────────────┘ │
│                                                      │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐      │
│   │ Perceive │───▶│  Reason  │───▶│   Plan   │      │
│   └──────────┘    └────┬─────┘    └────┬─────┘      │
│        ▲               │               │             │
│        │          (simple)         (complex)         │
│        │               │               │             │
│        │               ▼               ▼             │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐      │
│   │ Observe  │◀───│ Respond  │◀───│   Act    │      │
│   └──────────┘    └──────────┘    └──────────┘      │
│        │                                             │
│        └──── (goal not met? loop back to Reason) ──▶ │
│                                                      │
└─────────────────────────────────────────────────────┘
```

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

**Why it's a layer, not a step:** A safety check only at input misses unsafe tool calls, hallucinated outputs, or prompt injection via retrieved documents. Safety must wrap every stage.

### Layer B: Memory

| Type | Scope | Example |
|---|---|---|
| Working Memory | Current request | Active conversation context, context window contents |
| Short-Term Memory | Current session | Recent messages, intermediate results, scratchpad |
| Long-Term Memory | Persistent | Vector stores, databases, knowledge bases |
| Episodic Memory | Historical | Outcomes of past tasks, learned strategies, user preferences |

**Why it's a layer, not a step:** Memory is accessed during perception (retrieving context), during reasoning (RAG — retrieval-augmented generation), during planning (recalling what worked before), and after actions (storing results). It's not a one-time lookup.

**Key architectural concern:** Context window management. LLMs have finite context. The memory system must decide what to include, what to summarize, and what to leave in external storage.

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
- Apply reasoning strategies as needed:
  - **Chain of Thought (CoT)** — think step-by-step before answering
  - **ReAct** — interleave reasoning and action
  - **Tree of Thought** — explore multiple reasoning paths
  - **Reflection** — critique own reasoning before committing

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
- Connect through protocols — MCP (Model Context Protocol), function calling, plugin systems
- Handle errors with a strategy:
  - **Retry** with backoff for transient failures
  - **Fallback** to alternative tools or approaches
  - **Degrade gracefully** — return partial results rather than nothing
  - **Escalate** — ask the user when stuck
- Record action results and feed them back into memory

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
Coordinator → Research Agent (gather data)
            → Analysis Agent (process data)
            → Writing Agent (generate report)
            → Review Agent (check quality)
```

### Human-in-the-Loop

For high-stakes actions, the agent pauses and asks for approval:

```
Agent: I'm about to delete 1,500 records from the production database.
       Here's the query I'll run: [shows query]
       Approve? [Yes / No / Modify]
```

---

## Anti-Patterns

| Anti-Pattern | Problem | Fix |
|---|---|---|
| Infinite loops | Agent retries the same failing action forever | Set max iterations, detect repeated failures, change strategy after 2 attempts |
| Over-planning | Agent spends more time planning than executing | Use lightweight plans, re-plan adaptively |
| Blind tool calling | Agent calls tools without checking if the result makes sense | Always evaluate results in the Observe step |
| Memory bloat | Stuffing everything into context | Summarize old context, use retrieval over stuffing |
| Safety as afterthought | Only checking safety at input | Apply guardrails at every stage |
| Single point of failure | No fallback when a tool or API is unavailable | Build retry, fallback, and graceful degradation into the Act step |
