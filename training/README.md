# AI Agents and LLMs: Student Course

A short course for students who are new to large language models (LLMs) and AI agents. It teaches how agents work, how to build a safe one, and how to judge whether it works.

**For:** beginners who can write a simple Python function. Lessons 1, 2, and 8 need no coding.
**Time:** eight lessons of about 90 minutes each.
**Cost:** nothing. The exercises run offline, with no API key or AI account.

**Want to build an app instead?** Start with [Build Your Own App](build-an-app/README.md). No coding experience is needed.

## Your Path

```mermaid
flowchart TD
    START(["Start here"]) --> U

    subgraph U ["1. Understand"]
        direction LR
        L1["Lesson 1<br/>What an LLM does"] --> L2["Lesson 2<br/>From chatbot to agent"]
    end

    subgraph B ["2. Build"]
        direction LR
        L3["Lesson 3<br/>Instructions and tools<br/><b>Exercise 1</b>"] --> L4["Lesson 4<br/>Inside the loop"]
    end

    subgraph P ["3. Protect"]
        direction LR
        L5["Lesson 5<br/>Guardrails<br/><b>Exercises 2 and 3</b>"] --> L6["Lesson 6<br/>Attacks on agents<br/><b>Exercise 4</b>"]
    end

    subgraph T ["4. Test and reflect"]
        direction LR
        L7["Lesson 7<br/>Does it work?<br/><b>Exercise 5</b>"] --> L8["Lesson 8<br/>People, rules, and work"]
    end

    U --> B --> P --> T --> F["Final project"]
    F --> N1["Free tutorials"]
    F --> N2["Career guide"]

    classDef lesson fill:#16213e,stroke:#2e86c1,color:#fff
    classDef goal fill:#1e7e45,stroke:#1e7e45,color:#fff
    classDef next fill:#533483,stroke:#533483,color:#fff
    class L1,L2,L3,L4,L5,L6,L7,L8 lesson
    class START,F goal
    class N1,N2 next
```

Work through the lessons in order, because each one builds on the last. After the final project, choose a tutorial and read the career guide.

## Course Materials

| File | What it is |
|---|---|
| [Student Guidelines](student-guidelines.md) | Rules for using AI honestly and safely, and for building agents |
| [Lessons](lessons.md) | Eight lessons with goals, reading, activities, and quick checks |
| [Exercises](exercises/starter.py) | Five short Python exercises that check themselves |
| [Free Tutorials](free-tutorials.md) | Free courses and videos, with the level and any limits |
| [Career Guide](careers.md) | Roles, what employers ask for, and what to expect |
| [Prompt and Context Engineering](prompt-and-context/README.md) | How to ask well, what to include, and a lab with a free model |
| [Build Your Own App](build-an-app/README.md) | A separate class for students and small businesses. Everyone leaves with a working app |

Teachers: the answers, timings, and marking guide are kept in a separate private folder. They are not part of this repository.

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
