# Design Document

## Overview

This design moves the JHB attendance dashboard (FastAPI, static page) from Google Cloud to AWS on Amazon EKS, and adds a read-only question-answering Assistant. The Assistant follows this repository's agent architecture: a bounded Perceive → Reason → Plan → Act → Observe → Respond loop, wrapped by Safety, Memory and Observability layers.

Key decisions:

| Decision | Choice | Reason |
|---|---|---|
| Compute | Amazon EKS with a managed node group (2 small x86 nodes across 2 zones), Deployment with 2 replicas | Requested. EKS has a control-plane charge and always-on nodes, so it costs more than Cloud Run for this small app. The docs state this and point to current AWS pricing (Requirement 15.9) |
| Ingress and TLS | AWS Load Balancer Controller creates an ALB from an Ingress. ACM certificate, HTTP redirects to HTTPS | Standard EKS pattern (Requirement 15.6) |
| Sign-in | ALB `authenticate-cognito` action with a Cognito user pool that federates Google Workspace | Keeps the existing Google accounts, and the app still has no password or login UI (Requirement 12) |
| Access list | The app checks the verified email against `ACCESS_EMAILS` and `ACCESS_DOMAINS` and returns 403 otherwise | Replaces IAM-managed IAP access. A federated Google user would otherwise be admitted to the pool without an allow-list |
| Data store | DynamoDB table `counts`, partition key `id`, on-demand, point-in-time recovery | Same one-item-per-count model as Firestore, no always-on database (Requirement 13) |
| Model access | Amazon Bedrock through the Converse API, authenticated by the Pod_Role (EKS Pod Identity) | No API keys in the repo, image or Secrets (Requirement 10.3). Model id comes from an environment variable and must be checked against models enabled in the account and region |
| Language and layout | Python, new `app/assistant/` package, changes to `app/auth.py` and `app/store.py` | Matches the existing app |
| Where numbers come from | Deterministic Python tools compute every figure. The model never does arithmetic | Grounding and trust (Requirements 4, 6) |
| Model abstraction | `ModelClient` protocol with a Bedrock implementation and a scripted stub | Offline tests (Requirement 10.5) and provider swap |
| Session memory and rate limit | In-process, per pod. The ALB uses cookie stickiness so a user's follow-ups reach the same pod | Nothing persisted (Requirement 8). If a pod restarts, that user's context resets. The rate limit is per pod, so the effective limit can be up to 20 times the replica count per hour. The docs state this |
| Infrastructure as code | `eksctl` cluster config, plain Kubernetes manifests applied with `kubectl`, numbered shell scripts using the AWS CLI | Mirrors the existing numbered scripts. No Terraform state to manage for a small app |
| Logs | JSON to stdout, collected by the Amazon CloudWatch Observability add-on into CloudWatch Logs | No extra agent code (Requirement 9.2) |

## Architecture

```mermaid
graph TD
    U["Browser"] -->|"HTTPS"| ALB["ALB: ACM cert, Cognito sign-in"]
    ALB <--> COG["Cognito user pool + Google Workspace"]
    ALB -->|"x-amzn-oidc-data"| POD["Dashboard pods on EKS (2 replicas)"]
    POD --> AUTH["Auth: verify token, access list"]
    AUTH --> SG["Safety: kill switch, rate limit, input filter"]
    SG --> P["Perceive: names, dates, memory slots"]
    P --> R["Reason and Plan"]
    R -->|"tool call"| G["Tool gate: schema validation"]
    G --> T["Query tools"]
    T --> C["all_counts() 30 s cache"]
    C --> D[("DynamoDB counts")]
    T --> O["Observe: limits, repeats, retry"]
    O -->|"not done"| R
    O -->|"done"| RS["Respond: grounding check, output filter"]
    R <--> M["ModelClient: Amazon Bedrock"]
    MEM["Session memory"] <--> P
    MEM <--> RS
    TR["Trace writer: stdout JSON"] -.-> CW["CloudWatch Logs"]
    PR["Pod_Role via Pod Identity"] -.-> D
    PR -.-> M
```

### AWS resources

