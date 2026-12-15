# Agentic engineering journal

Per-feature metrics + debug-first log. Template per entry: spec, prediction,
delegated tasks + models, defects by source (tests/review/AWS), timings,
can-explain Y/N, cost check, debug-first notes.

## Prior incidents (seeded from workshop history)

### RDS psql connection timeout
- **Symptom:** `psql ... connection timed out` to RDS endpoint.
- **Hypothesis path:** checked instance status → security group inbound
  5432 from client IP → public accessibility.
- **Lesson:** timeouts at the DB layer are usually network path (SG/public
  accessibility), not credentials. Fix verified before retrying auth.

### `psql \c scratchdb` parsing slip
- **Symptom:** `invalid integer value "scratch_search_results" for
  connection option "port"`.
- **Cause:** `\c` consumed the rest of the line as connection parameters.
- **Lesson:** know your tool's grammar; one metacommand per line. Logged
  instead of re-prompting blindly.

### SNS subscription pagination gap
- **Symptom:** audit found 2 of 3 SNS subscriptions.
- **Cause:** `ListSubscriptions` pagination (`NextToken`); exception-queue
  subscription was on page 2 after creation.
- **Lesson:** paginated list APIs silently truncate — always follow
  `NextToken` before concluding something is missing.

## Feature: Spec 0001 — live demo read API + self-hosted demo page (2026-12-14)

- **Prediction (before running):** after deploy, POST / → item visible via
  GET /items within a few seconds; /status depths return to 0; DLQs 0.
- **Delegated (agent):** `lambda/read.py`, frontend v2 (live feed + chips,
  textContent rendering), `frontend/config.js`, `docker-compose.yml`,
  tests, spec/runbook/journal drafts, AGENTS.md harness.
- **Self-review defect caught (review, not tests):** ingress Lambda
  returned no CORS headers → self-hosted browser origin would be blocked.
  Fixed in code + test before deploy. (Generator≠reviewer, round 1 = same
  agent wearing reviewer hat with a checklist; user review is checkpoint 3.)
- **Tests:** 11 passed locally (`pytest tests/ -q`), boto3 stubbed, $0.
- **Timings:** local build+tests ~minutes; AWS deploy same session.
- **Defect caught by AWS verification:** first deployment after adding
  methods raced propagation (403 / old non-proxy snapshot). A second
  deployment after the config settled → all green. See runbook
  Troubleshooting and Spec 0001 deployment lesson.
- **AWS verification (checkpoint 4, agent):** /status + /items 200, POST
  accepted with CORS, the verification event present in DynamoDB as
  VULN#<asset-id> with correct fields. Poison message in
  vuln retry cycle (NotVisible=1), DLQ landing pending live demo watch.
- **Can-explain:** _pending user explain-it-back (checkpoint 3)._
- **Cost check:** no new paid resources (Lambda free tier + existing API
  free usage). User Billing Console confirmation pending (target $0).
- **Follow-up (verified):** poison message landed in vuln-queue-dlq
  (GET /status → vuln dlq=1). Phase 4 redrive verified. Purge DLQ to reset.
- **AWS verification:** _pending — to be filled with /items + /status
  responses and Console cross-checks after deploy._
