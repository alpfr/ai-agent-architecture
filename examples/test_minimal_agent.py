import os
import sys
import unittest
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(__file__))

from minimal_agent import (  # noqa: E402
    Agent, AnthropicModel, Final, Incomplete, Limits, ScriptedModel, Tool, ToolCall,
    ToolCalls, ToolRegistry, TransientError, calculator, check_args, default_registry,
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

    def test_parallel_calls_all_run(self):
        seen = {}

        class Spy:
            n = 0

            def decide(self, history, tools):
                self.n += 1
                if self.n == 1:
                    return ToolCalls([ToolCall("a", "calculator", {"expression": "1 + 1"}),
                                      ToolCall("b", "calculator", {"expression": "2 + 2"})])
                seen["results"] = [(h["id"], h["result"]) for h in history if h["role"] == "tool"]
                return Final("done")

        Agent(Spy(), default_registry(), limits=FAST).run("go")
        self.assertEqual(seen["results"], [("a", "2"), ("b", "4")])

    def test_incomplete_turn_is_not_an_answer(self):
        self.assertIn("did not finish", make_agent([Incomplete("max_tokens")]).run("go"))

    def test_time_limit_stops_the_loop(self):
        agent = make_agent([Final("never")], limits=Limits(max_seconds=0))
        self.assertIn("time limit", agent.run("go"))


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

    def _failing_write(self, **kwargs):
        state = {"n": 0}

        def write():
            state["n"] += 1
            raise TransientError("timeout")

        reg = ToolRegistry()
        reg.register(Tool("write", "write", {"type": "object", "properties": {}}, write,
                          destructive=True, **kwargs))
        make_agent([ToolCall("1", "write", {}), Final("done")], registry=reg,
                   approve=lambda name, args: True).run("go")
        return state["n"]

    def test_destructive_tool_is_not_retried(self):
        self.assertEqual(self._failing_write(), 1)

    def test_idempotent_destructive_tool_is_retried(self):
        self.assertEqual(self._failing_write(idempotent=True), 3)

    def test_malformed_call_never_reaches_the_approver(self):
        asked = []
        agent = make_agent([ToolCall("1", "delete_record", {"record_id": 9}), Final("ok")],
                           approve=lambda name, args: asked.append(name) or True)
        agent.run("go")
        self.assertEqual(asked, [])

    def test_check_args(self):
        schema = {"properties": {"n": {"type": "integer"}, "s": {"type": "string"}}, "required": ["n"]}
        self.assertEqual(check_args(schema, {"n": 1, "s": "x"}), [])
        self.assertEqual(len(check_args(schema, {})), 1)
        self.assertEqual(len(check_args(schema, {"n": True})), 1)
        self.assertEqual(len(check_args(schema, {"n": 1, "extra": 1})), 1)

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


class AnthropicAdapterTests(unittest.TestCase):
    """Checks the message mapping with a fake client. No network."""

    def _run(self, *responses):
        requests, queue = [], list(responses)

        def create(**kwargs):
            requests.append(kwargs)
            return queue.pop(0)

        model = AnthropicModel("test-model", client=NS(messages=NS(create=create)))
        return Agent(model, default_registry(), limits=FAST).run("go"), requests

    def test_parallel_results_return_in_one_message_with_blocks_intact(self):
        content = [NS(type="thinking", thinking="", signature="sig"),
                   NS(type="tool_use", id="a", name="calculator", input={"expression": "1 + 1"}),
                   NS(type="tool_use", id="b", name="calculator", input={})]
        answer, requests = self._run(
            NS(stop_reason="tool_use", content=content),
            NS(stop_reason="end_turn", content=[NS(type="text", text="done")]))
        self.assertEqual(answer, "done")
        user, assistant, results = requests[1]["messages"]
        self.assertEqual([user["role"], assistant["role"], results["role"]], ["user", "assistant", "user"])
        self.assertIs(assistant["content"], content)
        self.assertEqual([(b["tool_use_id"], b["is_error"]) for b in results["content"]],
                         [("a", False), ("b", True)])

    def test_cut_off_or_refused_turns_are_not_answers(self):
        for reason in ("max_tokens", "refusal"):
            answer, _ = self._run(NS(stop_reason=reason, content=[NS(type="text", text="partial")]))
            self.assertIn(reason, answer)
            self.assertNotIn("partial", answer)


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
