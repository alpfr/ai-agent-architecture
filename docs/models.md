# AI Agent Architecture — Model Selection

> **This is the only file in the repository that names specific models.** The other documents refer to tiers (small, balanced, frontier), so this is the one file to update when models change. Names, prices, and context windows were checked against provider pages on **2026-12-25**. Re-check them at the [sources](#sources) before you choose, and test candidates on your own tasks.

For how model choice fits into the harness, see [Harness Engineering](harness-engineering.md#model-router). For domain-specific needs, see [Use Cases](use-cases.md). For how to instruct the model and handle its output, see [Using LLMs in Agents](llm-guidelines.md).

## Tiers

| Tier | Use for | Anthropic | OpenAI | Google |
|---|---|---|---|---|
| **Small** | Routing, classification, extraction, high-volume simple tasks | Claude Haiku 5.5 | GPT-6 Luna | Gemini 3.5 Flash-Lite |
| **Balanced** | Most production agents, coding, support, tool use | Claude Sonnet 5.6 | GPT-6.2 Sol | Gemini 3.8 Flash |
| **Frontier** | Hard multi-step reasoning, long autonomous tasks | Claude Opus 5.6, Claude Fable 5.2 | GPT-6.3 Astra | Gemini 4 Argon |

Placing a model in a tier is this guide's judgment, based on how each provider describes it. It is not a benchmark result.

## Hosted Models

Prices are standard US dollar rates per million tokens. Caching, batch, long-context, and cloud-platform rates differ.

| Model | API ID | Context window | Input | Output |
|---|---|---|---|---|
| Claude Fable 5.2 | `claude-fable-5-2` | 1M | $8.00 | $40.00 |
| Claude Opus 5.6 | `claude-opus-5-6` | 1M | $4.00 | $20.00 |
| Claude Sonnet 5.6 | `claude-sonnet-5-6` | 1M | $2.00 | $10.00 |
| Claude Haiku 5.5 | `claude-haiku-5-5` | 1M | $0.10 (prompts up to 100K tokens) | $0.50 |
| GPT-6.3 Astra | `gpt-6.3-astra` | 1.05M | $8.00 | $40.00 |
| GPT-6.2 Sol | `gpt-6.2-sol` | 1.05M | $2.00 | $10.00 |
| GPT-6 Luna | `gpt-6-luna` | 1.05M | $0.10 | $0.50 |
| Gemini 4 Argon | `gemini-4-argon` | 1M | See pricing page | See pricing page |
| Gemini 3.8 Flash | `gemini-3.8-flash` | 1M | $0.75, then $1.50 from 2027-01-01 | $3.75, then $7.50 from 2027-01-01 |
| Gemini 3.5 Flash-Lite | `gemini-3.5-flash-lite` | See model page | $0.30 | $2.50 |

## Open-Weight Models

Use these when data cannot leave your infrastructure, when you need to fine-tune, or when volume makes self-hosting cheaper. Read the license: "open-weight" does not always mean unrestricted commercial use. Check the files before you load them. See [Tampered Models and Training Data](security.md#tampered-models-and-training-data).

| Model | License | Context window | Notes |
|---|---|---|---|
| [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B) | Apache 2.0 | 1M | The smaller of these to host |
| [DeepSeek-V4.1-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | MIT | 1M | Supports parallel tool calls |
| [Mistral Large 4](https://docs.mistral.ai/models/mistral-large-4-0.md) | Mistral's own open-weight license | 1M | Also available as a hosted API from an EU company |

## Retired or Retiring

Earlier versions of this guide recommended these models. Do not start new work on them.

| Model | Status on 2026-12-25 | Replacement (from the provider where named) |
|---|---|---|
| OpenAI o3 | Shut down 2026-12-11 | `gpt-6.2-sol` |
| GPT-4o, GPT-4o mini | Deprecated, shutting down 2027-01-14 | `gpt-6-luna` |
| Gemini 2.0 Flash | Shut down 2026-06-01 | A current model from the tables above |
| Gemini 2.5 Pro, 2.5 Flash | Limited to existing users, per Google's changelog | `gemini-3.5-flash-lite` or `gemini-3.8-flash` for new projects |

## How to Choose

```mermaid
graph TD
    START["Build a small evaluation set<br/>from real tasks"] --> CONSTRAINT{"Must data stay on<br/>your infrastructure?"}
    CONSTRAINT -->|"Yes"| OPEN["Test open-weight models"]
    CONSTRAINT -->|"No"| STRONG["Start with a balanced<br/>or frontier model"]
    OPEN --> PASS{"Meets your<br/>quality bar?"}
    STRONG --> PASS
    PASS -->|"No"| FIX["Improve prompt, tools, and context,<br/>then raise effort or tier"]
    FIX --> PASS
    PASS -->|"Yes"| CHEAPER["Try lower effort,<br/>then a smaller model"]
    CHEAPER --> HOLD{"Quality holds?"}
    HOLD -->|"Yes"| CHEAPER
    HOLD -->|"No"| SHIP["Ship the last setting<br/>that passed"]

    style START fill:#2d3436,stroke:#636e72,color:#fff
    style CONSTRAINT fill:#e94560,stroke:#e94560,color:#fff
    style PASS fill:#e94560,stroke:#e94560,color:#fff
    style HOLD fill:#e94560,stroke:#e94560,color:#fff
    style SHIP fill:#27ae60,stroke:#27ae60,color:#fff
```

1. **Prove the task is possible first.** Start with a capable model. If it fails, the problem is usually the prompt, the tools, or the context.
2. **Then make it cheaper.** Lower the effort setting before you change models. A stronger model at low effort can match a weaker one at high effort.
3. **Compare cost per completed task,** not price per token. A cheap model that needs more turns or retries can cost more.
4. **Check the constraints that rule models out:** data residency and retention terms, availability on your cloud, rate limits, and required inputs such as images or audio.

## Using More Than One Model

One model for the whole loop is the right default. It is simpler to test, and it keeps the prompt cache, which does not carry over between models.

| Setup | Use when | Example |
|---|---|---|
| **One model, effort tuned per route** | Default | Low effort for lookups, high for planning |
| **Router in front** | Many requests are simple, and evaluation shows a small model handles them | A small model sorts requests, and each one then stays on its chosen model |
| **Cheaper sub-agents** | Large read-heavy subtasks | A frontier model leads, small models read and summarize |
| **Separate grader** | You need an independent check of the output | A second model scores drafts against a rubric |
| **Fine-tuned small model** | High volume, narrow task, stable format | Classifying support tickets |

Avoid giving each step of the loop its own model by default. Every handoff loses context and adds something else to test.

## Reducing Cost

In the order to try them:

1. **Cache the prompt prefix.** An agent resends its history on every step, so this usually saves the most. See [Prompt Caching](harness-engineering.md#prompt-caching).
2. **Send less.** Trim tool results, drop unused tools, and clear stale history.
3. **Lower the effort setting** on routes where quality holds.
4. **Batch work that can wait.** Providers commonly discount batch requests by about half.
5. **Route or downsize** once the steps above are done.
6. **Set budgets** per task and per user, so that a loop cannot run up a large bill.

## Upgrading Models

- Pin an exact model ID in production, and log it with every trace.
- Follow provider deprecation pages. Models can shut down within months of the notice.
- Run your [evaluation set](evaluation.md) on the new model before you switch, and compare cost and latency as well as quality.
- Re-test your prompts and workarounds. Instructions written for an older model can hold back a newer one.

## Sources

- Anthropic: [models overview](https://platform.claude.com/docs/en/about-claude/models/overview)
- OpenAI: [models](https://developers.openai.com/api/docs/models), [deprecations](https://developers.openai.com/api/docs/deprecations)
- Google: [Gemini models](https://ai.google.dev/gemini-api/docs/models), [pricing](https://ai.google.dev/gemini-api/docs/pricing), [changelog](https://ai.google.dev/gemini-api/docs/changelog)
