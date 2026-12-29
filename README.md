# AI Agent Architecture

A practical guideline for using large language models (LLMs) with AI agents: how agents work, and how to design, build, secure, test, and run them. It is structured around how agents are actually built, not as a simplified linear pipeline.

**New here?** Start with [Using LLMs in Agents](docs/llm-guidelines.md) for the core guidelines, or the [Quick Reference](docs/quick-reference.md) for the architecture.

**Learning or teaching?** The [student course](training/README.md) has eight lessons, self-checking exercises, free tutorials, and a career guide. In [Build Your Own App](training/build-an-app/README.md), beginners and small businesses make a working app with a free AI model.

## Architecture Diagram

![Diagram of the AI agent loop: Perceive, Reason, Plan, Act, Observe, Respond. A shortcut leads from Reason straight to Respond for simple tasks, and a path leads from Observe back to Reason when the goal is not met. Safety, Memory, and Observability layers span every step.](diagrams/ai-agent-architecture.png)

## Core Mental Model

An AI agent is **a loop, not a pipeline**. The agent cycles through **Perceive → Reason → Plan → Act → Observe** until the goal is met. Three cross-cutting layers — Safety, Memory, and Observability — stay active throughout every cycle.

The steps are responsibilities, not separate model calls. And not every problem needs a loop: if you can write the steps down in advance, a single call or a fixed workflow is cheaper and more reliable. See [Do You Need an Agent?](docs/architecture.md#do-you-need-an-agent)

<details>
<summary>Interactive Mermaid diagram (click to expand)</summary>

```mermaid
graph TD
    subgraph layers ["Cross-Cutting Layers (always active)"]
        direction LR
        S["🛡️ Safety & Guardrails"]
        M["🧠 Memory"]
        O["📊 Observability & Control"]
    end

    I["📥 1. Perceive"] --> R["⚙️ 2. Reason"]
    R -->|Simple task| RS["📤 6. Respond"]
    R -->|Complex task| P["📋 3. Plan"]
    P --> A["🔧 4. Act"]
    A --> OB["🔍 5. Observe"]
    OB -->|Goal not met| R
    OB -->|Goal met| RS
    RS -->|Update memory| M

    layers -.->|wraps entire loop| I
    layers -.->|wraps entire loop| RS

    style layers fill:#1a1a2e,stroke:#e94560,color:#fff
    style S fill:#e94560,stroke:#e94560,color:#fff
    style M fill:#0f3460,stroke:#0f3460,color:#fff
    style O fill:#533483,stroke:#533483,color:#fff
    style I fill:#16213e,stroke:#0f3460,color:#fff
    style R fill:#16213e,stroke:#0f3460,color:#fff
    style P fill:#16213e,stroke:#0f3460,color:#fff
    style A fill:#16213e,stroke:#0f3460,color:#fff
    style OB fill:#16213e,stroke:#0f3460,color:#fff
    style RS fill:#1a5276,stroke:#2e86c1,color:#fff
```
</details>

## Quick Navigation

| Document | Description |
|---|---|
| [Using LLMs in Agents](docs/llm-guidelines.md) | Twelve core guidelines, what to leave to code, writing instructions, reliable output, and handling failures |
| [Architecture Guide](docs/architecture.md) | When to use an agent, and a full breakdown of every layer and step |
| [Harness Engineering](docs/harness-engineering.md) | The code and infrastructure around the model: tool design, context, caching, recovery, checklist |
| [Example agent](examples/README.md) | Runnable minimal harness with tests (standard library only) |
| [Student Course](training/README.md) | Guidelines, lessons, exercises, free tutorials, and career guide |
| [Prompt and Context Engineering](training/prompt-and-context/README.md) | A lesson and lab on asking well and giving the model the right facts |
| [Build Your Own App](training/build-an-app/README.md) | Six-session class with a starter app that runs on a free local model |
| [Evaluation and Testing](docs/evaluation.md) | How to measure whether an agent works |
| [Security Threat Model](docs/security.md) | Prompt injection, excessive agency, exfiltration, tampered models, MCP and multi-agent risks, OWASP mapping, and controls |
| [Guardrails](docs/guardrails.md) | Which checks and limits to use, where they go, and how to test them |
| [Responding to Attacks](docs/incident-response.md) | Signs of an attack, the first hour, response by attack type, and drills |
| [Compliance](docs/compliance.md) | EU and US rules to know, shared controls, and an agent inventory. Not legal advice |
| [Operations and Usage](docs/operations.md) | Staged autonomy, releases, incidents, data retention, and how to work with agents |
| [2027 Outlook](docs/outlook-2027.md) | Scheduled rules, labeled predictions, and a checklist by quarter |
| [Use Cases](docs/use-cases.md) | Applications by domain, reference architectures, and a worked example (attendance dashboard assistant) |
| [Model Selection](docs/models.md) | Current models by tier, pros and cons, how to choose, and reducing cost. The only file that names models |
| [Flow Diagrams](docs/flow-diagram.md) | Detailed Mermaid diagrams |
| [Quick Reference](docs/quick-reference.md) | One-page cheat sheet |
| [References](docs/references.md) | Papers and standards behind the techniques |

## Suggested Reading Order

1. **This README**: the mental model and diagram.
2. [Quick Reference](docs/quick-reference.md): a one-page summary.
3. [Using LLMs in Agents](docs/llm-guidelines.md): the core guidelines, with links to the detail.
4. [Architecture Guide](docs/architecture.md): each layer and step in detail.
5. [Harness Engineering](docs/harness-engineering.md) and the [example agent](examples/README.md): the code around the model.
6. [Evaluation](docs/evaluation.md), [Security](docs/security.md), [Guardrails](docs/guardrails.md), and [Responding to Attacks](docs/incident-response.md): how to test and protect an agent.
7. [Operations and Usage](docs/operations.md) and [Compliance](docs/compliance.md): how to release, run, and use an agent, and the rules to check. The [2027 Outlook](docs/outlook-2027.md) lists what is coming.
8. [Use Cases](docs/use-cases.md) and [Model Selection](docs/models.md): where agents apply and how to choose models.
9. [Flow Diagrams](docs/flow-diagram.md) and [References](docs/references.md): for reference.

## Model vs Harness

The model reasons and generates text. The **harness** is everything else: the orchestration loop, tool integration, memory management, safety filters, retries, routing, and observability. As a rule of thumb, most of the engineering effort in a production agent goes into the harness, not the model. See [Harness Engineering](docs/harness-engineering.md) for how each part maps to the loop.

## Repository Layout

```
ai-agent-architecture/
├── README.md
├── LICENSE
├── .github/workflows/ci.yml          # Example tests, Mermaid validation, link check
├── .kiro/specs/
│   └── attendance-data-assistant/    # Worked example spec: requirements, design, tasks
├── diagrams/
│   └── ai-agent-architecture.png     # Full-size diagram (2400x1400)
├── docs/
│   ├── llm-guidelines.md
│   ├── architecture.md
│   ├── harness-engineering.md
│   ├── evaluation.md
│   ├── security.md
│   ├── guardrails.md
│   ├── operations.md
│   ├── incident-response.md
│   ├── compliance.md
│   ├── outlook-2027.md
│   ├── use-cases.md
│   ├── models.md
│   ├── flow-diagram.md
│   ├── quick-reference.md
│   └── references.md
├── examples/
│   ├── minimal_agent.py              # Runnable harness (standard library only)
│   ├── test_minimal_agent.py
│   └── README.md
├── training/                         # Student course: lessons, exercises, tutorials, careers
│   ├── README.md
│   ├── student-guidelines.md
│   ├── lessons.md
│   ├── free-tutorials.md
│   ├── careers.md
│   ├── prompt-and-context/           # Lesson and prompt_lab.py
│   ├── build-an-app/                 # Class workbook, guides, and starter app
│   └── exercises/                    # starter.py, check.py
└── scripts/
    └── generate_diagram.py           # Regenerates the PNG (requires Pillow)
```

To regenerate the diagram:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install Pillow
python scripts/generate_diagram.py
```

To run the example and its tests:

```bash
python3 examples/minimal_agent.py
python3 -m unittest discover -s examples -v
```

## Why This Structure?

Most beginner explanations present agent architecture as a linear sequence of 10–15 steps. That's misleading. In practice:

- **Safety** isn't a gate at the front door — it runs at input, during tool calls, and before output
- **Memory** isn't a single lookup — it's read and written at every stage
- **Monitoring** at the end catches problems too late — it must be continuous
- **The agent loops** — it reasons, acts, checks the result, and loops back until done

This repo restructures the architecture around those realities.

## Contributing

Feel free to open issues or PRs to improve the diagrams or documentation.

## License

[MIT](LICENSE)
