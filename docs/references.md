# References

Sources behind the techniques and standards named in this repository. Last reviewed 2026-12-25.

## Reasoning and Agent Techniques

| Topic | Source |
|---|---|
| **ReAct** (reasoning and acting, interleaved) | Yao et al., [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) |
| **Chain of Thought** | Wei et al., [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903) |
| **Tree of Thoughts** | Yao et al., [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](https://arxiv.org/abs/2305.10601) |
| **Reflection** | Shinn et al., [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) |

## Building Agents

| Topic | Source |
|---|---|
| Prompting reasoning models | OpenAI, [Reasoning best practices](https://developers.openai.com/api/docs/guides/reasoning-best-practices) |
| Prompt structure and examples | Google, [Prompt design strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies) |
| Grounding answers in sources | Anthropic, [Reduce hallucinations](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations) |
| Practical guidance on agent design patterns | Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) |
| Managing context: just-in-time loading, compaction, notes, sub-agents | Anthropic, [Effective context engineering for AI agents](https://anthropic.com/engineering/effective-context-engineering-for-ai-agents) |
| Tool design | Anthropic, [Writing tools for agents](https://anthropic.com/engineering/writing-tools-for-agents) |
| Work that spans many sessions | Anthropic, [Effective harnesses for long-running agents](https://anthropic.com/engineering/effective-harnesses-for-long-running-agents) |
| Removing scaffolding that newer models do not need | Anthropic, [Harnessing Claude's intelligence](https://claude.com/resources/articles/harnessing-claudes-intelligence) |
| When multi-agent systems pay off, and what they cost | Anthropic, [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) |
| Evaluation, pass@k and pass^k | Anthropic, [Demystifying evals for AI agents](https://anthropic.com/engineering/demystifying-evals-for-ai-agents) |

Much of this section comes from model providers, mostly one. The patterns are general, but test them on the models you use.

## Tool Integration

| Topic | Source |
|---|---|
| **Model Context Protocol (MCP)** | [modelcontextprotocol.io](https://modelcontextprotocol.io), [2026-07-28 release](https://blog.modelcontextprotocol.io/posts/2026-07-28/) |

## Security

| Topic | Source |
|---|---|
| Common risks for LLM applications | [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) |
| Limits of filter-based defenses | Nasr et al., [The Attacker Moves Second](https://arxiv.org/abs/2510.09023v1) |
| Prompt injection may never be fully fixed | UK NCSC, [Prompt injection is not SQL injection](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection) |
| Tampered models and data | OWASP, [Supply Chain](https://genai.owasp.org/llm2026/llm042026-supply-chain/) and [Data and Model Poisoning](https://genai.owasp.org/llm2026/llm052026-data-and-model-poisoning/) |
| Responding to attacks | Sources listed in [Responding to Attacks on Agents](incident-response.md#sources) |
| Risks specific to agents | [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/2025-12-09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/) |

## Operations and Governance

| Topic | Source |
|---|---|
| Governing agents: approvals, monitoring, ability to interrupt | OpenAI, [Practices for Governing Agentic AI Systems](https://cdn.openai.com/papers/practices-for-governing-agentic-ai-systems.pdf) |
| Roles, shutdown, incident response, decommissioning | UC Berkeley CLTC, [Agentic AI Risk-Management Standards Profile](https://cltc.berkeley.edu/agentic-ai-risk-management-standards-profile) |
| How people oversee agents in practice | Anthropic, [Measuring agent autonomy](https://www.anthropic.com/research/measuring-agent-autonomy) |

Laws and official guidance are listed in [Compliance](compliance.md).

## Observability

| Topic | Source |
|---|---|
| Tracing and metrics standards | [OpenTelemetry documentation](https://opentelemetry.io/docs/) |
| Standard span and attribute names for model and agent calls | [OpenTelemetry GenAI semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai) |

## Notes

- The harness maturity levels (L0 to L5), the reference architectures, and the effort-distribution figures in this repository are the author's own framing, not taken from these sources.
- Model names, prices, and context windows change often. Use each provider's official documentation as the source of truth. See [Model Selection](models.md).
