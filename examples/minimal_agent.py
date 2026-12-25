#!/usr/bin/env python3
"""Minimal agent harness.

Shows the harness pieces from docs/harness-engineering.md in one short file:
orchestration loop, tool registry with argument checks, safe retries, human
approval gate for destructive tools, parallel tool calls, stuck detection,
iteration and time limits, result truncation, and structured tracing.

Standard library only. Runs offline with a scripted model. An optional adapter
for the Anthropic API is included (see examples/README.md; the tests cover its
message mapping with a fake client, not live calls).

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
class ToolCalls:
    """One model turn that asks for one or more tools.

    `raw` is the provider's own copy of the turn. The harness stores it and hands
    it back untouched, because some providers require reasoning blocks to be
    returned exactly as they were sent.
    """

    calls: list
    raw: Any = None


@dataclass
class Final:
    text: str


@dataclass
class Incomplete:
    """The model stopped before finishing (output limit, refusal). Not an answer."""

    reason: str


Step = Union[ToolCall, ToolCalls, Final, Incomplete]  # a bare ToolCall means one call


class Model(Protocol):
    def decide(self, history: list, tools: list) -> Step:
        ...


class ScriptedModel:
    """Returns pre-written steps in order. Lets the harness run without an LLM."""

    def __init__(self, steps: list):
        self._steps = list(steps)

    def decide(self, history: list, tools: list) -> Step:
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
    destructive: bool = False  # has side effects: needs approval, and is not retried
    idempotent: bool = False   # a destructive tool that is safe to run twice may be retried


_JSON_TYPES = {"string": str, "integer": int, "number": (int, float),
               "boolean": bool, "array": list, "object": dict}


def check_args(schema: dict, args: dict) -> list:
    """Return a list of problems. Covers required, unknown, and top-level types only.

    Use a full JSON Schema validator in production.
    """
    props = schema.get("properties", {})
    problems = [f"missing required argument '{k}'" for k in schema.get("required", []) if k not in args]
    for name, value in args.items():
        if name not in props:
            problems.append(f"unknown argument '{name}'")
            continue
        expected = props[name].get("type")
        python_type = _JSON_TYPES.get(expected)
        if python_type is None:
            continue
        # bool is a subclass of int in Python, so rule it out for numbers explicitly
        wrong_bool = isinstance(value, bool) and expected != "boolean"
        if wrong_bool or not isinstance(value, python_type):
            problems.append(f"argument '{name}' must be of type {expected}")
    return problems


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
    max_seconds: float = 300.0    # checked between steps; does not interrupt a running tool
    max_tool_retries: int = 2     # retries for TransientError, on tools that are safe to repeat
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
        deadline = time.monotonic() + self.limits.max_seconds

        for i in range(1, self.limits.max_iterations + 1):
            if time.monotonic() >= deadline:
                self._trace(i, "timeout")
                return "Stopped: reached the time limit."

            step = self.model.decide(history, self.registry.specs())

            if isinstance(step, Final):
                self._trace(i, "final", chars=len(step.text))
                return step.text
            if isinstance(step, Incomplete):
                self._trace(i, "incomplete", reason=step.reason)
                return f"Stopped: the model did not finish its turn ({step.reason})."

            turn = step if isinstance(step, ToolCalls) else ToolCalls([step])

            for call in turn.calls:
                key = (call.name, json.dumps(call.args, sort_keys=True))
                seen.append(key)
                if seen.count(key) > self.limits.max_repeat_calls:
                    self._trace(i, "stuck", tool=call.name)
                    return "Stopped: the agent repeated the same tool call without making progress."

            history.append({"role": "assistant", "raw": turn.raw, "tool_calls": [
                {"id": c.id, "name": c.name, "args": c.args} for c in turn.calls]})
            # Run in order. Read-only calls could run concurrently; keep writes sequential.
            for call in turn.calls:
                result, is_error = self._act(i, call)
                history.append({"role": "tool", "id": call.id, "name": call.name,
                                "result": result, "is_error": is_error})

        self._trace(self.limits.max_iterations, "max_iterations")
        return "Stopped: reached the maximum number of iterations."

    # -- Act ---------------------------------------------------------------

    def _act(self, i: int, call: ToolCall) -> tuple:
        """Run one tool call. Returns (result text, is_error)."""
        tool = self.registry.get(call.name)
        if tool is None:
            self._trace(i, "unknown_tool", tool=call.name)
            return f"error: unknown tool '{call.name}'", True

        # Validate first, so a human is never asked to approve a malformed call.
        problems = check_args(tool.input_schema, call.args)
        if problems:
            self._trace(i, "bad_args", tool=call.name, problems=problems)
            return f"error: {'; '.join(problems)}", True

        if tool.destructive and not self.approve(call.name, call.args):
            self._trace(i, "denied", tool=call.name)
            return "error: action denied. A human must approve destructive actions.", True

        # A timeout does not prove that a write failed. Repeating it could apply it twice.
        safe_to_repeat = tool.idempotent or not tool.destructive
        retries = self.limits.max_tool_retries if safe_to_repeat else 0

        start = time.monotonic()
        is_error = False
        for attempt in range(retries + 1):
            try:
                result = str(tool.fn(**call.args))
                break
            except TransientError as exc:
                if attempt == retries:
                    is_error = True
                    result = f"error: tool kept failing: {exc}" if safe_to_repeat else (
                        f"error: outcome unknown: {exc}. The action may have been applied. "
                        "Check its state before trying again.")
                    break
                time.sleep(self.limits.backoff_seconds * (2 ** attempt))
            except Exception as exc:  # tool bugs go back to the model as errors
                is_error = True
                result = f"error: {type(exc).__name__}: {exc}"
                break

        if len(result) > self.limits.max_result_chars:
            result = result[: self.limits.max_result_chars] + " ...[truncated]"
        self._trace(i, "tool", tool=call.name, ok=not is_error,
                    ms=round((time.monotonic() - start) * 1000, 1))
        return result, is_error

    # -- Observability -----------------------------------------------------

    def _trace(self, iteration: int, event: str, **fields: Any) -> None:
        record = {"iteration": iteration, "event": event, **fields}
        self.events.append(record)
        if self.echo_trace:
            print(json.dumps(record))


# --------------------------------------------------------------------------
# Optional live adapter (message mapping is tested; live calls are not)
# --------------------------------------------------------------------------


class AnthropicModel:
    """Adapter for the Anthropic Messages API tool-use format.

    Requires `pip install anthropic`, ANTHROPIC_API_KEY, and a model name.
    """

    def __init__(self, model: str, max_tokens: int = 16000,
                 system: str = "You are a careful assistant. Use tools when needed.",
                 client: Any = None):
        if client is None:
            import anthropic  # imported lazily so the offline demo has no dependency

            client = anthropic.Anthropic()
        self._client = client
        self._model = model
        self._max_tokens = max_tokens  # on models that think, this covers thinking plus the answer
        self._system = system

    def decide(self, history: list, tools: list) -> Step:
        response = self._client.messages.create(
            model=self._model, max_tokens=self._max_tokens, system=self._system,
            tools=tools, messages=self._to_messages(history))
        if response.stop_reason == "tool_use":
            calls = [ToolCall(b.id, b.name, dict(b.input))
                     for b in response.content if b.type == "tool_use"]
            return ToolCalls(calls, raw=response.content)
        if response.stop_reason in ("end_turn", "stop_sequence"):
            return Final("".join(b.text for b in response.content if b.type == "text"))
        # max_tokens, refusal, and so on: any text or tool call here may be cut off
        return Incomplete(str(response.stop_reason))

    @staticmethod
    def _to_messages(history: list) -> list:
        messages: list = []
        for item in history:
            if item["role"] == "user":
                messages.append({"role": "user", "content": item["text"]})
            elif item["role"] == "assistant":
                messages.append({"role": "assistant", "content": item["raw"]})
            else:
                block = {"type": "tool_result", "tool_use_id": item["id"],
                         "content": item["result"], "is_error": item["is_error"]}
                # All results for one assistant turn go back in a single user message.
                if messages[-1]["role"] == "user":
                    messages[-1]["content"].append(block)
                else:
                    messages.append({"role": "user", "content": [block]})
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
