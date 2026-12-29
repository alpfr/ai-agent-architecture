# Build Your Own App with AI

A hands-on class for students and small business owners. Everyone leaves with a working app, and with the practice to build the next one alone.

**For:** beginners. You do not need to know how to code.
**Time:** six sessions of about two hours.
**Cost:** nothing for the starter app. It uses a free AI model that runs on your own computer with [Ollama](free-models.md).

## How the Class Works

You build twice. First we all build the same app, so that everyone learns the steps. Then you build your own, with less help each week.

```mermaid
flowchart TD
    subgraph T ["Build together"]
        direction LR
        S1["<b>Session 1</b><br/>Plan and set up"] --> S2["<b>Session 2</b><br/>Run and understand"] --> S3["<b>Session 3</b><br/>Change and fix"]
    end
    subgraph Y ["Build your own"]
        direction LR
        S4["<b>Session 4</b><br/>First version"] --> S5["<b>Session 5</b><br/>Test and protect"] --> S6["<b>Session 6</b><br/>Show and take home"]
    end
    T --> Y --> A["<b>On your own</b><br/>Improve it, or start another"]

    classDef step fill:#16213e,stroke:#2e86c1,color:#fff
    classDef goal fill:#1e7e45,stroke:#1e7e45,color:#fff
    class S1,S2,S3,S4,S5,S6 step
    class A goal
```

## What You Take Home

- Your own app and its code, on your computer and in your accounts
- A one-page guide to running, changing, and backing it up
- A [checklist and prompts](take-home.md) for your next app
- A clear idea of when to ask a professional

## Class Materials

| File | What it is |
|---|---|
| [Starter app](app/README.md) | Request Desk: customers send requests, and the owner drafts replies with a free AI model |
| [Student workbook](workbook.md) | What to do in each session |
| [Free AI models](free-models.md) | Setting up Ollama, choosing a model, and free online options |
| [Take-home guide](take-home.md) | Checklists and prompts for your next app |
| [Prompt and context engineering](../prompt-and-context/README.md) | How to ask well, what to include, and how to test it |

## Rules We Build By

1. **Plan before you prompt.** Know who it is for, and the one problem it solves.
2. **Keep the first version small:** one kind of customer and up to three screens.
3. **Change one thing at a time.** Test it, save a copy, then continue.
4. **Understand it.** If you cannot explain a part, ask the AI to explain it before you go on.
5. **AI suggests, and a person decides.** The app never sends, pays, or deletes because an AI said so.
6. **The app must still work when the AI does not.**
7. **Protect privacy.** In class, use made-up customers only, never real names, phone numbers, or orders. After class, read an online AI service's data terms before you send it anything real.
8. **Leave out payments, health data, and children's data** until a professional helps you.

Teachers: the answers and practice bugs are kept in a separate private folder, so that this one is safe to share.

Students who also want to know how AI agents work can take the [agents course](../README.md).
