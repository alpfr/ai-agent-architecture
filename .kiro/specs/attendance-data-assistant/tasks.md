# Implementation Plan: Attendance Data Assistant

## Overview

Implementation is in Python inside the dashboard repository at `/Users/alpfr/Downloads/scripts/jhb-attendance-dashboard`. Build the pure components first (settings, tools, resolvers, safety, grounding, trace), then the agent loop, then the route and page, then evaluation and docs. Property tests use Hypothesis with at least 100 examples each and a tag comment `# Feature: attendance-data-assistant, Property N: <title>`. All tests run offline with `ScriptedModelClient`.

## Tasks

- [ ] 1. Scaffold the assistant package
  - [ ] 1.1 Create `app/assistant/` with `settings.py` and an empty module for each file in the design layout
    - Parse the `ASSISTANT_*` environment variables with the documented defaults, with `ASSISTANT_ENABLED` defaulting to false
    - Add `google-genai` to `requirements.txt` and `hypothesis` to `requirements-dev.txt`
    - Create `tests/assistant/` with a `conftest.py` providing a `FileStore` fixture loaded from `seed/counts.csv` and a counting store wrapper
    - _Requirements: 10.2, 10.5_

- [ ] 2. Model layer
  - [ ] 2.1 Implement `model.py`
    - Define `Message`, `ToolSpec`, `ModelReply` and the `ModelClient` protocol
    - Implement `ScriptedModelClient` that replays a list of replies and records every call
    - Implement `VertexModelClient` using the Google Gen AI SDK with Application Default Credentials and no API key
    - _Requirements: 10.3, 10.5_

- [ ] 3. Query tools
  - [ ] 3.1 Implement `tools.py`
    - Implement `list_counts`, `summarize`, `weekly_series` and `compare_ranges` as pure functions over rows
    - Skip dates with no document, treat 0 as a taken count, sum channels per date when no channel filter is given, and strip `by` and `at`
    - Implement `ToolRegistry` with schema validation, group and channel key checks and date checks, returning a `ToolError` without running the tool when validation fails
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.7_
  - [ ]* 3.2 Write property tests for the tools
    - **Property 5: Tool gate**
    - **Property 6: Tool outputs hide the author fields**
    - **Property 7: Aggregates match a reference model**
    - **Validates: Requirements 4.3, 4.4, 4.5, 4.7**

- [ ] 4. Perceive and memory
  - [ ] 4.1 Implement `perceive.py`
    - `NameResolver` maps display names, case and whitespace variants to keys from `config.json`, and returns the valid names for an unknown name
    - `PeriodResolver` resolves last week, last month, this month, quarters and year to date from an explicit reference date
    - _Requirements: 2.2, 2.3, 2.5_
  - [ ] 4.2 Implement `memory.py`
    - `SessionMemory` keeps the last 5 entries per `(email, session_id)`, expires idle sessions after 30 minutes, and persists nothing
    - Implement the slot merge that keeps explicit slots and fills missing ones from the latest entry
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_
  - [ ]* 4.3 Write property tests for the resolvers
    - **Property 3: Name resolution**
    - **Property 4: Relative period resolution**
    - **Validates: Requirements 2.2, 2.3, 2.5**
  - [ ]* 4.4 Write property tests for memory
    - **Property 17: Memory window**
    - **Property 18: Slot filling**
    - **Property 19: Memory isolation**
    - **Validates: Requirements 8.1, 8.2, 8.5**

- [ ] 5. Safety layer
  - [ ] 5.1 Implement `InputFilter` and `OutputFilter` in `safety.py`
    - Length check, injection phrase and pattern check, and attendance topic check
    - The output filter removes the system prompt text and configured secret values
    - _Requirements: 1.4, 7.1, 7.2, 7.4_
  - [ ] 5.2 Implement `RateLimiter` in `safety.py`
    - Per-user sliding window, default 20 per hour, with an injectable clock
    - _Requirements: 7.6_
  - [ ]* 5.3 Write the property test for the rate limiter
    - **Property 16: Per-user rate limit**
    - **Validates: Requirements 7.6**

- [ ] 6. Grounding
  - [ ] 6.1 Implement `grounding.py`
    - Extract and normalize numbers from text and from tool results
    - `GroundingChecker` flags a draft that contains a figure absent from the tool results
    - Build the raw-figures fallback answer from tool results
    - _Requirements: 6.1, 6.2, 6.3_

- [ ] 7. Trace and metrics
  - [ ] 7.1 Implement `trace.py`
    - `Trace` dataclass, `TraceWriter` emitting one JSON line per question to stdout, and a scrubber for configured secret values
    - Record latency, tokens, tool calls, iterations and outcome as fields
    - _Requirements: 9.1, 9.2, 9.4, 9.5_
  - [ ]* 7.2 Write the property test for traces
    - **Property 20: Trace completeness and round trip**
    - **Validates: Requirements 9.1, 9.2**

