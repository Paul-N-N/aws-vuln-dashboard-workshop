# SQS Queues

URL pattern: `https://sqs.<region>.amazonaws.com/<ACCOUNT_ID>/<queue-name>`

## Main queues (each with a DLQ, maxReceiveCount 3)

- `vuln-queue` → DLQ `vuln-queue-dlq`
- `asset-queue` → DLQ `asset-queue-dlq`
- `exception-queue` → DLQ `exception-queue-dlq`

## Console navigation

1. SQS Console → **Create queue** → Type: Standard.
2. Create the three DLQs first (defaults), then the three main queues.
3. On each main queue, under **Dead-letter queue**: enable → select the
   matching DLQ → **Maximum receives: 3**.

CLI equivalents are in `scripts/recreate-aws.sh`.