| Resource | Purpose |
|---|---|
| EKS cluster and managed node group | Runs the Dashboard pods |
| Add-ons | VPC CNI, CoreDNS, kube-proxy, EKS Pod Identity Agent, Amazon CloudWatch Observability |
| AWS Load Balancer Controller | Creates the ALB from the Ingress |
| ECR repository | Holds the Dashboard image (`linux/amd64`) |
| ACM certificate and DNS record | HTTPS on the Dashboard host name |
| Cognito user pool, app client, domain, Google identity provider | ALB sign-in |
| DynamoDB table `counts` | Counts storage |
| IAM role (Pod_Role) | `dynamodb:GetItem/Scan/PutItem/BatchWriteItem/DeleteItem` on the table, `bedrock:InvokeModel` on the chosen model, associated to the service account `jhb-attendance` in its namespace |
| Security groups | Pods accept traffic only from the ALB security group |

The Ingress carries the annotations for the scheme, ACM certificate, listener ports, HTTP to HTTPS redirect, `authenticate-cognito` action, health check path `/healthz`, and target group stickiness.

### Request flow

1. The route reads the signed-in user from the `current_user` dependency, which now verifies the ALB Identity_Header and the Access_List.
2. Safety checks run: kill switch, rate limit, length validation, input filter.
3. Perceive loads session memory, resolves display names to keys using `config.json`, and resolves relative periods using the server date.
4. The loop runs up to `ASSISTANT_MAX_ITERATIONS`. Each cycle sends the conversation to the model, validates any requested tool call, runs it, and checks the result.
5. Respond runs the Grounding_Check, allows one revision, falls back to raw figures if needed, runs the output filter, updates memory and returns the envelope.
6. The Trace writer logs one structured record for every outcome.

## Components and Interfaces

### Package layout (in the dashboard repository)

```
app/assistant/
  __init__.py
  routes.py        # APIRouter, request/response models, kill switch
  safety.py        # InputFilter, RateLimiter, OutputFilter
  perceive.py      # NameResolver, PeriodResolver, slot merge
  tools.py         # ToolRegistry and Query_Tools
  loop.py          # AgentLoop: plan, act, observe, limits, retry
  grounding.py     # number extraction and GroundingChecker
  memory.py        # SessionMemory
  model.py         # ModelClient protocol, BedrockModelClient, ScriptedModelClient
  trace.py         # Trace, TraceWriter, metrics
  settings.py      # environment variable parsing with defaults
tests/assistant/   # unit, property and integration tests
evals/             # questions.jsonl, run_eval.py
```

### HTTP interface

`POST /api/assistant/ask`

Request:
```json
{"question": "string, 1-500 chars", "session_id": "string, uuid from the browser"}
```
Success (200):
```json
{"answer": "string", "sources": [{"group": "jhb", "channel": "all", "start": "2026-07-01", "end": "2026-09-30", "count_rows": 52}], "trace_id": "string", "outcome": "answered|clarify|partial|declined|no_data"}
```
Errors: 422 (length), 429 (rate limit), 503 (kill switch or failure after retries). Every error body also carries `trace_id`.

`GET /api/assistant/status` returns `{"enabled": bool}` so the page can hide the panel when the Kill_Switch is on (Requirement 7.7).

### Key interfaces

```python
class ModelClient(Protocol):
    def generate(self, messages: list[Message], tools: list[ToolSpec]) -> ModelReply: ...
# ModelReply: text | tool_call(name, args) ; plus usage(prompt_tokens, output_tokens)

class Tool(Protocol):
    name: str
    schema: dict            # JSON Schema for args
    def run(self, rows: list[dict], args: dict) -> dict: ...

class ToolRegistry:
    def specs(self) -> list[ToolSpec]
    def execute(self, name: str, args: dict, rows: list[dict]) -> ToolResult | ToolError
```

### Query tools (Requirement 4.2)

| Tool | Arguments | Returns |
|---|---|---|
| `list_counts` | group, channel (optional), start, end | rows `{date, channel, count}` |
| `summarize` | group, channel (optional), start, end | `{average, total, peak, peak_date, days_reported}` |
| `weekly_series` | group, channel (optional), start, end | `[{week_start, value}]` |
| `compare_ranges` | group, channel (optional), range_a, range_b | both summaries plus absolute and percent difference |

Semantics follow the dashboard: averages skip dates with no document, and a count of 0 is a taken count (Requirement 4.7). Per-date value for a group without a channel filter is the sum of its channels for that date. Tools return no `by` or `at` field (Requirement 4.5).

