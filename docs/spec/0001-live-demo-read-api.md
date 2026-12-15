# Spec 0001 — Live demo read API + self-hosted demo page

**Status:** Implemented and verified (see journal)
**Principle:** plan before prompting; test relentlessly; human owns architecture.

## Problem

The workshop pipeline is write-only: POST an event and it vanishes into
SNS → SQS → Lambda → DynamoDB. There is nothing to *watch*, so the demo
page cannot prove the flow, and there is no visible signal for queue
backlog / DLQ problems (the incident story).

## Proposal

Add a read side, still $0:

1. **New Lambda `workshop-read`** (python3.12, existing role
   `workshop-lambda-role`, env `TABLE_NAME=vuln-assets`):
   - `GET /items?limit=N` → DynamoDB scan (limit clamped 1–100, default 20),
     newest `created_at` first, `raw` field stripped.
   - `GET /status` → `ApproximateNumberOfMessages` for
     `vuln-queue`, `asset-queue`, `exception-queue` and their `-dlq`s.
   - All responses carry CORS headers for the self-hosted page origin.
2. **API Gateway**: resources `/items`, `/status` with GET + AWS_PROXY
   integration to `workshop-read`; Lambda invoke permissions; redeploy
   `prod`. Existing `POST /` ingress converted from non-proxy `AWS`
   integration to `AWS_PROXY` (structured responses/CORS), and its Lambda
   now returns CORS headers (review finding, see journal). `OPTIONS` mock
   methods added on `/`, `/items`, `/status` for browser preflights.
3. **IAM:** widen the inline policy's SQS resource list to include the three
   DLQ ARNs (same least-privilege scoping pattern, still only our queues) —
   required for `/status` DLQ depths. No new roles, no wildcards.
4. **Demo page** (`frontend/`): self-hosted static page; polls
   `/items` + `/status` every 3s; renders rows/chips with `textContent`
   only (no HTML injection from event data).

## $0 checklist (checkpoint 2)

- [x] Lambda: free tier 1M requests/mo + 400k GB-s/mo — demo traffic is
      orders of magnitude below; reused role, no new IAM cost.
- [x] API Gateway REST: free usage under a free-tier account (check your
      account's current plan/limits first); a handful of GETs/min at demo
      scale stays effectively $0. Billing Console to be checked after deploy.
- [x] DynamoDB scan on 5/5 provisioned table, tiny item count: negligible,
      within provisioned capacity.
- [x] No S3/EKS/OpenSearch/EC2 created. Demo page self-hosted (localhost or
      LAN Docker), not AWS-hosted.
- Teardown: delete `workshop-read`, remove `/items`+`/status` methods,
  redeploy, revert IAM policy if desired. Documented in runbook.

## Tests (checkpoint: test gate)

- `tests/test_read.py`: items newest-first + field slimming, limit clamping,
  status main+DLQ depths, 404 path.
- `tests/test_ingress.py`: CORS headers assertion (review finding).
- All 11 tests pass locally with boto3 stubbed; no live AWS in tests.

## Human checkpoints

- [x] 1 Spec — direction approved before implementation.
- [x] 2 IAM/security/cost — checklist above; policy widening scoped to our
      six queue ARNs only.
- [ ] 3 Diff review — reviewer reads `lambda/read.py` + frontend diff and
      writes an explain-it-back summary in the journal.
- [x] 4 Post-deploy verification — event submitted via API appears in
      `GET /items`; `/status` shows queues draining; CORS `*` present.
      (Repeat visually on the demo page.)

## Alternatives considered

- S3 static website hosting: rejected — AWS-hosted (contradicts
  self-host goal) and meters after free tier.
- Items-only read API: status chips are the strongest demo visual for
  backlog/DLQ, so both endpoints shipped.
- Separate read role: unnecessary duplication; existing role already scoped
  for DynamoDB scan + SQS reads.
- Deployment lesson: the first deployment after adding methods returned
  `403 Missing Authentication Token` and still served the old non-proxy
  integration — the snapshot raced method propagation. A second deployment
  after the config settled fixed it. API Gateway deployments are snapshots;
  redeploy when in doubt. (See journal.)
