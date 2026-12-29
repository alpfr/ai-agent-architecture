# Request Desk: Starter App

A small app for a business that takes requests, such as a repair shop, tutor, or baker.

- **Customers** fill in a short form.
- **The owner** signs in, reads requests, and can ask a free AI model to draft a reply.
- **Nothing is sent automatically.** The owner checks the draft and copies it into an email.

It needs only Python 3.9 or newer. The AI part needs [Ollama](../free-models.md), but everything else works without it.

## Run It

In a terminal, from this folder:

```bash
python3 app.py
```

On Windows, type `python` instead of `python3`. Then open the two addresses it prints. The owner password is printed too, and changes each time.

To choose your own password on a Mac or Linux:

```bash
OWNER_PASSWORD="choose-a-long-one" python3 app.py
```

To check that your computer is ready, run `python3 check_laptop.py`. To test the AI part alone, run `python3 ai.py`. To run the tests, use `python3 test_app.py`.

## What Is in Each File

| File | Job |
|---|---|
| `app.py` | The pages, the saved requests, and the sign-in |
| `ai.py` | Asks the model for a draft. Its settings are at the top |
| `facts.txt` | What the AI should know about the business. Change this to fit yours |
| `check_laptop.py` | Checks that a computer is ready for class |
| `test_app.py` | Checks that the app works, with a stand-in for the AI |
| `requests.db` | Your saved requests. The app creates it the first time it runs. Never share it or put it on GitHub |

## How It Protects People

| Risk | What the app does |
|---|---|
| A stranger reads the requests | The owner page needs a password |
| A customer types code into the form | The page shows it as plain text |
| A customer's message tries to give the AI orders | The AI can only write a draft. It cannot send, delete, or see other requests |
| Private details reach an AI service | Only the message and `facts.txt` are sent, not the name or contact box. A customer could still type private details into the message |
| The AI is slow or off | The owner sees a clear note, and can write the reply by hand |

## Before You Put It Online

**Do not put this version on the internet.** It is made for learning, and accepts visits only from your own computer. An online version also needs:

- A proper web server and a secure address that starts with `https`
- Protection against password guessing and spam
- Backups, updates, and someone who watches for problems
- A privacy notice, and a rule for deleting old requests

The [take-home guide](../take-home.md#before-you-go-online) has the full list. Ask a developer to check it with you.
