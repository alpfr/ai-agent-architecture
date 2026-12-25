# AI Agent Architecture

A practical reference for understanding how AI agents work — structured around how they're actually built, not as a simplified linear pipeline.

## Architecture Diagram

![AI Agent Architecture](diagrams/ai-agent-architecture.png)

## Core Mental Model

An AI agent is **a loop, not a pipeline**. The agent cycles through **Perceive → Reason → Plan → Act → Observe** until the goal is met. Three cross-cutting layers — Safety, Memory, and Observability — stay active throughout every cycle.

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
| [Architecture Guide](docs/architecture.md) | Full breakdown of every layer and step |
| [Harness Engineering](docs/harness-engineering.md) | Building the 80% that wraps the model — patterns, components, checklist |
| [Use Cases & Model Selection](docs/use-cases.md) | Real-world applications by domain with suggested models |
| [Detailed Flow Diagram](docs/flow-diagram.md) | Expanded Mermaid diagrams with substeps |
| [Quick Reference Card](docs/quick-reference.md) | One-page cheat sheet |

## Suggested Reading Order

1. **This README**: the mental model and diagram.
2. [Quick Reference](docs/quick-reference.md): one-page summary of the loop, layers, harness, and model tiers.
3. [Architecture Guide](docs/architecture.md): each layer and step in detail.
4. [Harness Engineering](docs/harness-engineering.md): the code and infrastructure around the model.
5. [Use Cases & Model Selection](docs/use-cases.md): where agents are applied and which models fit.
6. [Flow Diagrams](docs/flow-diagram.md): detailed Mermaid diagrams for reference.

## Model vs Harness

The model reasons and generates text. The **harness** is everything else: the orchestration loop, tool integration, memory management, safety filters, retries, routing, and observability. As a rule of thumb, most of the engineering effort in a production agent goes into the harness, not the model. See [Harness Engineering](docs/harness-engineering.md) for how each part maps to the loop.

## Repository Layout

```
ai-agent-architecture/
├── README.md
├── LICENSE
├── diagrams/
│   ├── ai-agent-architecture.png         # Full-size diagram (2400x1400)
│   └── ai-agent-architecture-small.png   # Compact version (1200x700)
├── docs/
│   ├── architecture.md
│   ├── harness-engineering.md
│   ├── use-cases.md
│   ├── flow-diagram.md
│   └── quick-reference.md
└── scripts/
    └── generate_diagram.py               # Regenerates the PNG (requires Pillow)
```

To regenerate the diagram:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install Pillow
python scripts/generate_diagram.py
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
