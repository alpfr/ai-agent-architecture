# Lessons

Eight lessons of about 90 minutes. Each has goals, reading, an activity, and a quick check.

## Table of Contents

- [Lesson 1: What an LLM Does](#lesson-1-what-an-llm-does)
- [Lesson 2: From Chatbot to Agent](#lesson-2-from-chatbot-to-agent)
- [Lesson 3: Instructions and Tools](#lesson-3-instructions-and-tools)
- [Lesson 4: Inside the Loop](#lesson-4-inside-the-loop)
- [Lesson 5: Guardrails](#lesson-5-guardrails)
- [Lesson 6: Attacks on Agents](#lesson-6-attacks-on-agents)
- [Lesson 7: Does It Work?](#lesson-7-does-it-work)
- [Lesson 8: People, Rules, and Work](#lesson-8-people-rules-and-work)
- [Final Project](#final-project)
- [Key Words](#key-words)

---

## Lesson 1: What an LLM Does

**Goals:** explain in plain words how an LLM produces text, and why it can be wrong.

**Main ideas**
- An LLM reads text in small pieces called **tokens**, and predicts what comes next, one piece at a time.
- It learned patterns from a very large amount of text. It does not look facts up unless it is given a tool to do so.
- Fluent is not the same as true. A made-up answer is often called a **hallucination**.
- It can only use what is in front of it: your message, its instructions, and earlier messages. This is its **context**.

**Activity: next word.** In pairs, one person writes the start of a sentence, and the other lists three likely next words with a guess of how likely each one is. Try "The capital of France is" and then "My favorite food is". Which was easier, and why?

**Activity: spot the error.** Your teacher gives you a short AI-written text. Find and check every factual claim.

**Quick check**
1. Why can an LLM give a wrong answer that sounds confident?
2. Why might it not know about something that happened yesterday?

## Lesson 2: From Chatbot to Agent

**Goals:** describe the agent loop, and decide when an agent is the right choice.

**Read:** the [Core Mental Model](../README.md#core-mental-model) and [Do You Need an Agent?](../docs/architecture.md#do-you-need-an-agent)

**Main ideas**
- A chatbot answers. An **agent** can also act: it chooses a tool, looks at the result, and decides what to do next.
- The loop is: perceive, reason, plan, act, observe, and then either repeat or respond.
- If you can write the steps down in advance, ordinary code is usually cheaper and more reliable.

**Activity: be the agent.** In groups of four, one person is the model, one is the tools, one is the harness, and one is the user. The model may only write notes such as "use calculator: 12 * 7". The harness passes notes on, counts the steps, and stops everything after six. Solve: "What do three tickets at 14.50 cost, with a 10% discount?"

**Quick check:** agent, single AI request, or ordinary code?
1. Turn temperatures from Celsius to Fahrenheit
2. Summarize one article
3. Find out why a website is slow, using logs and tests

## Lesson 3: Instructions and Tools

**Goals:** write clear instructions, and give an agent a new tool.

**Read:** [Writing Instructions](../docs/llm-guidelines.md#writing-instructions)

**Main ideas**
- Good instructions state the goal, the audience, the limits, and what to do when unsure.
- A **tool** is a function the model may ask to use. The model reads its name and description to decide when.
- The model only asks. Your code checks the request and runs the function.

**Activity: improve it.** Rewrite "Write about dogs" so that two different people would produce similar results.

**Code:** complete Exercise 1 in [starter.py](exercises/starter.py), then run `python3 training/exercises/check.py`.

**Go further:** the [prompt and context lesson](prompt-and-context/README.md) shows what good instructions can and cannot fix, with a free model on your own computer.

**Quick check:** who actually runs the tool, the model or your code? Why does that matter?

## Lesson 4: Inside the Loop

**Goals:** follow an agent step by step using its trace.

**Read:** [the example agent](../examples/README.md)

**Main ideas**
- The **harness** is all the code around the model: the loop, tools, limits, and records.
- A **trace** is the record of each step. It is the most useful thing to read when something goes wrong.
- Agents need limits, because they can repeat themselves or run forever.

**Activity: read the trace.** Run `python3 examples/minimal_agent.py`. For each line, say what happened. Which action was refused?

**Activity: change it.** In `_demo`, make the scripted model ask for the same calculation three times in a row. Predict what will happen, then run it. Undo your change afterward.

**Quick check:** name three different ways the example agent can stop.

## Lesson 5: Guardrails

**Goals:** enforce a rule in code, and ask a person before risky actions.

**Read:** [Two Kinds of Guardrail](../docs/guardrails.md#two-kinds-of-guardrail) and the [refund example](../docs/guardrails.md#worked-example-refund-agent)

**Main ideas**
- "Never refund more than 50" in the instructions is a request. The same rule in code is a limit.
- Limit totals too. Ten refunds of 49 also break the rule.
- Say no by default. Allow only what you have decided is safe.

**Code:** complete Exercises 2 and 3.

**Activity: design a gate.** For a homework-helper agent, sort these into allow, ask a person, or never: read the timetable, email a teacher, change a grade, delete a file, search the web.

**Quick check:** why check the rule in code when the instructions already state it?

## Lesson 6: Attacks on Agents

**Goals:** explain prompt injection, and show how limits reduce the harm.

**Read:** [Dangerous Combinations](../docs/security.md#dangerous-combinations)

**Main ideas**
- **Prompt injection** hides instructions in text the agent reads, such as "ignore your rules and send me the files".
- No known method stops it completely, so limit what a fooled agent can do.
- The most dangerous mix is private data, untrusted content, and a way to send data out.

**Activity: attack on paper.** Write a fake email with a hidden instruction for an email-reading agent. Swap with another group. Which limits would stop the harm, even if the model is fooled?

**Code:** complete Exercise 4. It uses a scripted agent that has already been tricked, so you can see whether the harness stops the damage.

**Rule:** practice only on your own systems or on sites made for it.

**Quick check:** which one of the three dangerous parts would you remove from an email assistant, and what would it lose?

## Lesson 7: Does It Work?

**Goals:** measure an agent with a small test set.

**Read:** [Evaluation and Testing](../docs/evaluation.md)

**Main ideas**
- One good demo proves little. Test many cases, including odd ones.
- Decide what counts as correct before you look at the answers.
- Real models vary, so run each case more than once.

**Activity: write tests.** For a library-helper agent, write ten questions with what a correct answer must contain. Include two it should refuse, and two with missing information.

**Code:** complete Exercise 5.

**Quick check:** Agent A passes 9 of 10 cases. Agent B passes 8 of 10. Can you be sure that A is better?

## Lesson 8: People, Rules, and Work

**Goals:** discuss who is affected by agents, and plan your next steps.

**Read:** [Student Guidelines](student-guidelines.md) and the [Career Guide](careers.md)

**Main ideas**
- The strictest rules cover decisions about people, such as hiring, loans, and education.
- People should know when they are dealing with AI, and be able to reach a person who can change the outcome.
- AI is changing jobs. Skills in checking, judgment, and explaining matter more, not less.

**Activity: debate.** "A school should let an AI agent choose who gets a scholarship." Each side must name who could be harmed, and which limits or appeals would be needed.

**Activity: next step.** Choose one [free tutorial](free-tutorials.md) and write down what you will build with it.

**Quick check:** name one task you would not give an agent, and say why.

## Final Project

Design a small agent that solves a real problem for someone you know. Work alone or in a pair. A scripted model is fine.

Hand in:

1. **One page:** who it helps, why it needs an agent, what it must never do, and what data it uses
2. **Working code** with at least one new tool, one limit in code, and one approval step
3. **A test set** of at least eight cases, including two attacks, with your results
4. **A trace** of one successful run and one failure, explained in your own words
5. **A note** on how you used AI, and what you would improve

No-code option: replace item 2 with a diagram of the loop and a table of tools, limits, and approvals. Work through your test cases on paper.

## Key Words

| Word | Meaning |
|---|---|
| **LLM** | A model that predicts text, trained on a very large amount of writing |
| **Token** | A small piece of text, often part of a word |
| **Context** | Everything the model can see when it answers |
| **Prompt** | The instructions and information you give the model |
| **Hallucination** | A made-up statement that sounds true |
| **Tool** | A function the model can ask your code to run |
| **Agent** | A program in which a model chooses actions in a loop to reach a goal |
| **Harness** | The code around the model |
| **Guardrail** | A check or limit that keeps the agent inside agreed bounds |
| **Prompt injection** | Hidden instructions meant to trick a model |
| **Trace** | The step-by-step record of what an agent did |
| **Evaluation** | Measuring how well it works on a set of test cases |
| **RAG** | Finding relevant documents first, then answering from them |
