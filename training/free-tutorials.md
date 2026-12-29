# Free AI and Agent Tutorials

Checked on **2026-12-25**. Offers change, so check the page before you assign one. "Free" here means that you can study the material without paying. Where a certificate or running the code can cost money, the table says so.

## Pick One to Start

Follow the questions in the diagram, or use the table below it. Links to every tutorial are further down the page.

```mermaid
flowchart TD
    Q1{"Can you write a<br/>simple Python function?"}
    Q1 -->|"No"| Q2{"Do you want<br/>to learn to code?"}
    Q1 -->|"Yes"| Q3{"What interests<br/>you most?"}

    Q2 -->|"Not now"| A["Elements of AI, Part 1<br/>then AI Fluency for Students"]
    Q2 -->|"Yes"| PY["Learn basic Python first"]
    PY --> Q3

    Q3 -->|"How LLMs work"| B["Machine Learning Crash Course<br/>LLM module"]
    Q3 -->|"Building agents"| C["Hugging Face<br/>Agents Course"]
    Q3 -->|"Security"| D["Lesson 6<br/>then Agent Breaker"]

    B --> B2["LLM Course"]
    C --> C2["Introduction to LangGraph<br/>or Model Context Protocol"]
    D --> D2["OWASP Top 10 for LLMs"]

    A --> P["Make a project<br/>you can explain"]
    B2 --> P
    C2 --> P
    D2 --> P

    classDef question fill:#0f3460,stroke:#2e86c1,color:#fff
    classDef tutorial fill:#533483,stroke:#533483,color:#fff
    classDef goal fill:#1e7e45,stroke:#1e7e45,color:#fff
    class Q1,Q2,Q3 question
    class A,PY,B,C,D,B2,C2,D2 tutorial
    class P goal
```

| If you are | Start with |
|---|---|
| New to AI, with no coding | Elements of AI, Part 1 |
| Curious how LLMs work | Google's Machine Learning Crash Course, LLM module |
| Able to write basic Python, and want to build agents | Hugging Face Agents Course |
| Interested in security | [Lesson 6](lessons.md#lesson-6-attacks-on-agents), then Agent Breaker |
| A teacher | Teaching AI Fluency |

## No Coding Needed

| Tutorial | From | Good for | Know before you start |
|---|---|---|---|
| [Elements of AI](https://www.elementsofai.com/) | University of Helsinki and MinnaLearn | What AI is, and what it can and cannot do | Part 1 needs no math or programming. Part 2 suggests basic Python |
| [Introduction to Generative AI](https://www.skills.google/course_templates/536) | Google | A 45-minute overview | Listed as no charge by a course guide. We could not confirm the price on Google's page |
| [AI Fluency for Students](https://anthropic.skilljar.com/ai-fluency-for-students) | Anthropic | Using AI responsibly for study and career planning | [Free](https://academy.claude.com/). Examples use Anthropic's Claude |

## How LLMs Work

| Tutorial | From | Good for | Know before you start |
|---|---|---|---|
| [Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | Google | Machine learning basics, with a module on LLMs | About 15 hours in total. Modules can be taken alone |
| [LLM Course](https://huggingface.co/learn/llm-course/chapter1/1) | Hugging Face | Working with open models | Needs good Python. About 6 to 8 hours per chapter. No certificate at present |
| [Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html) | Andrej Karpathy | Building a small GPT from nothing, on video | Needs solid Python and some calculus. Long and demanding |

## Prompt and Context Engineering

| Tutorial | From | Good for | Know before you start |
|---|---|---|---|
| [Our own lesson and lab](prompt-and-context/README.md) | This course | Beginners. Compares four setups on a free model | Needs Ollama |
| [Prompt Engineering Guide](https://www.promptingguide.ai/) | DAIR.AI | Techniques with examples, and a section on [context engineering](https://www.promptingguide.ai/guides/context-engineering-guide) | The guide is free to read. The site also sells paid courses |
| [Prompt design strategies](https://ai.google.dev/gemini-api/docs/prompting-strategies) | Google | Clear, short advice with examples | Examples use Gemini |
| [Effective context engineering for AI agents](https://anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Anthropic | Why more context is not always better | An article, for students who have finished Lesson 4 |

## Building Agents

| Tutorial | From | Good for | Know before you start |
|---|---|---|---|
| [Agents Course](https://huggingface.co/learn/agents-course/unit0/introduction) | Hugging Face | The best general starting point here. Ends with a tested project | Needs basic Python and a free account. About 3 to 4 hours a week. Certificates are free |
| [AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) | Microsoft | Short written lessons, most with video | Lessons are free, but the cloud examples need an Azure subscription, which can cost money |
| [Generative AI for Beginners](https://github.com/microsoft/generative-ai-for-beginners) | Microsoft | 21 lessons on building AI apps | Lessons are free. Some model services charge, but the course also supports a local option |
| [Introduction to LangGraph](https://academy.langchain.com/courses/intro-to-langgraph) | LangChain | A widely used agent framework | About 6 hours. Take it after you understand the basic loop |
| [AI Agents in LangGraph](https://www.deeplearning.ai/short-courses/ai-agents-in-langgraph/) | DeepLearning.AI | Building an agent by hand, then with a framework | Intermediate Python. Free for a limited time. Certificates need a paid plan |
| [OpenAI Academy](https://academy.openai.com/) | OpenAI | Self-paced courses, including one on agents and workflows | [Free](https://help.openai.com/en/articles/20001270-openai-academy-courses), but needs a ChatGPT account. Examples use OpenAI products |
| [Introduction to Model Context Protocol](https://anthropic.skilljar.com/introduction-to-model-context-protocol) | Anthropic | Connecting tools to models with MCP, in Python | Free. For students who have already built an agent |

## Security Practice

| Tutorial | From | Good for | Know before you start |
|---|---|---|---|
| [Agent Breaker](https://play.lakera.ai/agent-breaker) | Lakera | A game about tricking AI apps. It replaced the older Gandalf game | Reported to be free without an account. Try it yourself before class |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) | OWASP | The common list of security risks | Reading, not a course |

## For Teachers

| Resource | From | Good for |
|---|---|---|
| [Teaching AI Fluency](https://anthropic.skilljar.com/teaching-ai-fluency) | Anthropic | Teaching and assessing AI skills in a class |
| [AI Fluency for Educators](https://anthropic.skilljar.com/ai-fluency-for-educators) | Anthropic | Using AI in your own teaching |

## Good to Know

- **Many of these come from companies that sell AI.** They are useful, but they feature their own products. Mix providers.
- **Learn the loop before a framework.** Frameworks change often, while the ideas in the [lessons](lessons.md) last longer.
- **A finished project says more than a stack of certificates.** Course badges show that you completed something, not that you are professionally qualified.
- **Set a spending limit** before you enter a payment card or use a paid API.
- **Check age rules** for every site that needs an account.
