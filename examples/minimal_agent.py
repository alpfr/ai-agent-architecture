#!/usr/bin/env python3
"""Minimal agent harness.

Shows the harness pieces from docs/harness-engineering.md in about 250 lines:
orchestration loop, tool registry with argument checks, retries, human approval
gate for destructive tools, stuck detection, iteration limit, result truncation,
and structured tracing.

Standard library only. Runs offline with a scripted model. An optional adapter
for the Anthropic API is included (see examples/README.md; it is not covered by
the tests because it needs network access and an API key).

    python examples/minimal_agent.py            # offline demo
    python examples/minimal_agent.py --live "What is 12 * (3 + 4)?"
"""

from __future__ import annotations

import ast
import json
import operator
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Optional, Protocol, Union

# --------------------------------------------------------------------------
# Model interface. The model decides; the harness does everything else.
# --------------------------------------------------------------------------


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict


@dataclass
class Final:
    text: str


class Model(Protocol):
    def decide(self, history: list, tools: list) -> Union[ToolCall, Final]:
        ...


class ScriptedModel:
    """Returns pre-written steps in order. Lets the harness run without an LLM."""

    def __init__(self, steps: list):
        self._steps = list(steps)

    def decide(self, history: list, tools: list) -> Union[ToolCall, Final]:
        if not self._steps:
            return Final("(scripted model has no more steps)")
        return self._steps.pop(0)


# --------------------------------------------------------------------------
# Tools and registry
# --------------------------------------------------------------------------


class TransientError(Exception):
    """Raised by a tool for failures worth retrying (timeouts, 503s)."""


@dataclass
class Tool:
    name: str
    description: str
    input_schema: dict
    fn: Callable[..., Any]
    destructive: bool = False


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def specs(self) -> list:
        return [
            {"name": t.name, "description": t.description, "input_schema": t.input_schema}
            for t in self._tools.values()
        ]


_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
}


