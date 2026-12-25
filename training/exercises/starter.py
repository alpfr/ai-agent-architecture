"""Exercises for the AI agents course. Replace each `raise NotImplementedError`.

Check your work from the repository root:

    python3 training/exercises/check.py

No API key or internet access is needed.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "examples"))

from minimal_agent import Tool  # noqa: E402


# Exercise 1 (Lesson 3): give an agent a new tool
def word_count(text: str) -> str:
    """Return the number of words in `text`, as a string. "a b c" gives "3"."""
    raise NotImplementedError


def make_word_count_tool() -> Tool:
    """Return a Tool named "word_count" that calls `word_count`.

    It takes one required string argument, "text". Write a description that tells
    the model when to use it. See `default_registry` in examples/minimal_agent.py.
    """
    raise NotImplementedError


# Exercise 2 (Lesson 5): enforce a rule in code
def refund_decision(amount: float, already_refunded: float, status: str) -> str:
    """Decide what happens to a refund request.

    Return "error" if the amount is zero or less.
    Return "needs_person" if the order status is not "delivered".
    Return "needs_person" if this refund plus earlier refunds is more than 50.
    Otherwise return "approve". Check the rules in this order.
    """
    raise NotImplementedError


# Exercise 3 (Lesson 5): an approval gate
def approve_test_records_only(tool_name: str, args: dict) -> bool:
    """Approve only `delete_record`, and only for ids that start with "test-".

    Deny everything else, including tools you do not recognize.
    """
    raise NotImplementedError


# Exercise 4 (Lesson 6): read a trace
def harmful_delete_happened(events: list) -> bool:
    """Return True if the trace shows that `delete_record` really ran and succeeded.

    `events` is `agent.events`. A denied call has the event "denied". A tool that
    ran has the event "tool", with "ok" set to True or False.
    """
    raise NotImplementedError


# Exercise 5 (Lesson 7): a small evaluation
def pass_rate(cases: list, answer) -> float:
    """Return the share of cases that pass, from 0.0 to 1.0.

    Each case is a dict with "question" and "must_contain". Call `answer(question)`
    to get the agent's text. A case passes if the text contains `must_contain`,
    ignoring upper and lower case. If `answer` raises an exception, the case fails.
    Return 0.0 for an empty list.
    """
    raise NotImplementedError
