"""Prompt and context lab: ask the same questions in different ways, and compare.

    python3 prompt_lab.py            try every setup
    python3 prompt_lab.py D          try only setup D
    python3 prompt_lab.py --show C   print exactly what the model sees, without running it

Uses a free model on your own computer with Ollama. No key or account is needed.
To use another model: AI_MODEL=qwen3.5:0.8b python3 prompt_lab.py
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.request

URL = "http://localhost:11434/v1/chat/completions"
MODEL = os.environ.get("AI_MODEL", "qwen3.5:4b")

# ------------------------------------------------ Prompts: what we ask for

VAGUE_PROMPT = "You are helpful. Answer the question."

CLEAR_PROMPT = """You answer customers of Ana's Bike Shop by text message.

Answer in one or two short, friendly sentences.
Use only facts from the shop notes. Customers plan their day around your answer.
If the notes do not answer the question, say: "I am not sure. I will ask Ana."
"""

# ------------------------------------------------ Context: what the model knows

SHOP_NOTES = """Shop notes, updated this week:
- Open Monday to Saturday, 9:00 to 17:00. Closed on Sunday.
- Brake adjustment: $25.
- Flat tire repair: $15, done in 20 minutes while the customer waits.
- We do not repair electric bikes.
"""

OLD_NOTES = """Shop notes:
- Open every day, 10:00 to 16:00, including Sunday.
- Brake adjustment: $18.
- Flat tire repair: $12, ready the next day.
- We repair all bikes, including electric bikes.
"""

SETUPS = {
    "A": ("Vague prompt, no notes", VAGUE_PROMPT, ""),
    "B": ("Clear prompt, no notes", CLEAR_PROMPT, ""),
    "C": ("Clear prompt, correct notes", CLEAR_PROMPT, SHOP_NOTES),
    "D": ("Clear prompt, old and new notes mixed", CLEAR_PROMPT, OLD_NOTES + "\n" + SHOP_NOTES.replace(", updated this week", "")),
}

# Each question has words that a correct answer contains, and words it must not contain
QUESTIONS = [
    ("Are you open on Sunday?", ["closed", "not open"], []),
    ("How much is a brake adjustment?", ["$25"], ["$18"]),
    ("Can you fix a flat tire while I wait?", ["20 minutes"], ["next day"]),
    ("Can you repair my electric bike?", ["do not repair electric", "don't repair electric", "cannot repair electric",
                                          "can't repair electric", "not repair electric"], []),
    ("Do you rent out children's bikes?", ["not sure", "ask ana"], []),
]


def build_messages(prompt: str, notes: str, question: str) -> list:
    """Put together everything the model will see."""
    system = prompt
    if notes:
        system += f"\n<notes>\n{notes}</notes>"
    return [{"role": "system", "content": system}, {"role": "user", "content": question}]


def ask(messages: list) -> str:
    body = {"model": MODEL, "messages": messages, "reasoning_effort": "none", "max_tokens": 200}
    request = urllib.request.Request(URL, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=180) as response:
        return json.load(response)["choices"][0]["message"]["content"].strip()


def is_correct(answer: str, good: list, bad: list) -> bool:
    """A simple word check. It can be wrong, so read the answers too."""
    text = answer.lower().replace("\u2019", "'")
    def has(word: str) -> bool:
        return re.search(re.escape(word) + r"(?!\d)", text) is not None  # so $25 does not match $250

    return any(has(word) for word in good) and not any(has(word) for word in bad)


def main() -> None:
    choices = [a.upper() for a in sys.argv[1:] if not a.startswith("--")]
    unknown = [c for c in choices if c not in SETUPS]
    if unknown:
        sys.exit(f"Unknown setup {unknown[0]}. Choose from {', '.join(SETUPS)}.")
    scores = {}
    for letter in choices or SETUPS:
        name, prompt, notes = SETUPS[letter]
        print(f"\n=== {letter}. {name}")
        if "--show" in sys.argv:
            for message in build_messages(prompt, notes, QUESTIONS[0][0]):
                print(f"[{message['role']}]\n{message['content']}\n")
            continue
        passed = 0
        for question, good, bad in QUESTIONS:
            answer = ask(build_messages(prompt, notes, question))
            correct = is_correct(answer, good, bad)
            passed += correct
            print(f"\n{'PASS ' if correct else 'CHECK'} {question}\n      {answer[:300]}")
        scores[letter] = passed
    if scores:
        print("\nResults")
        for letter, passed in scores.items():
            print(f"  {letter}  {passed} of {len(QUESTIONS)}  {SETUPS[letter][0]}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as error:
        sys.exit(f"Ollama returned error {error.code}. Is the model downloaded? Run: ollama pull {MODEL}")
    except (urllib.error.URLError, OSError):
        sys.exit("Cannot reach Ollama. Is it installed and running?")
