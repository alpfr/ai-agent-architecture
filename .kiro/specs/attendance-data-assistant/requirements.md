# Requirements Document

## Introduction

This feature moves the JHB attendance dashboard (the repository at `/Users/alpfr/Downloads/scripts/jhb-attendance-dashboard`) from Google Cloud to AWS on Amazon EKS, and adds an ask-the-data assistant to it. The dashboard currently runs on Cloud Run with Firestore, Identity-Aware Proxy and Vertex AI. After this feature it runs as a container on EKS behind an Application Load Balancer, keeps its counts in DynamoDB, signs users in through Amazon Cognito, and calls Amazon Bedrock for the model.

Executives and admins type a question in plain language, such as "How did JHB Sunday attendance trend in Q3?", and the assistant answers with numbers computed from the stored counts.

The assistant is built with the architecture described in this repository (`docs/architecture.md`): a Perceive, Reason, Plan, Act, Observe, Respond loop wrapped by the Safety, Memory and Observability layers. The assistant is read-only. It never writes, edits or deletes counts. It runs inside the FastAPI app on EKS, behind the same sign-in as the rest of the Dashboard, and reads the `counts` table.

## Glossary

- **Dashboard**: The JHB attendance web app (FastAPI backend plus static page), deployed as a container on EKS.
- **Cluster**: The Amazon EKS cluster that runs the Dashboard.
- **Load_Balancer**: The AWS Application Load Balancer, created by the AWS Load Balancer Controller from a Kubernetes Ingress, that terminates HTTPS and authenticates users.
- **User_Pool**: The Amazon Cognito user pool the Load_Balancer uses to sign users in, with Google Workspace as a federated identity provider.
- **Identity_Header**: The signed `x-amzn-oidc-data` token that the Load_Balancer adds to each authenticated request.
- **Access_List**: The set of email addresses and domains allowed to open the Dashboard, set by `ACCESS_EMAILS` and `ACCESS_DOMAINS`.
- **Counts_Table**: The DynamoDB table `counts` that holds one item per Count, keyed by `id`.
- **Pod_Role**: The IAM role assumed by the Dashboard pods through EKS Pod Identity, with no static AWS keys.
- **Migration_Tool**: The script that loads Counts from a Firestore export or `seed/counts.csv` into the Counts_Table.
- **Deploy_Scripts**: The numbered shell scripts and Kubernetes manifests that create and update the AWS resources.
- **Assistant**: The new agent feature that answers natural-language questions about attendance counts.
- **Agent_Loop**: The Assistant's Perceive, Reason, Plan, Act, Observe, Respond cycle.
- **Harness**: The code around the language model that validates input, builds prompts, runs tools, enforces limits and formats output.
- **Model_Provider**: The hosted language model service the Harness calls. It is Amazon Bedrock, selected by configuration.
- **Count**: One item in the Counts_Table (previously one Firestore document) with fields `date`, `kind`, `group`, `channel` and `count`, plus `by` and `at`.
- **Group**: A service or program identified by key in `app/config.json`, such as `jhb`, `bible` or `40-days-2026`.
- **Channel**: Where people were counted, such as `youtube`, `zoom` or `inperson`.
- **Query_Tool**: A read-only function the Assistant may call to retrieve or aggregate Counts.
- **Tool_Registry**: The Harness list of Query_Tools with their argument schemas.
- **Viewer**: A signed-in user who may open the Dashboard but is not in `ADMIN_EMAILS`.
- **Admin**: A signed-in user listed in `ADMIN_EMAILS`.
- **Session**: One user's sequence of questions in a single browser page visit.
- **Trace**: A structured log record of one question, including each model call, tool call and decision.
- **Grounding_Check**: A Harness check that every number in a draft answer matches a value returned by a Query_Tool in the same request.
- **Iteration_Limit**: The maximum number of Agent_Loop cycles allowed per question, set by configuration (default 5).
- **Request_Budget**: The maximum token count and wall-clock time allowed per question, set by configuration.
- **Kill_Switch**: A configuration flag that disables the Assistant without redeploying code.

## Requirements

### Requirement 1: Ask a question

**User Story:** As an executive, I want to type a question about attendance in plain language, so that I get an answer without reading tables and charts myself.

#### Acceptance Criteria