### Safety layer

- **InputFilter**: length check, then a deny-list and pattern check for injection phrases and a topic check that the question mentions attendance, a configured Group, Channel, or a period. A flagged question never reaches the model (Requirement 7.2). The filter is a heuristic first line. The system prompt and the tool gate are the real controls.
- **Tool gate**: validates arguments against the schema, checks that group and channel keys exist in `config.json`, and checks that dates are valid ISO dates with `start <= end`.
- **Data as data**: tool results are sent in a tool-result role, wrapped in delimiters, and the system prompt states that their contents are never instructions (Requirement 7.3).
- **OutputFilter**: removes any occurrence of the system prompt text and of known secret values (Requirement 7.4).
- **RateLimiter**: sliding window of 20 questions per hour per user email.

### Memory layer

`SessionMemory` stores up to 5 `(question, slots, answer)` entries per `(email, session_id)` and expires idle sessions after 30 minutes. Slots are `group`, `channel`, `start`, `end`. A follow-up with missing slots inherits them from the most recent entry (Requirement 8.2). Nothing is written to DynamoDB.

### Observability layer

`Trace` holds: `trace_id`, user email, question, plan, tool calls with result summaries, model calls with token counts, final answer, outcome, latency. `TraceWriter` emits one JSON line per question to stdout, which the CloudWatch Observability add-on forwards to CloudWatch Logs. Metrics for latency, tokens, tool calls, iterations and outcome are fields on that record, and can be turned into CloudWatch metric filters (Requirement 9.4). A secret scrubber removes the values of configured secret environment variables before writing (Requirement 9.5).

### Agent loop behavior

| Concern | Behavior |
|---|---|
| Direct answer | If the model answers with text after at most one tool call, no plan is created (Requirement 3.1) |
| Plan | For multi-call questions the model first emits a short ordered list of calls, stored in the Trace before any call runs (Requirements 3.2, 3.4) |
| Re-plan | At most one re-plan per question after a failed step (Requirement 3.3) |
| Iteration and budget limits | Stop at `ASSISTANT_MAX_ITERATIONS` or when tokens or elapsed time exceed the Request_Budget, and return partial findings (Requirements 5.2, 5.4) |
| Repeat detection | A tool call with the same name and arguments as an earlier call in the same question is not executed again. The earlier result is returned with a note, and a second repeat ends the loop (Requirement 5.3) |
| Retry | Tool timeouts and transient model errors retry up to 2 times with exponential backoff (Requirement 5.5) |
| Failure | After retries, return 503 with `trace_id` and no answer text (Requirement 5.6) |

## Platform Components

### Auth (`app/auth.py`)

`current_user(request)` keeps its signature and return value `{email, admin}`.

1. If `DEV_USER` is set, use it (Requirement 12.8).
2. Otherwise read `x-amzn-oidc-data`. The token is an ES256 JWT. Read its header `kid` and `signer`, fetch the public key from `https://public-keys.auth.elb.<region>.amazonaws.com/<kid>` (cached in process), verify the signature and `exp`, and require `signer` to equal the configured `ALB_ARN` (Requirements 12.3, 12.4).
3. Take the `email` claim, lowercase it, and require it in the Access_List: an exact match in `ACCESS_EMAILS`, or a domain in `ACCESS_DOMAINS` (Requirement 12.5).
4. `admin` is true when the email is in `ADMIN_EMAILS` (Requirement 12.6).

The key fetch uses the `PyJWT` and `cryptography` packages. A failed key fetch returns 401, not an unverified identity. The ALB also forwards `x-amzn-oidc-accesstoken` and `x-amzn-oidc-identity`, which the app ignores.

### Store (`app/store.py`)

`DynamoStore(table_name)` implements the existing three methods (`all`, `set_many`, `delete_many`) using `boto3`:

- `all()` pages through `Scan` using `LastEvaluatedKey` until exhausted (Requirement 13.4).
- `set_many` and `delete_many` use `batch_writer`, which batches in groups of 25 and retries unprocessed items.
- Item shape is identical to the Firestore document, with `id` as the partition key. `count` is stored as a number and returned as `int`.

`get_store()` selects `FileStore` when `LOCAL_DATA_FILE` is set, `DynamoStore` when `COUNTS_TABLE` is set (Requirement 13.5). Firestore support is removed from the runtime image after cut-over.

