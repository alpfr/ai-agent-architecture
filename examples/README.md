# Example: Minimal Agent Harness

`minimal_agent.py` is a small, runnable version of the harness described in [Harness Engineering](../docs/harness-engineering.md). It uses only the Python standard library.

## What it demonstrates

| Harness piece | Where in the code |
|---|---|
| Orchestration loop with iteration and time limits | `Agent.run`, `Limits` |
| Parallel tool calls in one model turn | `ToolCalls`, `Agent.run` |
| Cut-off or refused turns are never treated as answers | `Incomplete` |
| Tool registry and tool specs for the model | `ToolRegistry`, `Tool` |
| Argument check (required, unknown, type) before approval and execution | `check_args` |
| Retry with exponential backoff, for transient failures on tools that are safe to repeat | `Agent._act`, `Tool.idempotent` |
| Human approval gate for destructive tools (denied by default) | `Tool.destructive`, `deny_all` |
| Stuck detection (same call repeated) | `Agent.run`, `Limits.max_repeat_calls` |
| Tool output truncation to protect the context window | `Limits.max_result_chars` |
| Structured trace events | `Agent._trace` |
| Safe arithmetic without `eval()` | `calculator` |

## Run it

```bash
# Offline demo. A scripted model stands in for an LLM, so you can see the harness behavior.
python3 examples/minimal_agent.py

# Tests
python3 -m unittest discover -s examples -v
```

The demo includes a destructive `delete_record` call. The harness blocks it because no approval function was provided.

## Run it against a real model

The `AnthropicModel` adapter maps the harness history to the Anthropic Messages API tool-use format. The tests check the message mapping with a fake client. They do **not** make live calls, because that needs network access and an API key. Treat it as a starting point.

```bash
pip install anthropic
export ANTHROPIC_API_KEY=...        # your key
export AGENT_MODEL=...              # a model name from the provider's documentation
python3 examples/minimal_agent.py --live "What is 12 * (3 + 4)?"
```

To use another provider, implement the `Model` protocol: one method, `decide(history, tools)`, that returns a `ToolCall`, a `ToolCalls` (several calls in one turn), a `Final`, or an `Incomplete`.

## What this example leaves out

This is a teaching example, not a production harness. It has no memory or retrieval, no input or output content filtering, no cost tracking, no token budget, no per-tool timeouts or circuit breakers, no saved state to resume from, and no concurrency (parallel calls run one after another). The [Harness Engineering](../docs/harness-engineering.md) checklist lists what to add next.