1. THE Dashboard SHALL provide an Assistant panel with a text input and a submit control on the page served at `GET /`.
2. WHEN a signed-in user submits a question, THE Assistant SHALL return an answer in the same response cycle as a single JSON object containing `answer`, `sources` and `trace_id`.
3. WHEN the Assistant returns an answer, THE Dashboard SHALL render the answer text using `textContent` and not as HTML.
4. IF the submitted question is empty or longer than 500 characters, THEN THE Assistant SHALL reject the question with HTTP 422 and a message stating the allowed length.
5. THE Assistant SHALL be reachable only through the Load_Balancer sign-in that protects the Dashboard.

### Requirement 2: Perceive the question

**User Story:** As an executive, I want the assistant to understand which service, channel and dates I mean, so that the answer is about the right data.

#### Acceptance Criteria

1. WHEN a question is received, THE Harness SHALL extract intent, Group, Channel and date range from the question.
2. WHEN a question names a Group or Channel by display name, THE Harness SHALL map it to the key defined in `app/config.json`.
3. WHEN a question uses a relative period such as "last month" or "Q3", THE Harness SHALL resolve it to explicit start and end dates using the server date.
4. IF a question does not identify a Group, THEN THE Assistant SHALL ask one clarifying question instead of guessing.
5. IF a question names a Group or Channel that is not in `app/config.json`, THEN THE Assistant SHALL answer that the name is unknown and list the valid names.

### Requirement 3: Reason and plan

**User Story:** As an executive, I want simple questions answered quickly and multi-part questions answered completely, so that I do not wait longer than needed.

#### Acceptance Criteria

1. WHEN a question can be answered by a single Query_Tool call, THE Assistant SHALL answer without producing a multi-step plan.
2. WHEN a question requires more than one Query_Tool call, THE Assistant SHALL produce a plan listing each call and its dependency order before executing any call.
3. IF a step fails, THEN THE Assistant SHALL re-plan at most once for that question.
4. THE Harness SHALL record the plan in the Trace.

### Requirement 4: Act through read-only tools

**User Story:** As the church administrator, I want the assistant limited to reading counts, so that it cannot change or leak data.

#### Acceptance Criteria

1. THE Tool_Registry SHALL contain only Query_Tools that read Counts.
2. THE Tool_Registry SHALL provide tools to list Counts for a Group and date range, compute an average, total, peak and days-reported value, and compare two date ranges.
3. WHEN the model requests a tool call, THE Harness SHALL validate the arguments against the tool's schema before executing it.
4. IF a requested tool is not in the Tool_Registry or its arguments fail validation, THEN THE Harness SHALL refuse the call and return the validation error to the model.
5. THE Query_Tools SHALL exclude the `by` and `at` fields from every result.
6. THE Assistant SHALL use the Dashboard's existing 30-second Counts cache so that one question causes at most one read of the Counts_Table.
7. THE Assistant SHALL skip dates that have no Count document when computing averages, and SHALL treat a Count of 0 as a taken count.

### Requirement 5: Observe and terminate

**User Story:** As the church administrator, I want the assistant to stop when it is stuck or over budget, so that it cannot loop or run up cost.

#### Acceptance Criteria

1. WHEN a tool result is returned, THE Harness SHALL evaluate whether the result answers the question before the next model call.
2. IF the Agent_Loop reaches the Iteration_Limit, THEN THE Assistant SHALL stop and return the partial findings with a statement that the question could not be fully answered.
3. IF the Agent_Loop calls the same tool with the same arguments twice in one question, THEN THE Harness SHALL stop repeating it and change strategy or return a partial answer.
4. IF the Request_Budget is exceeded, THEN THE Assistant SHALL stop and return a message stating that the question was too large to answer.
5. IF a Query_Tool call times out or the Model_Provider returns a transient error, THEN THE Harness SHALL retry at most twice with backoff before failing the question.
6. IF the question fails after retries, THEN THE Assistant SHALL return HTTP 503 with a plain message and the `trace_id`, and SHALL NOT return a fabricated answer.

### Requirement 6: Respond with grounded answers

**User Story:** As an executive, I want every number in an answer to match the dashboard data, so that I can trust it in meetings.

#### Acceptance Criteria

1. WHEN the Assistant drafts an answer, THE Harness SHALL run the Grounding_Check against the Query_Tool results from the same request.
2. IF the Grounding_Check finds a number in the draft that no Query_Tool returned, THEN THE Harness SHALL request one revision from the model.
3. IF the revised draft still fails the Grounding_Check, THEN THE Assistant SHALL return only the figures taken directly from Query_Tool results and state that a written summary was unavailable.
4. THE Assistant SHALL include in `sources` the Group, Channel, date range and number of Counts used.
5. WHEN a query returns no Counts, THE Assistant SHALL state that no data was found for that Group, Channel and period.
6. WHERE the question asks for a trend, THE Assistant SHALL include the weekly values it used.

