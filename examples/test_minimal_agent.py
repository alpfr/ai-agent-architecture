import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from minimal_agent import (  # noqa: E402
    Agent, Final, Limits, ScriptedModel, Tool, ToolCall, ToolRegistry,
    TransientError, calculator, default_registry,
)

FAST = Limits(backoff_seconds=0)


def make_agent(steps, **kwargs):
    return Agent(ScriptedModel(steps), kwargs.pop("registry", default_registry()),
                 limits=kwargs.pop("limits", FAST), **kwargs)


class LoopTests(unittest.TestCase):
    def test_direct_answer_skips_tools(self):
        agent = make_agent([Final("hello")])
        self.assertEqual(agent.run("hi"), "hello")
        self.assertEqual([e["event"] for e in agent.events], ["final"])

    def test_tool_result_reaches_the_model(self):
        seen = {}

        class Spy:
            def __init__(self):
                self.calls = 0

            def decide(self, history, tools):
                self.calls += 1
                if self.calls == 1:
                    return ToolCall("1", "calculator", {"expression": "2 + 3"})
                seen["last"] = history[-1]
                return Final("done")

        agent = Agent(Spy(), default_registry(), limits=FAST)
        self.assertEqual(agent.run("add"), "done")
        self.assertEqual(seen["last"]["result"], "5")

    def test_max_iterations_stops_the_loop(self):
        class Endless:
            n = 0

            def decide(self, history, tools):
                self.n += 1
                return ToolCall(str(self.n), "calculator", {"expression": f"{self.n} + 1"})

        agent = Agent(Endless(), default_registry(), limits=Limits(max_iterations=3, backoff_seconds=0))
        self.assertIn("maximum number of iterations", agent.run("go"))

    def test_repeated_identical_call_is_detected(self):
        call = ToolCall("x", "calculator", {"expression": "1 + 1"})
        agent = make_agent([call] * 5)
        self.assertIn("repeated the same tool call", agent.run("go"))


class ToolTests(unittest.TestCase):
    def test_unknown_tool_returns_error_and_loop_continues(self):
        agent = make_agent([ToolCall("1", "nope", {}), Final("recovered")])
        self.assertEqual(agent.run("go"), "recovered")
        self.assertIn("unknown_tool", [e["event"] for e in agent.events])

    def test_missing_argument_is_reported(self):
        agent = make_agent([ToolCall("1", "calculator", {}), Final("ok")])
        agent.run("go")
        self.assertIn("bad_args", [e["event"] for e in agent.events])

    def test_destructive_tool_is_denied_by_default(self):
        agent = make_agent([ToolCall("1", "delete_record", {"record_id": "9"}), Final("ok")])
        agent.run("go")
        self.assertIn("denied", [e["event"] for e in agent.events])

    def test_destructive_tool_runs_when_approved(self):
        agent = make_agent([ToolCall("1", "delete_record", {"record_id": "9"}), Final("ok")],
                           approve=lambda name, args: True)
        agent.run("go")
        self.assertNotIn("denied", [e["event"] for e in agent.events])
        self.assertIn("tool", [e["event"] for e in agent.events])

    def test_transient_errors_are_retried(self):
        state = {"n": 0}

        def flaky():
            state["n"] += 1
            if state["n"] < 3:
                raise TransientError("503")
            return "ok"

        reg = ToolRegistry()
        reg.register(Tool("flaky", "flaky tool", {"type": "object", "properties": {}}, flaky))
        agent = make_agent([ToolCall("1", "flaky", {}), Final("done")], registry=reg)
        agent.run("go")
        self.assertEqual(state["n"], 3)

    def test_long_results_are_truncated(self):
        reg = ToolRegistry()
        reg.register(Tool("big", "big", {"type": "object", "properties": {}}, lambda: "x" * 5000))
        captured = {}

        class Spy:
            n = 0

            def decide(self, history, tools):
                self.n += 1
                if self.n == 1:
                    return ToolCall("1", "big", {})
                captured["result"] = history[-1]["result"]
                return Final("done")

        Agent(Spy(), reg, limits=Limits(max_result_chars=100, backoff_seconds=0)).run("go")
        self.assertTrue(captured["result"].endswith("...[truncated]"))
        self.assertLess(len(captured["result"]), 130)


class CalculatorTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(calculator("12 * (3 + 4)"), "84")
        self.assertEqual(calculator("-2 + 5"), "3")

    def test_rejects_code(self):
        for bad in ("__import__('os').getcwd()", "2 ** 9 ** 9", "open('x')"):
            with self.assertRaises(ValueError):
                calculator(bad)


if __name__ == "__main__":
    unittest.main()