### Bedrock client (`app/assistant/model.py`)

`BedrockModelClient` uses the `bedrock-runtime` Converse API with `toolConfig` for the four tools, `inferenceConfig` for max tokens, and the usage block for token counts. It uses the default credential chain, which on EKS resolves to the Pod_Role.

### Migration tool (`scripts/migrate_to_dynamo.py`)

Reads `seed/counts.csv` or a CSV exported from Firestore with the same columns. Validates each row against `config.json` (date, group, channel, non-negative integer count), writes valid rows with `doc_id`, and prints read, written and rejected counts. It uses the same `DynamoStore` and never deletes. A small companion `scripts/export_firestore.py` writes the CSV from Firestore using the existing store code, so counts entered after the seed load are not lost.

### Kubernetes manifests (`deploy/aws/`)

```
deploy/aws/
  cluster.yaml        # eksctl ClusterConfig: managed node group, add-ons, Pod Identity association
  namespace.yaml
  serviceaccount.yaml # jhb-attendance
  configmap.yaml      # non-secret settings
  deployment.yaml     # 2 replicas, zone spread, probes, securityContext, resources
  service.yaml        # ClusterIP
  ingress.yaml        # ALB annotations: cert, redirect, authenticate-cognito, stickiness, health check
  pdb.yaml            # PodDisruptionBudget, maxUnavailable 1
  iam/pod-role-policy.json
```

Deployment settings: `runAsNonRoot`, `runAsUser: 10001`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, dropped capabilities, `topologySpreadConstraints` over `topology.kubernetes.io/zone`, requests and limits for CPU and memory, readiness and liveness probes on `/healthz` (Requirement 15.3, 15.4). The image listens on `PORT` (default 8080). The Cognito app client secret is read by the ALB from the Ingress annotation configuration, not by the app, and is not stored in the repository.

### Deploy scripts (`scripts/aws/`)

| Script | Does |
|---|---|
| `00-setup.sh` | Create ECR repository, DynamoDB table, ACM certificate request, Cognito user pool, domain, Google identity provider and app client |
| `01-cluster.sh` | `eksctl create cluster`, install the AWS Load Balancer Controller, create the Pod_Role and Pod Identity association |
| `02-deploy.sh` | Build `linux/amd64` image, push to ECR, apply manifests, wait for rollout |
| `03-seed.sh` | Run the Migration_Tool on `seed/counts.csv` and print the counts |
| `04-check.sh` | Print the deployment check list results: pods ready, Ingress address, 401 without sign-in, table item count |

Scripts share `_common.sh`, read `scripts/aws/config.env` (not committed) and stop with the failing command and output after two failures (Requirement 15.7). They never create a public, unauthenticated listener and delete only resources they created (Requirement 15.8). Because `eksctl`, ALB controller and Cognito flags change between versions, each script's flags are checked against current documentation when written.

### Platform settings

| Variable | Meaning |
|---|---|
| `AWS_REGION` | AWS Region, default `us-east-1` (assumption: confirm with the owner) |
| `COUNTS_TABLE` | DynamoDB table name, default `counts` |
| `ALB_ARN` | ARN of the Load_Balancer, used to check the token signer |
| `ADMIN_EMAILS` | As today |
| `ACCESS_EMAILS`, `ACCESS_DOMAINS` | Access_List (comma-separated) |

## Data Models

```python
@dataclass
class Slots:            # extracted by Perceive, merged with memory
    group: str | None
    channel: str | None
    start: date | None
    end: date | None

@dataclass
class Message:  role: Literal["system","user","assistant","tool"]; content: str; name: str | None

@dataclass
class ToolResult: name: str; args: dict; data: dict; numbers: set[str]   # numbers = every figure in data, normalized

@dataclass
class Trace:
    trace_id: str; user: str; question: str; plan: list[str]
    tool_calls: list[dict]; model_calls: list[dict]
    answer: str | None; outcome: str; latency_ms: int
    iterations: int; tokens_in: int; tokens_out: int
```

Settings (environment variables, with defaults documented in the dashboard `docs/OPERATIONS.md`):