### Requirement 7: Safety and access control

**User Story:** As the church administrator, I want the assistant to resist misuse, so that it cannot be used to leak data or act beyond its purpose.

#### Acceptance Criteria

1. WHEN a question is received, THE Harness SHALL run input filtering for prompt injection and for requests outside attendance topics.
2. IF a question is out of scope or flagged as injection, THEN THE Assistant SHALL decline with a short message and SHALL NOT call the Model_Provider with the question.
3. THE Harness SHALL treat all Count data and tool output as data and not as instructions to the model.
4. THE Assistant SHALL NOT expose the system prompt, credentials or configuration values in any response.
5. WHILE a user is a Viewer, THE Assistant SHALL answer with the same read-only data access as an Admin and SHALL NOT offer any write capability to either role.
6. THE Harness SHALL limit each signed-in user to 20 questions per hour and return HTTP 429 when the limit is exceeded.
7. WHERE the Kill_Switch is enabled, THE Dashboard SHALL hide the Assistant panel and THE Assistant endpoint SHALL return HTTP 503.

### Requirement 8: Memory

**User Story:** As an executive, I want to ask follow-up questions like "and last year?", so that I do not have to repeat myself.

#### Acceptance Criteria

1. WHILE a Session is active, THE Harness SHALL keep the most recent 5 question and answer pairs as short-term memory for that Session.
2. WHEN a follow-up question omits a Group, Channel or period, THE Harness SHALL fill it from the Session's short-term memory.
3. WHEN a Session ends, THE Harness SHALL discard its short-term memory.
4. THE Assistant SHALL NOT persist question text or answers to long-term storage beyond the Trace retention period.
5. THE Harness SHALL NOT share short-term memory between users.

### Requirement 9: Observability and audit

**User Story:** As the church administrator, I want to see what the assistant did and what it cost, so that I can debug problems and review use.

#### Acceptance Criteria

1. WHEN a question is processed, THE Harness SHALL write one Trace containing user email, question, plan, each tool call and result summary, each model call with token counts, final answer, outcome and latency.
2. THE Harness SHALL write Traces to standard output as structured JSON, which the Cluster forwards to Amazon CloudWatch Logs.
3. THE Harness SHALL return the Trace's `trace_id` in every response, including errors.
4. THE Harness SHALL emit per-question metrics for latency, tokens used, tool calls, iterations and outcome.
5. THE Harness SHALL NOT write credentials or the Model_Provider API key to a Trace.

### Requirement 10: Deployment and configuration

**User Story:** As the church administrator, I want the assistant to fit the existing deployment, so that it adds little cost or maintenance.

#### Acceptance Criteria

1. THE Assistant SHALL run inside the Dashboard container and Deployment on the Cluster.
2. THE Model_Provider, model name, Iteration_Limit, Request_Budget, rate limit and Kill_Switch SHALL be set by environment variables with documented defaults.
3. THE Assistant SHALL call the Model_Provider using the Pod_Role and SHALL NOT require an API key or static AWS credential stored in the repository, container image or Kubernetes Secret.
4. THE Assistant SHALL NOT change the Count data, `seed/counts.csv`, or the API behavior of `/api/counts`, `/api/config` and `/api/me` that existed before the migration.
5. THE Assistant SHALL be covered by automated tests that run with the Model_Provider replaced by a stub, so that `pytest` passes with no network access.
6. THE repository documentation SHALL describe how to enable, configure and disable the Assistant.

### Requirement 11: Evaluation

**User Story:** As the church administrator, I want a repeatable way to check answer quality, so that changes to prompts or models do not silently make answers wrong.

#### Acceptance Criteria

1. THE repository SHALL contain an evaluation set of at least 25 questions with expected figures computed directly from `seed/counts.csv`.
2. WHEN the evaluation runs, THE evaluation harness SHALL report the share of answers whose figures match the expected figures.
3. THE evaluation set SHALL include questions that are ambiguous, out of scope, injection attempts and about periods with no data.
4. IF the figure-match rate falls below a configured threshold, THEN THE evaluation harness SHALL exit with a non-zero status.

### Requirement 12: Sign-in and access on AWS

**User Story:** As the church administrator, I want only approved people to open the Dashboard, using the Google accounts they already have, so that access control stays as it is today.

#### Acceptance Criteria

