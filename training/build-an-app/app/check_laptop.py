"""Checks whether this computer is ready for class. Run it a week before.

    python3 check_laptop.py

It changes nothing and sends nothing over the internet.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request

import ai

MODEL = os.environ.get("AI_MODEL", ai.DEFAULT_MODEL)
SLOW_SECONDS = 30


def show(result: str, text: str) -> None:
    print(f"[{result:^5}] {text}")


def memory_gb():
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024**3
    except (AttributeError, ValueError, OSError):
        return None  # Windows does not offer this


def main() -> int:
    ready = True
    print("Checking your computer for class...\n")

    version = ".".join(map(str, sys.version_info[:3]))
    if sys.version_info >= (3, 9):
        show("OK", f"Python {version}")
    else:
        ready = False
        show("FIX", f"Python {version} is too old. Install 3.9 or newer from python.org")

    memory = memory_gb()
    if memory is None:
        show("LOOK", "Memory unknown. On Windows, see Settings, System, About. You want 8 GB or more")
    elif memory >= 7.5:
        show("OK", f"Memory: {memory:.0f} GB")
    else:
        show("LOOK", f"Memory: {memory:.0f} GB. Use the smallest model: ollama pull qwen3.5:0.8b")

    free = shutil.disk_usage(os.path.expanduser("~")).free / 1024**3
    show("OK" if free >= 10 else "LOOK", f"Free disk space: {free:.0f} GB (10 GB or more is best)")

    try:
        with urllib.request.urlopen(ai.LOCAL_URL + "/models", timeout=5) as response:
            models = [m["id"] for m in json.load(response).get("data") or []]
    except (urllib.error.URLError, OSError, ValueError):
        show("FIX", "Ollama is not running. Install it from ollama.com/download, then open it")
        print("\nNot ready yet. Fix the lines marked FIX, then run this again.")
        return 1
    show("OK", "Ollama is running")

    if MODEL not in models:
        show("FIX", f"The model is missing. Run: ollama pull {MODEL}")
        print("\nNot ready yet. Fix the lines marked FIX, then run this again.")
        return 1
    show("OK", f"Model {MODEL} is downloaded")

    print("\nAsking the model for two short drafts. This can take a minute...")
    try:
        ai.suggest_reply("Hello, are you open today?")  # the first answer includes loading time
        start = time.monotonic()
        ai.suggest_reply("Hi, my brakes are loose. Can you help?")
    except ai.AIUnavailable as problem:
        show("FIX", str(problem))
        print("\nNot ready yet. Tell your teacher what the last line says.")
        return 1
    seconds = time.monotonic() - start
    if seconds <= SLOW_SECONDS:
        show("OK", f"One draft took {seconds:.0f} seconds")
    else:
        show("LOOK", f"One draft took {seconds:.0f} seconds, which is slow. Try a smaller model, "
                     "or ask your teacher about a shared computer or an online model")

    print("\nReady for class." if ready else "\nNot ready yet. Fix the lines marked FIX, then run this again.")
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
