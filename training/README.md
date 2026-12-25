# AI Agents and LLMs: Student Course

A short course for students who are new to large language models (LLMs) and AI agents. It teaches how agents work, how to build a safe one, and how to judge whether it works.

**For:** beginners who can write a simple Python function. Lessons 1, 2, and 8 need no coding.
**Time:** eight lessons of about 90 minutes each.
**Cost:** nothing. The exercises run offline, with no API key or AI account.

## Course Materials

| File | What it is |
|---|---|
| [Student Guidelines](student-guidelines.md) | Rules for using AI honestly and safely, and for building agents |
| [Lessons](lessons.md) | Eight lessons with goals, reading, activities, and quick checks |
| [Exercises](exercises/starter.py) | Five short Python exercises that check themselves |
| [Free Tutorials](free-tutorials.md) | Free courses and videos, with the level and any limits |
| [Career Guide](careers.md) | Roles, what employers ask for, and what to expect |
| [Teacher Guide](teacher-guide.md) | Lesson timing, answers, project marking guide, and adaptations |

## What You Will Be Able to Do

By the end, you can:

1. Explain what an LLM does, and why it sometimes makes things up
2. Say when an agent is useful, and when simpler code is better
3. Write clear instructions, and give an agent a tool
4. Read the record of what an agent did, step by step
5. Limit what an agent can do, using code
6. Measure whether an agent works
7. Discuss the effects of agents on people and work

## Set Up

You need Python 3.9 or newer. From the main folder of this repository, run:

```bash
python3 examples/minimal_agent.py
```

You should see an agent use a calculator, look up an order, and be refused permission to delete a record. The "model" in this demo follows a script, so it gives the same result every time.

Then try the exercises. They fail until you complete them, which is expected:

```bash
python3 training/exercises/check.py
```

On Windows, you may need to type `python` instead of `python3`.
