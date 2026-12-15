# Cloud Vulnerability Dashboard — AWS Event-Driven Workshop

A hands-on workshop that builds a simplified vulnerability-management cloud
backend on AWS — event-driven microservices with SNS/SQS fan-out, Lambda
processors, and polyglot persistence (DynamoDB + Postgres) — operated under
a disciplined agentic-engineering workflow: **spec first, scoped agent
tasks, test-gated merges, human review, debug-first journal**. The repo is
both the tutorial and the evidence trail of that process.

> All AWS resource names use a `workshop-` prefix. IDs, account numbers and
> endpoints in this repo are placeholders (`<ACCOUNT_ID>`, `<API_ID>`,
> `<RDS_ENDPOINT>`) — substitute your own. Everything is designed to run
> within AWS free tier at demo scale; see *Cost safety* in `docs/runbook.md`.

## Live demo (self-hosted)

![Live demo page: queue status chips, event controls, and live DynamoDB feed populated by a mock-agent burst](docs/images/live-demo.png)

```bash
cd frontend && python3 -m http.server 8000    # http://localhost:8000/?api=<your-api-url>
# or LAN:  cd frontend && docker compose up -d  # http://<host>:18080 (needs repo-root .env, see runbook)
# or public via Cloudflare Tunnel on a VPS:  https://vuln-demo.pythonpaul.net  (see docs/runbook.md)
```

Send events, fire a 10-event mock-agent burst, and watch the live feed
(`GET /items`) and queue-status chips (`GET /status`) update every 3 s —
the full pipeline: browser → API Gateway → ingress Lambda → SNS → SQS →
processor Lambdas → DynamoDB. Behind nginx the page calls the same-origin
`/prod` proxy by default (`frontend/config.js`); direct/localhost serving
uses the `?api=<your-api-url>` page-URL override.

## Architecture

```
Agents / consoles ──► API Gateway (POST /) ──► ingress Lambda ──► SNS topic
                                                                (filter by event_type)
        ┌──────────────────┬──────────────────┬──────────────────┘
        ▼                  ▼                  ▼
   vuln-queue         asset-queue       exception-queue      (+DLQ each)
        ▼                  ▼                  ▼
   vuln processor     asset processor   exception processor
        └──────────────────┴──────────────────┘
                           ▼
              DynamoDB (event state) · RDS Postgres (relational / scratch-DB demo)
Read side:  GET /items, GET /status ──► read Lambda ──► DynamoDB / SQS depths
```

## Resources created by the workshop

| Service | Resource | Notes |
|---------|----------|-------|
| IAM | `workshop-lambda-role` | Least-privilege inline policy (SNS/SQS incl. DLQs/DynamoDB) |
| SNS | `workshop-events` | 3 SQS subscriptions filtered by `event_type` |
| SQS | `vuln-queue`, `asset-queue`, `exception-queue` + DLQs | `maxReceiveCount` 3 |
| DynamoDB | `vuln-assets` | `pk`/`sk` string keys, provisioned 5/5 |
| RDS | `workshop-scratch-db` | PostgreSQL, smallest instance class, `scratchdb` |
| Lambda | `workshop-ingress`, `workshop-vuln-processor`, `workshop-asset-processor`, `workshop-exception-processor`, `workshop-read` | Python 3.12 |
| API Gateway | `workshop-ingress-api` | `POST /`, `GET /items`, `GET /status`, CORS `OPTIONS` |

Deployment pathways (Console click-paths + CLI equivalents) are documented
per service in `iam/`, `sns/`, `sqs/`, `dynamodb/`, `rds/`, `apigateway/`,
plus `scripts/recreate-aws.sh`. Full ARN-level inventory:
`aws-inventory.md`.

## Tests

```bash
python3 -m pytest tests/ -q   # boto3 stubbed — no AWS calls, $0
```

## Repository layout

- `docs/spec/` — specs (start with `0001-live-demo-read-api.md`)
- `docs/journal.md` — metrics, review findings, debug-first incident log
- `docs/runbook.md` — self-hosting, demo script, troubleshooting, teardown
- `AGENTS.md` — the agent harness rules this repo is built under
- `lambda/` — handler sources (packaged as `lambda_function.py` in zips)
- `tests/` — unit tests for every handler
- `frontend/` — self-hosted live demo page (`config.js`, `docker-compose.yml`)
- `mock-agent/` — load generator sending events straight to SQS
- `scripts/` — discovery and recreation scripts

## License

MIT — see `LICENSE`.
