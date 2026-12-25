# Career Guide: What to Expect

Checked on **2026-12-25**. The numbers are for the United States unless stated. They describe the market, not any one person's chances. Pay and demand differ widely by place and experience.

## In Short

- Demand for AI skills is growing quickly, but from a small base.
- Beginner jobs in software and AI are competitive. A short course alone is unlikely to get you one.
- Most people will use AI inside another job, such as health, finance, teaching, design, or law. Knowing a field well is an advantage.
- Showing work you built, tested, and can explain helps more than a list of tools.

## What the Data Says

**Encouraging**
- Job postings that mention agentic AI skills rose from 0.06% to 0.23% of US postings between 2024 and 2025, or about 90,000 postings ([Lightcast](https://lightcast.io/resources/research/stanford-ai-index-2026)). That is fast growth, but still a small share.
- In spring 2026, employers said that more than a third of their entry-level jobs require AI skills, nearly triple the share in fall 2025 ([NACE](https://naceweb.org/job-market/trends-and-predictions/demand-for-ai-skills-in-entry-level-jobs-nearly-triples-since-fall-2025)). The survey had 185 respondents.
- Only 11% of those employers were discussing replacing some positions with AI.

**Harder**
- US entry-level postings fell 7.5% in the year to May 2026, while senior postings rose 14.7% ([Indeed](https://hiringlab.indeed.com/2026/07/23/the-labor-market-is-tilting-toward-seniority/)). In software development, only 4.5% of postings in early 2026 were entry-level.
- Employment of workers aged 22 to 25 in the jobs most exposed to AI was about 19% lower in June 2026 than if it had kept pace with less exposed jobs ([Stanford](https://digitaleconomy.stanford.edu/news/canariesaug26)).

**Experts disagree about the cause.** The Stanford authors say that their result does not prove AI caused the gap. Economists at the [New York Fed](https://libertystreeteconomics.newyorkfed.org/2026/05/do-job-postings-show-early-labor-market-effects-of-ai/) concluded that AI may contribute, but is not the main reason hiring slowed.

## Official Outlook

From the US Bureau of Labor Statistics. Median pay means that half earn more and half earn less, at all levels of experience. Beginners usually earn less.

| Job | Projected growth, 2025 to 2035 | Openings a year | Median pay, May 2025 |
|---|---|---|---|
| [Data scientist](https://www.bls.gov/ooh/math/data-scientists.htm) | 35% | 24,800 | $120,230 |
| [Information security analyst](https://www.bls.gov/ooh/computer-and-information-technology/information-security-analysts.htm) | 21% | 14,100 | $129,180 |
| [Software developer, tester, or quality analyst](https://www.bls.gov/ooh/computer-and-information-technology/software-developers.htm) | 10% | 106,100 | $134,040 |

All three usually ask for a bachelor's degree. These are long-term projections, and they can be wrong. The Bureau does not list "AI agent engineer" as a separate job in the pages we checked.

## Roles to Know

Titles vary between companies, so read the duties, not only the title. The last column is our judgment.

| Role | What they do | Realistic for a beginner? |
|---|---|---|
| **AI or agent engineer** | Builds applications around models: tools, data, limits, tests | Sometimes, with strong projects. Often asks for software experience |
| **Software developer** | Builds software, increasingly with AI tools | Yes, but competitive. A common way in |
| **Data analyst** | Answers questions with data | Yes. Learn SQL, spreadsheets, and statistics |
| **Quality or evaluation analyst** | Tests whether software and AI work correctly | Yes, and good practice in judgment |
| **Security analyst** | Protects systems, including AI ones | Often after some IT experience |
| **Machine learning engineer or researcher** | Trains and improves models | Usually needs advanced study or experience |
| **AI governance or compliance** | Checks that AI use is legal and fair | Often after work in law, risk, or audit |
| **Specialist who uses AI well** | A nurse, teacher, accountant, or designer who improves work with AI | Yes. The widest choice of jobs |

## What Employers Ask For

One study of more than 1,000 "AI engineer" postings in five cities in the US and Europe found these most often ([AI Shipping](https://aishippingblog.com/p/what-1000-job-descriptions-reveal), March 2026):

| Skill | Share of postings |
|---|---|
| Python | 83% |
| Amazon's cloud (AWS) | 40% |
| Answering from documents (RAG) | 36% |
| Docker | 31% |
| Prompt writing | 29% |
| Agents, by name | 14% |

General software skills lead the list. Prompt writing helps, but it is one skill among many, not a job plan by itself.

NACE also reports that employers want critical thinking, judgment, and the ability to [review AI output](https://naceweb.org/job-market/trends-and-predictions/the-impact-of-ai-on-the-early-career-labor-market).

## Build Evidence

Aim for two or three finished projects rather than ten started ones. For each, show:

1. The problem, and who had it
2. A short demo, and code that someone else can run
3. **Your test cases and results, including what fails.** Few beginners show this
4. The limits you set, and why
5. What you would change next

Ideas: an assistant that answers from a club's documents and names its sources, an agent that sorts messages but never sends without approval, or a comparison of two models on 30 real questions.

Never use real private data or an employer's information in a public project.

## A Realistic Path

This is a suggestion, and the times vary a lot between people.

Solid arrows show the usual order. Dotted arrows show things that help or that may come later. A job is not guaranteed at any stage.

```mermaid
flowchart TD
    S1["<b>First 3 months</b><br/>Python basics, this course,<br/>one free tutorial"]
    S2["<b>3 to 6 months</b><br/>SQL, Git, testing,<br/>first complete project"]
    S3["<b>6 to 12 months</b><br/>Second project for a real user,<br/>basic cloud skills, feedback"]
    ALONG["<b>Alongside</b><br/>Internships, volunteering,<br/>a subject you know well"]

    S1 --> S2 --> S3
    ALONG -.-> S2
    ALONG -.-> S3

    S3 --> R1["<b>Use AI in your field</b><br/>Health, teaching, finance,<br/>design, and others"]
    S3 --> R2["<b>Common first jobs</b><br/>Developer, data analyst,<br/>testing, IT support"]

    R1 -.-> L["<b>Later, with experience</b><br/>AI or agent engineer, security,<br/>machine learning, AI governance"]
    R2 -.-> L

    classDef stage fill:#16213e,stroke:#2e86c1,color:#fff
    classDef side fill:#533483,stroke:#533483,color:#fff
    classDef job fill:#1e7e45,stroke:#1e7e45,color:#fff
    class S1,S2,S3 stage
    class ALONG side
    class R1,R2,L job
```

| Stage | Focus |
|---|---|
| **First 3 months** | Python basics, this course, and one free tutorial |
| **3 to 6 months** | SQL, Git, testing, and one complete project |
| **6 to 12 months** | A second project for a real user, basic cloud skills, and feedback from working developers |
| **Alongside** | Internships, campus or volunteer work, open-source contributions, and a subject you know well |

Apply for related jobs too, such as support, testing, data, or IT. Many people move into AI work from there.

## Be Careful Of

- **Promises of a job or a high salary** after a short course
- **Expensive certificates** before you have tried the [free tutorials](free-tutorials.md)
- **Job offers that ask you to pay,** or that ask for bank details early. These are common signs of a scam
- **Posts about unusual salaries.** They rarely describe a typical beginner
- **Claiming skills you do not have.** Interviewers will ask you to explain your work

## Questions to Discuss

1. Which tasks in a job you like could AI do? Which still need a person, and why?
2. What do you know well that most programmers do not?
3. What would you show an employer in five minutes?

A school career adviser can help you apply this to your own situation and country.
