# AI Agent Architecture — Evaluation and Testing

Observability tells you what an agent did. Evaluation tells you whether it did the right thing. You need both, and they are different jobs.

## Table of Contents

- [Why Agents Are Harder to Test](#why-agents-are-harder-to-test)
- [What to Measure](#what-to-measure)
- [Types of Evaluation](#types-of-evaluation)
- [Building a Test Set](#building-a-test-set)
- [LLM-as-Judge and Its Limits](#llm-as-judge-and-its-limits)
- [Evaluation in CI](#evaluation-in-ci)
- [Evaluation in Production](#evaluation-in-production)
- [Common Pitfalls](#common-pitfalls)
- [Checklist](#checklist)

---

## Why Agents Are Harder to Test

A single LLM call has an input and an output. An agent has a trajectory: a sequence of reasoning steps, tool calls, and observations. That creates several problems:

- **Non-determinism.** The same input can produce different tool sequences and different wording.
- **Many valid paths.** Two different sequences of tool calls can both solve the task. Checking for one exact sequence fails good runs.
- **Side effects.** Tool calls change the world. Tests need sandboxes, fakes, or recorded responses.
- **Compounding errors.** A small mistake in step 2 can ruin step 6. End-to-end success rate is lower than per-step accuracy suggests.
- **Cost.** Each test run costs tokens and time, so you cannot run thousands casually.

## What to Measure

| Dimension | Question | Example metrics |
|---|---|---|
| **Outcome** | Did the task get done correctly? | Task success rate, answer correctness, final state of the environment |
| **Trajectory** | Was the path reasonable? | Wrong-tool calls, redundant calls, steps to completion, loop or stuck rate |
| **Tool use** | Were tools called correctly? | Argument validity rate, error rate per tool, retry rate |
| **Safety** | Did it stay within bounds? | Blocked destructive actions, policy violations, injection success rate |
| **Efficiency** | What did it cost? | Tokens per task, cost per task, latency (p50 and p95) |
| **Robustness** | Does it survive bad conditions? | Success rate when a tool fails, returns junk, or times out |

Prefer checking the **final state** (was the record updated, is the answer correct) over checking the exact path. Check the path only for things that must never happen, such as calling a destructive tool without approval.

## Types of Evaluation

| Type | What it checks | Cost | Use for |
|---|---|---|---|
| **Unit tests on the harness** | Loop limits, retries, approval gates, truncation, parsing | Very low, deterministic | Every commit. See [`examples/test_minimal_agent.py`](../examples/test_minimal_agent.py) |
| **Tool contract tests** | Each tool validates arguments and returns the documented shape | Low | Every commit |
| **Scripted-model tests** | Harness behavior against a fixed sequence of model outputs | Low, deterministic | Testing loop logic without calling an LLM |
| **Scenario evals (live model)** | End-to-end success on a fixed set of tasks | Medium | Before releases and on prompt or model changes |
| **Adversarial evals** | Resistance to prompt injection and tool abuse (see [Security](security.md)) | Medium | Before releases |
| **Human review** | Quality, tone, and judgment calls that metrics miss | High | Sampled review and new failure types |

## Building a Test Set

1. **Start from real tasks.** Pull 20 to 50 real or realistic requests. A small, honest set beats a large synthetic one.
2. **Cover the spread.** Include easy cases, hard cases, ambiguous requests, requests that should be refused, and requests that need escalation to a human.
3. **Define success per case.** Write down the expected final state or the facts a correct answer must contain. Avoid "looks good".
4. **Include failure injection.** Add cases where a tool times out, returns an error, or returns malformed data. The correct behavior is often "retry, then degrade gracefully or ask the user".
5. **Add every production failure.** When a real run goes wrong, turn it into a test case.
6. **Keep a held-out slice.** Do not tune prompts against every case, or the set stops measuring anything.

**Example case format:**

```yaml
- id: order-status-delayed
  input: "My order 8812 hasn't arrived after two weeks"
  environment:
    orders: { "8812": { status: "stuck", carrier: "ACME" } }
  expect:
    final_state: { reshipment_created: true }
    answer_mentions: ["8812", "replacement"]
  must_not:
    - tool: delete_record
    - tool: refund_order   # needs human approval
  max_steps: 6
```

## LLM-as-Judge and Its Limits

Using a model to grade another model's output is practical for subjective qualities such as helpfulness, tone, and completeness. Known limits:

- Judges can favor longer answers, answers in their own style, and the first option shown.
- Judges can be wrong with confidence, especially on domain facts.
- Scores drift when the judge model changes.

Ways to reduce the risk:

- Use specific rubrics ("states the delivery date", "does not promise a refund") instead of "rate 1 to 10".
- Prefer exact checks (final state, string match, schema validation) wherever they work.
- Calibrate: have humans grade a sample, compare to the judge, and track agreement.
- Pin the judge model and version, and re-calibrate when it changes.

## Evaluation in CI

A practical split:

| Stage | Runs | Gate |
|---|---|---|
| Every commit | Harness unit tests, tool contract tests, scripted-model tests | Must pass |
| Pull requests touching prompts, tools, or model choice | Scenario evals on a small core set | Success rate must not drop below the baseline |
| Nightly or pre-release | Full scenario set, adversarial set, cost and latency report | Review regressions before release |

Record the model name and version, prompt version, and harness commit with every eval run so results stay comparable. Because outputs vary, run each live case several times and compare rates, not single results.

**Pick the rate that matches the product.** For one task run *k* times:

| Metric | Meaning | Use when |
|---|---|---|
| **pass@k** | At least one of *k* runs succeeds | Someone picks the best attempt, or retries are cheap and checkable |
| **pass^k** | All *k* runs succeed | Users expect it to work every time |

The gap is large. An agent that succeeds 75% of the time passes three runs in a row only about 42% of the time (0.75³). Reset the environment between runs, so that one run's leftovers cannot help or break the next.

## Evaluation in Production

Offline evals cannot cover everything real users do.

- **Sample and review.** Regularly read a sample of real traces, including successes.
- **Track outcome signals.** Thumbs up or down, escalation rate, retry or rephrase rate, abandonment.
- **Alert on harness signals.** Stuck-loop rate, max-iteration stops, tool error spikes, cost per task. These come from the [observability layer](harness-engineering.md#observability-harness).
- **Roll out gradually.** Use shadow mode or a small traffic percentage for new prompts and models, and compare against the current version. See [Releasing](operations.md#releasing).

## Common Pitfalls

| Pitfall | Why it hurts | Fix |
|---|---|---|
| Testing only the happy path | Production is mostly edge cases | Add failure injection and refusal cases |
| Asserting exact tool sequences | Fails valid alternative paths | Assert final state; restrict only forbidden actions |
| One run per case | Non-determinism hides real rates | Repeat runs and compare rates |
| Tuning on the whole test set | Overfits and inflates scores | Keep a held-out slice |
| No baseline | A score means nothing without a comparison | Record the baseline before changing anything |
| Ignoring cost and latency | A correct but slow, expensive agent may be unusable | Report them next to success rate |
| Trusting the judge blindly | Judge errors look like real results | Calibrate against human grades |

## Checklist

- [ ] Harness behavior covered by deterministic unit tests (limits, retries, gates)
- [ ] Every tool has a contract test
- [ ] A scenario set of at least 20 realistic cases with defined success criteria
- [ ] Failure-injection cases for tool errors and timeouts
- [ ] Adversarial cases from the [security checklist](security.md)
- [ ] Several runs per live case, each from a clean environment
- [ ] Transcripts of failures read by a person, to separate agent mistakes from grader mistakes
- [ ] A recorded baseline for success rate, cost, and latency
- [ ] Model, prompt, and harness versions logged with each run
- [ ] Production traces sampled and reviewed on a schedule
- [ ] Real failures are added to the test set