- [ ] 8. Agent loop
  - [ ] 8.1 Implement `loop.py`
    - Build the system prompt with the data-as-data rule, and send tool results in the tool role inside delimiters
    - Run Perceive, Reason, Plan, Act, Observe and Respond with the iteration limit, token and time budget, one re-plan, repeat detection, and retry with backoff using an injectable sleep
    - Return the direct answer for single-call questions, a clarifying question when no group is known, the unknown-name message, and the no-data message
    - Run the grounding check, allow one revision, then fall back to raw figures
    - Build `sources` from executed tool calls and write the plan into the Trace
    - _Requirements: 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 4.6, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 6.4, 6.5, 6.6, 7.3_
  - [ ]* 8.2 Write property tests for loop limits
    - **Property 8: At most one store read per question**
    - **Property 9: Bounded loop and single re-plan**
    - **Property 10: Repeated calls are not re-executed**
    - **Property 11: Bounded retries**
    - **Validates: Requirements 3.3, 4.6, 5.2, 5.3, 5.4, 5.5**
  - [ ]* 8.3 Write property tests for answers
    - **Property 12: Answers are grounded**
    - **Property 13: Sources reflect the calls made**
    - **Validates: Requirements 6.1, 6.2, 6.3, 6.4**

- [ ] 9. Checkpoint: pure components and loop
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 10. Route and page
  - [ ] 10.1 Implement `routes.py` and mount it in `app/main.py`
    - Add `POST /api/assistant/ask` and `GET /api/assistant/status`, reusing `current_user` and `all_counts()`
    - Return 422, 429 and 503 with a `trace_id`, honor the kill switch, and mount only when `ASSISTANT_ENABLED` is true
    - Leave `/api/counts`, `/api/config` and `/api/me` unchanged
    - _Requirements: 1.2, 1.4, 1.5, 5.6, 7.5, 7.6, 7.7, 9.3, 10.1, 10.4_
  - [ ] 10.2 Add the Assistant panel to `app/static/index.html`, `app.js` and `app.css`
    - Text input, submit control, answer area written with `textContent`, source list, and hide the panel when `/api/assistant/status` reports disabled
    - Generate a `session_id` per page load
    - _Requirements: 1.1, 1.3, 7.7_
  - [ ]* 10.3 Write property tests through the route with `TestClient`
    - **Property 1: Question length gate**
    - **Property 2: Response envelope**
    - **Property 14: Flagged input never reaches the model**
    - **Property 15: Secrets never leave the system**
    - **Validates: Requirements 1.2, 1.4, 7.2, 7.4, 9.3, 9.5**
  - [ ] 10.4 Write example and integration tests
    - Panel present and written with `textContent`, clarifying question, single-call and multi-call flows, 503 with no fabricated answer, no-data message, kill switch, Viewer and Admin parity with no write capability, session discard, settings defaults, registry contains only read tools
    - Confirm the existing `tests/test_api.py` passes unchanged
    - _Requirements: 1.1, 1.3, 2.4, 3.1, 3.2, 3.4, 4.1, 4.2, 5.1, 5.6, 6.5, 6.6, 7.1, 7.3, 7.5, 7.7, 8.3, 8.4, 9.4, 10.2, 10.4_

- [ ] 11. Evaluation
  - [ ] 11.1 Create `evals/questions.jsonl` with at least 25 questions
    - Expected figures computed directly from `seed/counts.csv`
    - Include ambiguous, out-of-scope, injection and no-data questions
    - _Requirements: 11.1, 11.3_
  - [ ] 11.2 Implement `evals/run_eval.py`
    - Run each question through the loop with a real or scripted client, report the figure-match rate, and exit non-zero below a configured threshold
    - _Requirements: 11.2, 11.4_
  - [ ]* 11.3 Write smoke tests for the evaluation
    - Question count and category coverage, match-rate reporting and the non-zero exit, using a scripted client
    - _Requirements: 11.1, 11.2, 11.3, 11.4_

- [ ] 12. Deployment and documentation
  - [ ] 12.1 Update the dashboard docs
    - Add the Assistant to `docs/ARCHITECTURE.md` and a section in `docs/OPERATIONS.md` on enabling, configuring and disabling it, the in-memory limits across instances, and how to run the evaluation
    - _Requirements: 10.2, 10.6_
  - [ ] 12.2 Update the deployment scripts
    - Grant `roles/aiplatform.user` to the Cloud Run service account and enable the Vertex AI API in `scripts/00-setup.sh`
    - Pass the `ASSISTANT_*` variables in `scripts/01-deploy.sh` using the existing `^|^` delimiter
    - _Requirements: 10.1, 10.2, 10.3_

- [ ] 13. Final checkpoint
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster first version. The property tests are the main protection for the grounding and safety requirements, so skip them with care.
- Requirement 2.1 (model-driven extraction) and requirement 1.5 (IAP-only reachability) are checked by the evaluation harness and the deployment check list, not by automated tests.
- Check the current Gemini model id on Vertex AI before setting the `ASSISTANT_MODEL` default.

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["1.1"] },
    { "id": 1, "tasks": ["2.1", "3.1", "4.1", "4.2", "5.1", "5.2", "6.1", "7.1", "11.1"] },
    { "id": 2, "tasks": ["3.2", "4.3", "4.4", "5.3", "7.2", "8.1"] },
    { "id": 3, "tasks": ["8.2", "8.3", "10.1", "11.2"] },
    { "id": 4, "tasks": ["9", "10.2", "10.3", "11.3", "12.2"] },
    { "id": 5, "tasks": ["10.4", "12.1"] },
    { "id": 6, "tasks": ["13"] }
  ]
}
```
