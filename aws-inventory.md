# AWS Resource Inventory (template)

> Placeholders: replace `<ACCOUNT_ID>`, `<API_ID>`, `<RDS_ENDPOINT>` and
> `<region>` (default `us-east-2`) with your values. Names below are the
> canonical `workshop-` names used by the scripts in this repo.

## IAM

- Role `workshop-lambda-role`
  (`arn:aws:iam::<ACCOUNT_ID>:role/workshop-lambda-role`)
  - Attached: `AWSLambdaBasicExecutionRole`
  - Inline policy `workshop-lambda-inline`: `sns:Publish` on the workshop
    topic; SQS actions on the three main queues **and their DLQs**;
    DynamoDB `PutItem/GetItem/Query/Scan` on `vuln-assets`.

## SNS

- Topic `workshop-events`
  (`arn:aws:sns:<region>:<ACCOUNT_ID>:workshop-events`)
- 3 subscriptions (vuln/asset/exception queues), filter policy on
  `event_type`, raw message delivery enabled.

## SQS

- `vuln-queue`, `asset-queue`, `exception-queue` (each with `<name>-dlq`,
  `maxReceiveCount` 3). URLs:
  `https://sqs.<region>.amazonaws.com/<ACCOUNT_ID>/<queue-name>`.

## DynamoDB

- `vuln-assets`: `pk` (HASH) / `sk` (RANGE), both String, provisioned 5/5.

## RDS

- `workshop-scratch-db`: PostgreSQL, `db.t4g.micro` (smallest instance
  class), 20 GB, endpoint `<RDS_ENDPOINT>`, database `scratchdb`.

## Lambda (python3.12, handler `lambda_function.lambda_handler`)

| Function | Environment | Trigger |
|----------|-------------|---------|
| `workshop-ingress` | `SNS_TOPIC_ARN` | API Gateway `POST /` (AWS_PROXY) |
| `workshop-vuln-processor` | `TABLE_NAME=vuln-assets` | `vuln-queue` (batch 10) |
| `workshop-asset-processor` | `TABLE_NAME=vuln-assets` | `asset-queue` (batch 10) |
| `workshop-exception-processor` | `TABLE_NAME=vuln-assets` | `exception-queue` (batch 10) |
| `workshop-read` | `TABLE_NAME=vuln-assets` | API Gateway `GET /items`, `GET /status` |

Repo note: `lambda/*.py` files are the deployment sources, packaged as
`lambda_function.py` inside each zip to match the handler configuration.

## API Gateway

- `workshop-ingress-api` (`<API_ID>`), stage `prod`
- `POST /` → `workshop-ingress`; `GET /items`, `GET /status` →
  `workshop-read`; `OPTIONS` (mock/CORS) on all three resources.
- Invoke URL: `https://<API_ID>.execute-api.<region>.amazonaws.com/prod`

## Explicitly not created

- No S3, OpenSearch, EKS, or EC2 — free-tier/$0 rule (see `AGENTS.md`).
  The demo page is self-hosted (localhost/LAN Docker), never AWS-hosted.
