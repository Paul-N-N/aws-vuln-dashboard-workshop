# Spec — AWS vulnerability dashboard workshop

Canonical specs live in `docs/spec/` (numbered, staged: specify → plan
→ tasks → implement) with the process journal in `docs/journal.md`;
`AGENTS.md` in this repo is the binding agent brief. This file is an
index: event-driven vulnerability-management backend on AWS
(API Gateway → SNS/SQS → Lambda → DynamoDB/Postgres), $0/free-tier
only, test-gated (`python3 -m pytest tests/ -q`, boto3 stubbed),
human-reviewed at every checkpoint. If this pointer and docs/spec/
ever disagree, docs/spec/ + AGENTS.md win — update this file then.
