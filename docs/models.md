# AI Agent Architecture — Model Selection

> **Read this first.** Model names, versions, prices, context windows, and availability change often. The specific names and figures below reflect the author's knowledge when this file was written (2026-12-25) and were **not** verified against provider documentation. Some of these models may already be retired or superseded. The tiering approach (small and fast, balanced, frontier) lasts longer than any model name. Confirm current details with each provider and test candidates on your own tasks before choosing.

For how model choice fits into the harness, see [Harness Engineering](harness-engineering.md#model-router). For domain-specific suggestions, see [Use Cases](use-cases.md).

## Model Comparison Matrix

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

## Choosing by Task Type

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

## Multi-Model Architectures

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

## Cost vs Performance Tradeoffs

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
