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

## Feature: Spec 0002 — public demo via Cloudflare Tunnel (2026-12-15)

- **Delegated (agent):** nginx reverse-proxy template (envsubst-injected
  API host, deny rule for template/env files), compose stack bound to
  loopback `127.0.0.1:18080` with repo-root `.env` env_file (outside the
  web root — a `.env` inside `frontend/` would be web-served!), same-origin
  `config.js` default (`/prod`) with `?api=` override for direct serving,
  runbook Cloudflare section, README public-demo line.
- **Prediction:** with `API_HOST` set on the VPS, `GET /prod/status`
  through nginx returns the same JSON as the direct execute-api URL, and
  the page works with no execute-api URL in source.
- **Local verification limit:** Docker daemon unavailable on the dev
  machine, so the container could not be run locally — proxy verification
  is checkpoint 4 on the VPS. Template reviewed statically; nginx
  envsubst behaviour (only defined env vars substituted,
  `$proxy_add_x_forwarded_for` etc. preserved) relied on.
- **VPS verification (2026-12-15):** stack deployed on the VPS;
  `curl http://127.0.0.1:18080/prod/status` returned live AWS queue data
  through nginx (all zero except `vuln` DLQ = 1, the Phase 4 poison
  message) — envsubst + proxy confirmed working. Two operator errors
  caught: (1) `.env` first created one directory too high (compose
  `../.env` is repo-root relative — error message named the exact path);
  (2) Cloudflare public-hostname **Path** field must be left blank —
  a stray `^/blog` regex would route only `/blog*` paths and break the
  demo root and `/prod/*`.
- **External verification:** pending public-hostname save + load test
  from outside the VPS network.
- **Edge policy (user):** existing tunnel on VPS, hostname
  `vuln-demo.pythonpaul.net`, public (no Access), rate-limit rule
  ~100 req/min/IP on `/prod/*`, existing US-only account rules inherited.
- **Can-explain / cost:** pending user checkpoint 3 + dashboard steps.
  AWS stage throttling set as abuse ceiling (see below).
- **AWS verification:** _pending — to be filled with /items + /status
  responses and Console cross-checks after deploy._
