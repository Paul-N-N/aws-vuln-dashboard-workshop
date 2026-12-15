# Runbook — Cloud Vulnerability Dashboard AWS Workshop

## Run the live demo page (self-hosted)

Option A — localhost (no Docker):

```bash
cd frontend
python3 -m http.server 8000
# open http://localhost:8000
```

Option B — LAN Docker (e.g. on a homelab host). Requires a repo-root
`.env` (above `frontend/`, never inside it) with
`API_HOST=<API_ID>.execute-api.<region>.amazonaws.com`:

```bash
cd frontend
docker compose up -d        # http://<host>:18080  (DEMO_PORT=18081 to change)
docker compose down         # stop
```

The API URL lives in `frontend/config.js` (`window.API_BASE_URL`); override
per visit with `?api=https://<API_ID>.execute-api.<region>.amazonaws.com/prod`.
No build step. If `/status` shows DLQ errors, see Troubleshooting.

## 2-minute demo script

1. Open the demo page; queue chips should show all zeros.
2. Send one `vuln` event → it appears in the live feed within ~3s; watch the
   vuln queue chip bump then drain. (Console cross-check: DynamoDB →
   `vuln-assets`, SQS → `vuln-queue`.)
3. **Mock Agent Burst (10)** → feed fills with mixed types; chips show
   backlog draining independently per queue (SNS filter policy fan-out).
4. Point at DLQ chips: normally 0 — the poison-message exercise lights one
   up red on purpose (after retries exhaust).

## Architecture (one line)

Browser/mock-agent → API Gateway `POST /` → `workshop-ingress` → SNS
`workshop-events` (filter by `event_type`) → SQS `vuln|asset|exception`
(each with DLQ, maxReceiveCount 3) → processor Lambdas → DynamoDB
`vuln-assets`. Read side: API Gateway `GET /items|/status` →
`workshop-read` → DynamoDB scan / SQS depths. See `aws-inventory.md` and
`docs/spec/0001-live-demo-read-api.md`.

## Tests

```bash
python3 -m pytest tests/ -q   # boto3 stubbed; no AWS calls, no AWS needed
```

## Troubleshooting (things that actually bit us)

- **SNS `ListSubscriptions` shows only 2 of 3 subscriptions** — pagination.
  Pass `NextToken` to get page 2 before concluding one is missing.
- **RDS `psql` connection timed out** — security group needs inbound TCP
  5432 from your IP *and* the instance must be publicly accessible for
  desktop access. Console: RDS → instance → Connectivity & security →
  security group → inbound rules.
- **`psql \c scratchdb CREATE TABLE ...` error** — `\c` takes the rest of
  the line as connection args. Run `\c scratchdb` alone, then the DDL.
- **Browser demo page can't read API responses** — CORS. Lambdas return
  `Access-Control-Allow-Origin: *`; API needs an `OPTIONS` mock method on
  each resource for preflights. Verify in API Gateway console.
- **New routes return 403 Missing Authentication Token after a deployment**
  — the deployment snapshot raced method propagation. Wait for the config
  to settle and create a fresh deployment. See journal / Spec 0001.
- **`/status` DLQ shows error** — IAM inline policy must include the DLQ
  ARNs in the SQS resource list (done in Spec 0001). Check
  `iam/lambda-inline-policy.json`.
- **Tunnel hostname saved but demo returns 502 / won't load** — check the
  public hostname's **Path** field is empty. Any regex there (e.g.
  `^/blog`) restricts routing to matching paths only; the demo needs
  `/` and `/prod/*`.
- **Compose: env file ... not found** — the `env_file` path is
  `../.env` relative to `frontend/`, i.e. the **repo root**. The error
  message prints the absolute expected path.
- **Poison message invisible but queue depth 0** — the message is in its
  Lambda retry cycle (`ApproximateNumberOfMessagesNotVisible` = 1). It
  redrives to the DLQ after `maxReceiveCount` (3) receives at the queue's
  30s visibility timeout, plus poller backoff. Watch the DLQ chip.

## Public demo via Cloudflare Tunnel (VPS)

Author deployment: `https://vuln-demo.pythonpaul.net`, fronting a VPS that
already runs `cloudflared`. Topology: Cloudflare edge → tunnel → nginx on
`127.0.0.1:18080` (loopback only) → static page + `/prod/*` reverse proxy
to API Gateway. The execute-api URL is never published. See
`docs/spec/0002-cloudflare-tunnel-public-demo.md`.

**On the VPS:**

```bash
git clone https://github.com/Paul-N-N/aws-vuln-dashboard-workshop.git
cd aws-vuln-dashboard-workshop
printf 'API_HOST=<API_ID>.execute-api.<region>.amazonaws.com\n' > .env
cd frontend && docker compose up -d    # binds 127.0.0.1:18080 only
```

**In the Cloudflare dashboard (existing tunnel):**

1. Zero Trust → Networks → Tunnels → your tunnel → **Public Hostnames →
   Add** a public hostname: `<subdomain>.<domain>` → service
   `http://localhost:18080`. (No `cloudflared` restart needed for
   remote-managed tunnels.)
2. Confirm any account-level rules you rely on (e.g. US-only traffic)
   cover this hostname.
3. Security → WAF → Rate limiting rules (free zone: one rule): match
   hostname `<subdomain>.<domain>` AND path contains `/prod/` →
   100 requests / 60 s / IP to start. (Polling alone is ~40/min/visitor;
   tune after real traffic.) No Access policy — the demo is public.
4. Verify from an external network (phone hotspot): page loads, send an
   event, burst 10, watch feed + chips; confirm the execute-api URL does
   not appear in page source. Check `docker compose logs demo` and the
   tunnel logs in the dashboard if anything fails.
5. **Kill switch:** delete the public hostname — demo offline instantly.

Localhost python-server mode has no proxy, so pass the API directly:
`http://localhost:8000/?api=https://<API_ID>.execute-api.<region>.amazonaws.com/prod`.

## Cost safety

- Everything here is free-tier at demo scale; verify in Billing Console
  after any change, and confirm your account's free-tier limits first.
- Never provision OpenSearch/EKS/S3/EC2 without explicit approval and a
  cost estimate shown first.
- Teardown of the read side (if ever needed): delete Lambda
  `workshop-read`; API Gateway → `workshop-ingress-api` → remove
  `/items` and `/status` resources/methods → Deploy API to `prod`.
  Full teardown: delete the Lambdas, API, SNS topic + subscriptions, all
  SQS queues, the DynamoDB table, the RDS instance, and the IAM role —
  in that order — via Console or CLI.

## Scratch DB notes (Postgres anti-pattern demo)

Schema: `rds/scratch-db-schema.sql`. The table has **no TTL by design in
the demo** to show the anti-pattern; production fix = rate-limit scratch
creation in app code + scheduled
`DELETE ... WHERE created_at < NOW() - INTERVAL '24 hours'` + index on
`(user_id, query_hash)`. The smallest RDS instance class is already the
cheapest option — there is no smaller one.