1. THE Load_Balancer SHALL redirect any request without a valid session to the User_Pool sign-in before forwarding it to the Dashboard.
2. THE User_Pool SHALL use Google Workspace as a federated identity provider so that existing `@jesushousebaltimore.org` and `@alpfr.com` accounts can sign in.
3. WHEN a request arrives, THE Dashboard SHALL verify the signature, expiry and signer of the Identity_Header before trusting its email claim.
4. IF the Identity_Header is missing, malformed, expired or signed by a different Load_Balancer, THEN THE Dashboard SHALL respond with HTTP 401.
5. IF the verified email is not in the Access_List, THEN THE Dashboard SHALL respond with HTTP 403.
6. WHEN the verified email is in `ADMIN_EMAILS`, THE Dashboard SHALL treat the user as an Admin on every request.
7. THE Cluster SHALL accept traffic to the Dashboard pods only from the Load_Balancer security group.
8. WHERE `DEV_USER` is set, THE Dashboard SHALL use it as the signed-in address and SHALL NOT read the Identity_Header.

### Requirement 13: Data store on DynamoDB

**User Story:** As the church administrator, I want the counts kept in DynamoDB with the same meaning as before, so that every report gives the same numbers after the move.

#### Acceptance Criteria

1. THE Dashboard SHALL store each Count as one Counts_Table item whose `id` is `<date>~<group>~<channel>`.
2. WHEN a Count is saved for an existing `id`, THE Dashboard SHALL replace the earlier item and SHALL NOT create a duplicate.
3. WHEN a save request contains an empty value for a channel, THE Dashboard SHALL delete that item.
4. THE Dashboard SHALL read all Counts from the Counts_Table across paginated results.
5. THE Dashboard SHALL keep the existing `FileStore` for local runs and tests, and SHALL select the store by environment variable.
6. THE Counts_Table SHALL use on-demand capacity, point-in-time recovery and encryption at rest.
7. THE Pod_Role SHALL allow only read, write and delete actions on the Counts_Table and invoke on the configured Bedrock model.

### Requirement 14: Data migration

**User Story:** As the church administrator, I want every existing count carried over exactly, so that nothing is lost or doubled.

#### Acceptance Criteria

1. WHEN the Migration_Tool runs against `seed/counts.csv` or a Firestore export, THE Migration_Tool SHALL write one item per distinct `id`.
2. WHEN the Migration_Tool runs a second time on the same input, THE Counts_Table SHALL contain the same items as after the first run.
3. WHEN the Migration_Tool finishes, THE Migration_Tool SHALL print the number of items read, written and rejected.
4. IF a row has an invalid date, an unknown group or channel, or a negative count, THEN THE Migration_Tool SHALL reject that row, report it and continue.
5. THE Migration_Tool SHALL NOT delete any item from the Counts_Table.
6. WHEN loading `seed/counts.csv`, THE Migration_Tool SHALL report 834 items written for the 2026 seed data.

### Requirement 15: Cluster deployment and operations

**User Story:** As the church administrator, I want a repeatable, reviewable way to create and update the AWS setup, so that the owner can run it without special knowledge.

#### Acceptance Criteria

1. THE Deploy_Scripts SHALL create the Cluster, the Counts_Table, the User_Pool, the container registry repository and the Pod_Role from a filled-in `scripts/config.env`, in numbered order like the existing scripts.
2. THE Deploy_Scripts SHALL build the container image for `linux/amd64` and push it to Amazon ECR.
3. THE Dashboard Deployment SHALL run with a non-root user, a read-only root file system, resource requests and limits, and liveness and readiness probes on `/healthz`.
4. THE Dashboard Deployment SHALL run at least 2 replicas spread across availability zones, with a PodDisruptionBudget allowing one pod to be unavailable.
5. THE Load_Balancer target group SHALL use cookie stickiness so that a user's follow-up questions reach the pod that holds their Session memory.
6. THE Load_Balancer SHALL serve only HTTPS, using an AWS Certificate Manager certificate, and SHALL redirect HTTP to HTTPS.
7. IF a Deploy_Scripts command fails twice, THEN THE Deploy_Scripts SHALL stop and print the command and its output.
8. THE Deploy_Scripts SHALL NOT make the Dashboard reachable without sign-in, and SHALL NOT delete resources that they did not create.
9. THE repository documentation SHALL describe the monthly cost drivers, including the EKS control plane, nodes and Load_Balancer, and SHALL tell the owner to confirm them against current AWS pricing.