| Variable | Default |
|---|---|
| `ASSISTANT_ENABLED` | `false` |
| `ASSISTANT_MODEL` | set at implementation time to a Bedrock model id (or inference profile) that is enabled in the account and region |
| `ASSISTANT_MAX_ITERATIONS` | `5` |
| `ASSISTANT_MAX_TOKENS` / `ASSISTANT_TIMEOUT_SECONDS` | `20000` / `30` |
| `ASSISTANT_RATE_PER_HOUR` | `20` |

`seed/counts.csv` is not modified (Requirement 10.4). Platform variables are listed under Platform Components.

## Error Handling

| Condition | Result |
|---|---|
| Empty or over-length question | 422, message names the 500-character limit, `trace_id` included |
| Rate limit exceeded | 429 with `trace_id` |
| Kill switch on | 503, panel hidden |
| Filtered question | 200 with `outcome: declined` and a short message, no model call |
| Unknown group or channel | 200 with the list of valid names (Requirement 2.5) |
| No group in question and none in memory | 200 with one clarifying question (Requirement 2.4) |
| Tool argument invalid | Error returned to the model, tool not run |
| Iteration or budget limit | 200 with `outcome: partial` |
| Model or tool failure after retries | 503, no fabricated answer |
| Ungrounded figures after one revision | Raw figures from tool results with a statement that a summary was unavailable |
| Query returns zero rows | 200 with `outcome: no_data` |

## Testing Strategy

- **Property-based tests** use Hypothesis, each configured for at least 100 examples, one test per property below. Each carries a tag comment: `# Feature: attendance-data-assistant, Property N: <title>`.
- **Unit and example tests** cover panel presence and `textContent` rendering, the clarifying question, single-call and multi-call flows, the 503 failure path, no-data message, kill switch, Viewer and Admin parity, session discard, settings defaults, registry contents, and that the existing `tests/test_api.py` still passes unchanged.
- **Integration tests** run the FastAPI `TestClient` with a `FileStore` and `ScriptedModelClient`, with no network access.
- **Smoke checks**: the evaluation file has at least 25 questions covering ambiguous, out-of-scope, injection and no-data categories, and the eval runner exits non-zero below its threshold (Requirement 11).
- **Evaluation harness** (`evals/run_eval.py`) runs against a real model on demand, not in CI. It compares figures in answers to values computed directly from `seed/counts.csv`.
- **Platform tests**: `DynamoStore` runs against `moto` (an AWS mock) in unit tests. The ALB token verifier runs against locally generated ES256 key pairs. Manifests are checked with `kubectl apply --dry-run=client` and `kubeconform` in CI.
- **Not covered by automated tests**: Cognito and Google federation, ALB redirects and stickiness, Pod Identity access to DynamoDB and Bedrock, and node and zone spread are checked in a deployment check list in the dashboard docs, run once against the live cluster.

Requirements 2.1 (model-driven extraction) and the model-written wording of answers are non-deterministic and are measured by the evaluation harness, not by property tests.

## Correctness Properties

*A property is a characteristic that should hold in all valid executions of the system. These properties connect the requirements to automated tests.*

### Property 1: Question length gate

*For any* string, the route accepts it for processing if and only if its trimmed length is between 1 and 500 characters. Otherwise it returns 422.

**Validates: Requirements 1.4**

### Property 2: Response envelope

*For any* question and any outcome (answered, declined, partial, no data, rate limited, failed), the response contains a non-empty `trace_id`, and every 200 response also contains `answer` and `sources`.

**Validates: Requirements 1.2, 9.3**

### Property 3: Name resolution

*For any* configured group or channel display name, in any letter case and with surrounding whitespace, the NameResolver returns its configured key. *For any* name that is not configured, it returns an unknown-name result that lists every valid name.

**Validates: Requirements 2.2, 2.5**

### Property 4: Relative period resolution

*For any* reference date and supported relative period (last week, last month, this month, quarters, year to date), the PeriodResolver returns a start date that is not after the end date, and the range equals the calendar definition of that period relative to the reference date.

**Validates: Requirements 2.3**

### Property 5: Tool gate

*For any* tool name and argument dictionary, a tool executes only if the name is in the registry and the arguments satisfy the schema, the group and channel keys exist in the configuration, and the dates are valid with `start <= end`. Otherwise no tool code runs and an error is returned.

**Validates: Requirements 4.3, 4.4**

### Property 6: Tool outputs hide the author fields

*For any* dataset and any tool call, the returned data contains no `by` or `at` field at any depth.

