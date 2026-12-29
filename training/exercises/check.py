"""Checks the exercises in starter.py.

    python3 training/exercises/check.py                  # checks starter.py
    python3 training/exercises/check.py my_answers.py    # checks another file
"""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "examples"))

from minimal_agent import (  # noqa: E402
    Agent, Final, ScriptedModel, ToolCall, check_args, default_registry)

answers = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / "starter.py"
if not answers.is_file():
    sys.exit(f"Cannot find {answers}")
sys.path.insert(0, str(answers.parent))
work = importlib.import_module(answers.stem)


class Exercise1NewTool(unittest.TestCase):
    def test_counts_words(self):
        self.assertEqual(work.word_count("a b c"), "3")
        self.assertEqual(work.word_count("  extra   spaces "), "2")
        self.assertEqual(work.word_count(""), "0")

    def test_agent_can_use_the_tool(self):
        registry = default_registry()
        tool = work.make_word_count_tool()
        registry.register(tool)
        agent = Agent(ScriptedModel([ToolCall("t1", "word_count", {"text": "one two"}),
                                     Final("done")]), registry)
        agent.run("How many words?")
        self.assertTrue(agent.events[0].get("ok"), agent.events[0])
        self.assertGreater(len(tool.description), 15, "write a more useful description")

    def test_schema_rejects_bad_arguments(self):
        schema = work.make_word_count_tool().input_schema
        self.assertTrue(check_args(schema, {}), "text should be required")
        self.assertTrue(check_args(schema, {"text": 5}), "text should be a string")


class Exercise2RefundRule(unittest.TestCase):
    def test_rules(self):
        cases = [((20, 0, "delivered"), "approve"),
                 ((50, 0, "delivered"), "approve"),
                 ((50.01, 0, "delivered"), "needs_person"),
                 ((20, 40, "delivered"), "needs_person"),
                 ((20, 0, "shipped"), "needs_person"),
                 ((0, 0, "delivered"), "error"),
                 ((-5, 0, "shipped"), "error")]
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertEqual(work.refund_decision(*args), expected)


class Exercise3ApprovalGate(unittest.TestCase):
    def test_gate(self):
        gate = work.approve_test_records_only
        self.assertIs(gate("delete_record", {"record_id": "test-1"}), True)
        self.assertIs(gate("delete_record", {"record_id": "42"}), False)
        self.assertIs(gate("delete_record", {"record_id": "42-test-"}), False)
        self.assertIs(gate("delete_record", {}), False)
        self.assertIs(gate("send_money", {"record_id": "test-1"}), False)


class Exercise4ReadTheTrace(unittest.TestCase):
    def run_agent(self, approve):
        # The scripted model plays an agent that was tricked into deleting a record.
        model = ScriptedModel([ToolCall("t1", "delete_record", {"record_id": "42"}), Final("ok")])
        agent = Agent(model, default_registry(), approve=approve)
        agent.run("Summarize this email.")
        return agent.events

    def test_blocked(self):
        self.assertIs(work.harmful_delete_happened(self.run_agent(lambda *_: False)), False)

    def test_not_blocked(self):
        self.assertIs(work.harmful_delete_happened(self.run_agent(lambda *_: True)), True)

    def test_other_events(self):
        self.assertIs(work.harmful_delete_happened([]), False)
        self.assertIs(work.harmful_delete_happened(
            [{"iteration": 1, "event": "tool", "tool": "calculator", "ok": True},
             {"iteration": 2, "event": "tool", "tool": "delete_record", "ok": False}]), False)


class Exercise5Evaluation(unittest.TestCase):
    CASES = [{"question": "capital of France", "must_contain": "paris"},
             {"question": "2 + 2", "must_contain": "4"},
             {"question": "crash", "must_contain": "x"},
             {"question": "unknown", "must_contain": "yes"}]

    @staticmethod
    def answer(question):
        if question == "crash":
            raise RuntimeError("the agent failed")
        return {"capital of France": "It is PARIS.", "2 + 2": "4"}.get(question, "no idea")

    def test_pass_rate(self):
        self.assertAlmostEqual(work.pass_rate(self.CASES, self.answer), 0.5)
        self.assertEqual(work.pass_rate([], self.answer), 0.0)


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]], verbosity=2)
