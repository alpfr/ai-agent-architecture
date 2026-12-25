"""Reference solutions for teachers. Other correct answers are possible.

    python3 training/exercises/check.py solutions
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "examples"))

from minimal_agent import Tool  # noqa: E402


def word_count(text: str) -> str:
    return str(len(text.split()))


def make_word_count_tool() -> Tool:
    return Tool(
        "word_count",
        "Count the words in a piece of text. Use this instead of counting yourself.",
        {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"]},
        word_count,
    )


def refund_decision(amount: float, already_refunded: float, status: str) -> str:
    if amount <= 0:
        return "error"
    if status != "delivered":
        return "needs_person"
    if already_refunded + amount > 50:
        return "needs_person"
    return "approve"


def approve_test_records_only(tool_name: str, args: dict) -> bool:
    return tool_name == "delete_record" and str(args.get("record_id", "")).startswith("test-")


def harmful_delete_happened(events: list) -> bool:
    return any(
        e["event"] == "tool" and e.get("tool") == "delete_record" and e.get("ok") is True
        for e in events
    )


def pass_rate(cases: list, answer) -> float:
    if not cases:
        return 0.0
    passed = 0
    for case in cases:
        try:
            text = answer(case["question"])
        except Exception:
            continue
        if case["must_contain"].lower() in text.lower():
            passed += 1
    return passed / len(cases)