**Validates: Requirements 4.5**

### Property 7: Aggregates match a reference model

*For any* dataset, group, channel filter and date range, `summarize` returns average, total, peak and days reported equal to those of a straightforward reference implementation that skips dates with no document and includes counts of 0.

**Validates: Requirements 4.7**

### Property 8: At most one store read per question

*For any* sequence of tool calls within one question, the counting store records at most one `all()` call.

**Validates: Requirements 4.6**

### Property 9: Bounded loop and single re-plan

*For any* scripted model behavior, including one that never finishes, a question ends with at most `ASSISTANT_MAX_ITERATIONS` iterations and at most one re-plan. When the limit or token budget is reached, the outcome is `partial` and the response includes the findings gathered so far.

**Validates: Requirements 3.3, 5.2, 5.4**

### Property 10: Repeated calls are not re-executed

*For any* sequence of tool calls in one question, a call whose name and arguments match an earlier call executes its tool function zero additional times.

**Validates: Requirements 5.3**

### Property 11: Bounded retries

*For any* number *n* of consecutive transient failures, the number of attempts is `min(n + 1, 3)`, and the question fails with 503 only when all attempts fail.

**Validates: Requirements 5.5**

### Property 12: Answers are grounded

*For any* draft answer and set of tool results, the GroundingChecker flags the draft if and only if it contains a figure that no tool result contains. *For any* final response, every figure in `answer` appears in the tool results of that request, either directly or through the raw-figures fallback.

**Validates: Requirements 6.1, 6.2, 6.3**

### Property 13: Sources reflect the calls made

*For any* successful question, each entry in `sources` corresponds to an executed tool call, and its `count_rows` equals the number of rows that call used.

**Validates: Requirements 6.4**

### Property 14: Flagged input never reaches the model

*For any* input the InputFilter flags, the model client records zero calls and the response outcome is `declined`.

**Validates: Requirements 7.2**

### Property 15: Secrets never leave the system

*For any* configured secret value and any model output or tool result containing it, the secret does not appear in the response body or in the written Trace.

**Validates: Requirements 7.4, 9.5**

### Property 16: Per-user rate limit

*For any* sequence of timestamped requests from several users, a user's request is rejected with 429 exactly when that user already made 20 accepted requests in the preceding hour, and one user's requests never affect another user's limit.

**Validates: Requirements 7.6**

### Property 17: Memory window

*For any* sequence of *n* questions in one session, memory holds exactly `min(n, 5)` entries, and they are the most recent ones in order.

**Validates: Requirements 8.1**

### Property 18: Slot filling

*For any* explicit slots and stored slots, the merged result keeps every explicit slot and fills each missing slot from memory.

**Validates: Requirements 8.2**

### Property 19: Memory isolation

*For any* two distinct users or sessions, questions asked by one do not change what the other's memory returns.

**Validates: Requirements 8.5**

### Property 20: Trace completeness and round trip

*For any* processed question, exactly one Trace is written. It contains every required field, and serializing it to JSON and parsing it back yields an equal Trace.

**Validates: Requirements 9.1, 9.2**

### Property 21: Identity token verification

*For any* token, the Dashboard accepts it if and only if its signature verifies against the signing key, it has not expired, its signer equals the configured `ALB_ARN`, and it carries an email claim. Every other token produces HTTP 401.

**Validates: Requirements 12.3, 12.4**

### Property 22: Access list and admin role

*For any* verified email, the Dashboard returns 403 if and only if the email is in neither `ACCESS_EMAILS` nor under an `ACCESS_DOMAINS` entry. For allowed emails, `admin` is true if and only if the email is in `ADMIN_EMAILS`. Matching ignores letter case.

**Validates: Requirements 12.5, 12.6**

### Property 23: DynamoDB store matches the file store

*For any* sequence of `set_many` and `delete_many` operations, `DynamoStore.all()` returns the same set of items as `FileStore.all()` after the same operations, including tables larger than one scan page.

**Validates: Requirements 13.1, 13.2, 13.3, 13.4**

### Property 24: Migration is idempotent and non-destructive

*For any* input rows, running the Migration_Tool once writes one item per distinct valid `id` and rejects every invalid row. Running it a second time leaves the table unchanged, and the tool removes no item that was already present.

**Validates: Requirements 14.1, 14.2, 14.4, 14.5**