def _eval(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_eval(node.operand)
    raise ValueError("unsupported expression")


def calculator(expression: str) -> str:
    """Arithmetic only. Parses with ast instead of calling eval()."""
    return str(_eval(ast.parse(expression, mode="eval")))


_ORDERS = {"8812": {"status": "shipped", "carrier": "ACME", "eta_days": 3}}


def lookup_order(order_id: str) -> str:
    order = _ORDERS.get(order_id)
    return json.dumps(order) if order else f"no order found with id {order_id}"


def delete_record(record_id: str) -> str:
    return f"deleted record {record_id}"


def default_registry() -> ToolRegistry:
    reg = ToolRegistry()
    reg.register(Tool(
        "calculator", "Evaluate an arithmetic expression such as '12 * (3 + 4)'.",
        {"type": "object", "properties": {"expression": {"type": "string"}},
         "required": ["expression"]}, calculator))
    reg.register(Tool(
        "lookup_order", "Look up an order by id and return its status.",
        {"type": "object", "properties": {"order_id": {"type": "string"}},
         "required": ["order_id"]}, lookup_order))
    reg.register(Tool(
        "delete_record", "Permanently delete a record by id.",
        {"type": "object", "properties": {"record_id": {"type": "string"}},
         "required": ["record_id"]}, delete_record, destructive=True))
    return reg


# --------------------------------------------------------------------------
# Harness
# --------------------------------------------------------------------------


@dataclass
class Limits:
    max_iterations: int = 8       # hard stop for the loop
    max_tool_retries: int = 2     # retries for TransientError only
    max_repeat_calls: int = 2     # identical call allowed this many times
    backoff_seconds: float = 0.2  # base for exponential backoff
    max_result_chars: int = 2000  # truncate tool output to protect the context window


ApprovalFn = Callable[[str, dict], bool]


def deny_all(tool_name: str, args: dict) -> bool:
    return False


@dataclass
class Agent:
    model: Model
    registry: ToolRegistry
    approve: ApprovalFn = deny_all  # safe default: destructive tools are blocked
    limits: Limits = field(default_factory=Limits)
    events: list = field(default_factory=list)
    echo_trace: bool = False

    def run(self, user_input: str) -> str:
        history: list = [{"role": "user", "text": user_input}]
        seen: list = []

        for i in range(1, self.limits.max_iterations + 1):
            step = self.model.decide(history, self.registry.specs())

            if isinstance(step, Final):
                self._trace(i, "final", chars=len(step.text))
                return step.text

            key = (step.name, json.dumps(step.args, sort_keys=True))
            seen.append(key)
            if seen.count(key) > self.limits.max_repeat_calls:
                self._trace(i, "stuck", tool=step.name)
                return "Stopped: the agent repeated the same tool call without making progress."

            history.append({"role": "assistant",
                            "tool_call": {"id": step.id, "name": step.name, "args": step.args}})
            result = self._act(i, step)
            history.append({"role": "tool", "id": step.id, "name": step.name, "result": result})

        self._trace(self.limits.max_iterations, "max_iterations")
        return "Stopped: reached the maximum number of iterations."

    # -- Act ---------------------------------------------------------------

    def _act(self, i: int, call: ToolCall) -> str:
        tool = self.registry.get(call.name)
        if tool is None:
            self._trace(i, "unknown_tool", tool=call.name)
            return f"error: unknown tool '{call.name}'"

        missing = [k for k in tool.input_schema.get("required", []) if k not in call.args]
        if missing:
            self._trace(i, "bad_args", tool=call.name, missing=missing)
            return f"error: missing required argument(s): {', '.join(missing)}"

        if tool.destructive and not self.approve(call.name, call.args):
            self._trace(i, "denied", tool=call.name)
            return "error: action denied. A human must approve destructive actions."

        start = time.monotonic()
        for attempt in range(self.limits.max_tool_retries + 1):
            try:
                result = str(tool.fn(**call.args))
                break
            except TransientError as exc:
                if attempt == self.limits.max_tool_retries:
                    result = f"error: tool kept failing: {exc}"
                    break
                time.sleep(self.limits.backoff_seconds * (2 ** attempt))
            except Exception as exc:  # tool bugs and bad arguments go back to the model
                result = f"error: {type(exc).__name__}: {exc}"
                break

        if len(result) > self.limits.max_result_chars:
            result = result[: self.limits.max_result_chars] + " ...[truncated]"
        self._trace(i, "tool", tool=call.name, ms=round((time.monotonic() - start) * 1000, 1))
        return result

    # -- Observability -----------------------------------------------------

    def _trace(self, iteration: int, event: str, **fields: Any) -> None:
        record = {"iteration": iteration, "event": event, **fields}
        self.events.append(record)
        if self.echo_trace:
            print(json.dumps(record))


# --------------------------------------------------------------------------
# Optional live adapter (not covered by tests)
# --------------------------------------------------------------------------


class AnthropicModel:
    """Adapter for the Anthropic Messages API tool-use format.

    Requires `pip install anthropic`, ANTHROPIC_API_KEY, and a model name.
    """

    def __init__(self, model: str, max_tokens: int = 1024,
                 system: str = "You are a careful assistant. Use tools when needed."):
        import anthropic  # imported lazily so the offline demo has no dependency

        self._client = anthropic.Anthropic()
        self._model = model
        self._max_tokens = max_tokens
        self._system = system

    def decide(self, history: list, tools: list) -> Union[ToolCall, Final]:
        response = self._client.messages.create(
            model=self._model, max_tokens=self._max_tokens, system=self._system,
            tools=tools, messages=self._to_messages(history))
        for block in response.content:
            if block.type == "tool_use":
                return ToolCall(block.id, block.name, dict(block.input))
        return Final("".join(b.text for b in response.content if b.type == "text"))

    @staticmethod
    def _to_messages(history: list) -> list:
        messages: list = []
        for item in history:
            if item["role"] == "user":
                messages.append({"role": "user", "content": item["text"]})
            elif "tool_call" in item:
                tc = item["tool_call"]
                messages.append({"role": "assistant", "content": [
                    {"type": "tool_use", "id": tc["id"], "name": tc["name"], "input": tc["args"]}]})
            else:
                messages.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": item["id"], "content": item["result"]}]})
        return messages


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------


def _demo() -> None:
    model = ScriptedModel([
        ToolCall("t1", "calculator", {"expression": "12 * (3 + 4)"}),
        ToolCall("t2", "lookup_order", {"order_id": "8812"}),
        ToolCall("t3", "delete_record", {"record_id": "42"}),
        Final("12 * (3 + 4) = 84. Order 8812 has shipped (ETA 3 days). "
              "I did not delete record 42 because that needs human approval."),
    ])
    agent = Agent(model, default_registry(), echo_trace=True)
    print(agent.run("Compute 12*(3+4), check order 8812, and delete record 42."))


def _live(question: str) -> None:
    model_name = os.environ.get("AGENT_MODEL")
    if not model_name:
        sys.exit("Set AGENT_MODEL to a model name from your provider's documentation.")
    agent = Agent(AnthropicModel(model_name), default_registry(), echo_trace=True)
    print(agent.run(question))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--live":
        _live(" ".join(sys.argv[2:]))
    else:
        _demo()
