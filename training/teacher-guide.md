# Teacher Guide

> **This page contains answers, and so does `exercises/solutions.py`.** If students use this same repository, they can see both. To prevent that, give them a copy without these two files.

## Who This Is Written For

College students or adult beginners with basic Python. This is an assumption, so adapt it:

| Your class | Change |
|---|---|
| **No coding** | Skip the exercises. Use the group activities, and the no-code final project |
| **Under 18** | Use the offline exercises only, or a service your school has approved. Check each service's current age rules. For US users, Claude's consumer accounts were [reported](https://www.neoteo.com/en/chatgpt-gemini-and-claude-age-limits-in-the-us) in October 2026 to require age 18, and ChatGPT's to require a parent's permission under 18 |
| **Experienced programmers** | Combine Lessons 1 and 2. Connect a real model in Lesson 4, following [the example's instructions](../examples/README.md) |
| **One-day workshop** | Lessons 2, 3, 5, and 6, with Exercises 1 to 4 |

## Before the First Class

- [ ] Run `python3 training/exercises/check.py solutions` on a classroom computer. All checks should pass
- [ ] Agree your class rules for AI use, and share the [Student Guidelines](student-guidelines.md)
- [ ] Open every tutorial link you plan to assign
- [ ] Prepare the Lesson 1 text: a short AI-written paragraph on a topic you know well, with at least two errors

## Timing

For a 90-minute lesson: 10 minutes to review, 20 for main ideas, 45 for activities and code, and 15 for the quick check and discussion. If time is short, set the reading as homework.

## Answers and Notes

**Lesson 1.** (1) It predicts likely text, and does not check whether the text is true. (2) The event may have happened after it was trained, and it cannot look it up without a tool. *Common mistake:* thinking that an LLM is a search engine or a database.

**Lesson 2.** In the activity, three tickets cost 43.50, and 39.15 after the discount. Quick check: (1) ordinary code, (2) a single AI request, (3) an agent, because each result decides the next step. *Common mistake:* calling every chatbot an agent.

**Lesson 3.** Your code runs the tool. That is why your code can check, limit, or refuse a request.

**Lesson 4.** The delete request was refused, because nobody approved it. In the second activity, the agent stops on the third identical request, with the message "Stopped: the agent repeated the same tool call without making progress." Ways it can stop: a final answer, the step limit, the time limit, repeated calls, or a model turn that did not finish.

**Lesson 5.** A model can be persuaded or make a mistake, while code applies the rule every time. For the design activity, a sensible sort is: allow reading the timetable and searching the web, ask before emailing a teacher or deleting a file, and never allow changing a grade. Accept other answers with good reasons. Note that web search brings in untrusted content, which leads into Lesson 6.

**Lesson 6.** Look for limits outside the model: no sending without approval, approved recipients only, or no access to private files. "Tell the model to ignore it" is not enough. Quick check: any of the three can be correct if the student names the cost. For example, without sending, the assistant can only draft.

**Lesson 7.** No. One case is too small a difference on ten cases, and results vary between runs. Use more cases, and repeat them.

**Lesson 8.** There is no single right answer. Look for who could be harmed, whether a decision can be appealed, and who is responsible. For the career discussion, be honest that entry-level jobs are competitive, and that experts disagree about the causes.

## Exercises

| Exercise | Lesson | Practices | Common mistake |
|---|---|---|---|
| 1. New tool | 3 | Descriptions and schemas | Leaving out `required` |
| 2. Refund rule | 5 | Rules in code | Forgetting earlier refunds |
| 3. Approval gate | 5 | Deny by default | Checking the id but not the tool name |
| 4. Read a trace | 6 | Finding what really happened | Counting a denied call as harm |
| 5. Evaluation | 7 | Pass rates | Letting one crash stop the whole test |

Reference answers are in [solutions.py](exercises/solutions.py).

## Marking the Final Project

| Part | Points | Full marks |
|---|---|---|
| **Problem and design** | 20 | Clear user and need, a good reason to use an agent, and what it must never do |
| **Working agent** | 25 | Runs from the instructions, with a useful new tool (or a complete no-code design) |
| **Safety** | 20 | A limit in code and an approval step, both shown to work |
| **Testing** | 20 | At least eight cases, including two attacks, with honest results |
| **Explanation** | 15 | Can explain the trace, the failures, and how AI was used |

Give credit for a failure that is found and explained well. Ask each student two questions about their own code or design. This tells you more than software that claims to detect AI writing, which can wrongly accuse students.

## Keeping It Current

- Before each term, open the links in [Free Tutorials](free-tutorials.md), and check the dates in the [Career Guide](careers.md). The automatic link check does not cover this folder.
- Model names belong only in [Model Selection](../docs/models.md).
