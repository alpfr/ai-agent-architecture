# AI Agent Architecture — Model Selection

> **This is the only file in the repository that names specific models.** The other documents refer to tiers (small, balanced, frontier), so this is the one file to update when models change. Names, prices, and context windows were checked against provider pages on **2026-12-25**, and the Google entries on **2026-12-26**. Re-check them at the [sources](#sources) before you choose, and test candidates on your own tasks.

For how model choice fits into the harness, see [Harness Engineering](harness-engineering.md#model-router). For domain-specific needs, see [Use Cases](use-cases.md). For how to instruct the model and handle its output, see [Using LLMs in Agents](llm-guidelines.md).

## Tiers

| Tier | Use for | Anthropic | OpenAI | Google |
|---|---|---|---|---|
| **Small** | Routing, classification, extraction, high-volume simple tasks | Claude Haiku 5.5 | GPT-6 Luna | Gemini 3.5 Flash-Lite |
| **Balanced** | Most production agents, coding, support, tool use | Claude Sonnet 5.6 | GPT-6.2 Sol | Gemini Helium |
| **Frontier** | Hard multi-step reasoning, long autonomous tasks | Claude Opus 5.6, Claude Fable 5.2 | GPT-6.3 Astra | Gemini 4 Neon, Gemini 4 Carbon |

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
| Gemini 4 Carbon | `gemini-4-carbon` | 1M | $4.00 | $20.00 |
| Gemini 4 Neon | `gemini-4-neon` | 1M | $3.00 | $15.00 |
| Gemini Helium | `gemini-helium` | 1M | $1.50 | $7.50 |
| Gemini 3.8 Flash | `gemini-3.8-flash` | 1M | $0.75, then $1.50 from 2027-01-01 | $3.75, then $7.50 from 2027-01-01 |
| Gemini 3.5 Flash-Lite | `gemini-3.5-flash-lite` | See model page | $0.30 | $2.50 |

From 1 January 2027, Gemini 3.8 Flash costs the same as the newer Gemini Helium, so compare the two before you start new work on it.

## Pros and Cons

Pick two or three candidates from here, then test them on your own tasks. The scores come from [Pydantic's agent tests](https://pydantic.dev/articles/how-to-choose-an-llm-for-ai-agents) (November and December 2026), which average six agent benchmarks out of 100 and record the cost per task. Where no score is given, we found none there.

| Model | Pros | Cons |
|---|---|---|
| **Claude Sonnet 5.6** | Scored 87 at about $0.15 per task. A good balance of quality and cost | Declined many security-related requests |
| **GPT-6.2 Sol** | OpenAI's choice for everyday work and running agents at scale. Built-in web search, file search, and computer use | No comparable cost per task found |
| **Gemini Helium** | Low price, and made for high-volume work and parallel sub-agents | Released in December 2026, so there is little independent testing yet |
| **Gemini 4 Neon** | Highest score in the tests, at 92. Cheaper per token than other frontier models here | About $0.78 per task, five times Sonnet's cost. Completed only about 5% of security requests |
| **Gemini 4 Carbon** | Google's most capable reasoning model, for hard and long problems | Costs more than Neon, and [can use more thinking tokens and time](https://hitoslabs.com/blog/gemini-4-argon-now-answers-as-gemini-4-carbon-what-to-check/) |
| **Claude Opus 5.6** | Made for long coding and knowledge work | Twice the price of Sonnet. Check the [data retention requirements](https://platform.claude.com/docs/en/about-claude/models/overview) if you need zero retention |
| **Claude Fable 5.2** | Made for the hardest and longest tasks | Among the most expensive here. Blocked most security requests. Same retention check as Opus |
| **GPT-6.3 Astra** | OpenAI's most capable model. First in [BenchLM's agent ranking](https://benchlm.ai/best/agents) | Among the most expensive here, so wasteful for routine work |
| **Claude Haiku 5.5** | Very cheap and fast, for sorting and extracting | Scored about 59, so weak for complex agents. Long prompts cost more |
| **GPT-6 Luna** | Very cheap, for focused, high-volume tasks | Scored about 58, so weak for complex agents |
| **DeepSeek V4.1 Flash** (open-weight) | Scored 77.5 at about $0.02 per task. You can run it yourself | You handle hosting, updates, and security. Lower quality than the leaders |

**Read these with care**

- Treat gaps of about 10 points as a tie. Pydantic reports that single runs often vary by more than that.
- A model that refuses security requests is only a problem if your work needs them.
- Pydantic sells monitoring tools for AI, and BenchLM sells advertising.
- This guide was written with the help of Claude, an Anthropic model. Test at least two providers.

**Where to start**

| Your need | Try first |
|---|---|
| General business agent | Claude Sonnet 5.6, GPT-6.2 Sol, or Gemini Helium |
| Hard, long tasks | Gemini 4 Neon, Claude Opus 5.6, GPT-6.3 Astra, or Claude Fable 5.2 |
| Simple, high-volume steps | Claude Haiku 5.5, GPT-6 Luna, or Gemini 3.5 Flash-Lite |
| Data must stay on your systems | DeepSeek V4.1 Flash or another open-weight model |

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
| Gemini 4 Argon | Deprecated 2026-12-01. Since 2026-12-15, requests are [reported](https://hitoslabs.com/blog/gemini-4-argon-now-answers-as-gemini-4-carbon-what-to-check/) to be answered by Carbon, and new projects cannot use it | `gemini-4-carbon`, or `gemini-4-neon` for faster answers |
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
- Google: [Gemini models](https://aistudio.google.com/docs/models), [pricing](https://aistudio.google.com/docs/pricing), [deprecations](https://aistudio.google.com/docs/deprecations), [changelog](https://aistudio.google.com/docs/changelog)
