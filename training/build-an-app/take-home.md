# Take-Home Guide

Keep this page. It has what you need to look after your app and build the next one.

## My One-Page Guide

Fill this in during Session 6:

| | |
|---|---|
| **App name, and what it does** | |
| **Where the code is** | |
| **Where the saved data is** | `requests.db`, in the app folder |
| **How to start it** | `python3 app.py` |
| **How to stop it** | Ctrl+C in the terminal |
| **AI model it uses** | |
| **Date of last backup, and where** | |
| **Monthly cost** | |
| **Who can help me** | |

Write down **where** your passwords are kept, such as a password manager, but never the passwords themselves.

## Steps for Your Next App

1. Write the [one-page plan](workbook.md#session-1-plan-and-set-up).
2. Check whether a product already does it.
3. Draw up to three screens.
4. Build one step at a time: ask, read, try, save a copy.
5. Test it with the [break-it table](workbook.md#session-5-test-and-protect).
6. Watch one real person use it.
7. Fix the biggest problem. Then decide: continue, change, or stop.

## Prompts to Reuse

**Plan**
> I want to build a small app for [who] that solves [problem]. Ask me five questions, one at a time, before you suggest anything. Then suggest the smallest useful first version.

**Take one step**
> Here is my code. I want to [one change]. Tell me which parts must change and why. Then show me only the first change, and how to test it.

**Understand**
> Explain this part to a beginner. What would break if I removed it?

**Fix**
> I did [steps]. I expected [this], but [that] happened. Here is the exact error. Give me the most likely cause, and how to check it, before you change any code.

**Review**
> Review this code as a careful security tester. List the problems, most serious first, and how I can confirm each one. Do not change the code.

AI answers can be wrong. Try each change yourself, and never paste in passwords, keys, or real customer details.

## Looking After Your App

**Every week, if you use it:** copy the app folder, including `requests.db`, to a safe place. Keep more than one copy. The folder now holds personal data, so protect the copies too.

**Every month:** delete requests you no longer need, update Python and Ollama, and open one backup to check that it works.

**Before every change:** save a copy. After you change the prompt, the facts, or the model, run your [ten test questions](../prompt-and-context/README.md#write-your-own-tests) again.

## Privacy Before You Use Real Data

In class you used made-up customers. Before you enter real ones:

- [ ] I collect only what I need, and I know when I will delete it
- [ ] Customers are told what I keep, and that AI helps draft replies
- [ ] If I use an online AI service, I have **read its data terms**: whether it keeps what I send, uses it to train models, or lets people read it, and whether business use is allowed
- [ ] I do not use a free online service that may reuse customer messages
- [ ] My computer has a password, and my backups are protected
- [ ] I have checked the privacy laws that apply to me

## Before You Go Online

The class version is for your own computer. Before other people use an app over the internet:

- [ ] A developer has reviewed it
- [ ] It runs on a proper web server, with an address that starts with `https`
- [ ] Sign-in is protected against repeated guessing, and each person has their own account
- [ ] The form is protected against spam
- [ ] Data is backed up automatically, and you have tested a restore
- [ ] A privacy notice says what you collect, why, and for how long
- [ ] You know which privacy laws apply to you
- [ ] The AI model runs on a service meant for business use, with a spending limit
- [ ] People are told when they are reading or talking to AI
- [ ] Hosting, web address, code, and AI accounts are **in your name**
- [ ] Someone will notice if it stops working

## When to Ask a Professional

Get help **before** you build any of these:

- Payments or bank details
- Health, legal, or financial advice
- Information about children
- Decisions about people, such as hiring, lending, or housing
- Anything that would seriously harm someone if it were wrong, lost, or leaked

See [Compliance](../../docs/compliance.md) for rules to know, and [Security](../../docs/security.md) for common attacks.

## Keep Learning

- [Free AI and agent tutorials](../free-tutorials.md)
- [Student course on AI agents](../README.md)
- [Career guide](../careers.md)
