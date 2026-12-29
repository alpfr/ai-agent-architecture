# Free AI Models for Your App

Checked on **2026-12-27**. Free offers change often, so check again before a class.

There are two different jobs for AI in this class:

| Job | What we use |
|---|---|
| **Inside your app,** such as drafting a reply | A free model on your computer, with Ollama |
| **Helping you build,** such as explaining or changing code | A chat assistant with a free plan. Small local models can help with short questions, but make more mistakes with code |

## Why Ollama

[Ollama](https://ollama.com) runs open models on your own computer.

- **Free:** [no charge or usage limit](https://ollama.com/pricing) for models on your own computer. Its cloud models cost money, and we do not use them.
- **Private:** Ollama says it [does not see your prompts or data](https://docs.ollama.com/faq) when models run on your computer.
- **Works offline** after the model is downloaded.

The limits are just as real:

- Small models make more mistakes than large online ones. **Always check the answer.**
- It can be slow on older computers.
- It works only while your computer is on and Ollama is running.

## Set Up Ollama

1. Download it from [ollama.com/download](https://ollama.com/download), and open it. You do not need to sign in to use models on your computer.
2. Open a terminal. On a Mac, open Terminal. On Windows, open PowerShell.
3. Download a model. This is a few gigabytes, so do it **before class**:

   ```bash
   ollama pull qwen3.5:4b
   ```

4. Try it, and type `/bye` to leave:

   ```bash
   ollama run qwen3.5:4b
   ```

5. Check that everything is ready. From the starter app folder:

   ```bash
   python3 check_laptop.py
   ```

To be sure that nothing uses the cloud, turn off its cloud features by setting `OLLAMA_NO_CLOUD=1`, as its [FAQ](https://docs.ollama.com/faq) explains.

## Choose a Model

| Your computer's memory | Try | Download |
|---|---|---|
| Less than 8 GB, or very slow | `qwen3.5:0.8b` | About 1 GB. Weak answers, fine for learning |
| 8 GB | `qwen3.5:4b` | About 4 GB. Close other programs |
| 16 GB | `qwen3.5:9b` | About 7 GB. Better answers |

Sizes come from the [Ollama library](https://ollama.com/library/qwen3.5). To find your memory, open "About This Mac" on a Mac, or Settings, System, About on Windows.

The page for `qwen3.5:4b` shows an Apache 2.0 license, which allows business use. **For any other model, read its license first:** `ollama show MODEL_NAME`. Free to download does not always mean free for every business use.

To use another model in the starter app, set its name before you start the app:

```bash
AI_MODEL=qwen3.5:9b python3 app.py
```

In Windows PowerShell, use two lines:

```powershell
$env:AI_MODEL = "qwen3.5:9b"
python app.py
```

## Free Online Models

Use one of these if your computer is too slow, or if your app must run online. The app needs only different settings, not different code.

| Service | Free limit | Know before you use it |
|---|---|---|
| [Groq](https://console.groq.com/docs/rate-limits) | 100 requests a day for each chat model listed | Limits have been cut recently. Follows the common format our app uses |
| [Gemini API](https://ai.google.dev/gemini-api/terms) | Shown in your account | Outside Europe, Google may use what you send to improve its products, and people may read it. Google says not to send personal or confidential information. You must be 18, and may not use it in apps for under-18s |
| [OpenRouter](https://openrouter.ai/blog/tutorials/free-llm-apis-compared/) free models | [Reported](https://vaaya.ai/blog/free-llm-api) as 50 requests a day | Privacy depends on which company runs the model |

Example settings for Groq:

```bash
export AI_BASE_URL=https://api.groq.com/openai/v1
export AI_MODEL=openai/gpt-oss-20b
export AI_API_KEY=paste-your-key-here
python3 app.py
```

**Safety rules for online models**

- Treat the key like a password. Never put it in your code, a screenshot, or GitHub.
- Do not send names, contact details, or private business information.
- Read the terms before business use. Some free plans are for trials only.
- A free plan can end or shrink at any time, so your app must work without it.

## Running on Your Computer or Online?

| | On your computer | Online |
|---|---|---|
| **Good for** | Learning, or one owner at one desk | Customers using it from their own phones |
| **AI model** | Ollama, free | An online model, free up to a limit or paid |
| **Monthly cost** | None beyond electricity | Often some hosting and AI cost |
| **Work needed** | Little | Security, backups, updates, and privacy duties |

An app online cannot use the Ollama on your laptop in any safe, simple way. **Never open Ollama to the internet,** because anyone could then use it. Start on your computer, and go online only after the checks in the [take-home guide](take-home.md#before-you-go-online).
