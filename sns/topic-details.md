# SNS Topic: workshop-events

- ARN: `arn:aws:sns:<region>:<ACCOUNT_ID>:workshop-events`
- Type: Standard

## Subscriptions

| Endpoint | Protocol | Filter policy | Raw delivery |
|----------|----------|---------------|--------------|
| `vuln-queue` | sqs | `{"event_type": ["vuln"]}` | yes |
| `asset-queue` | sqs | `{"event_type": ["asset"]}` | yes |
| `exception-queue` | sqs | `{"event_type": ["exception"]}` | yes |

## Console navigation

1. SNS Console → Topics → `workshop-events` → **Create subscription**.
2. Protocol: **Amazon SQS** → Endpoint: pick the queue ARN.
3. **Enable raw message delivery: Yes** (processors expect the payload itself, not the SNS envelope).
4. Subscription filter policy: JSON with the `event_type` filter above.
5. Repeat for all three queues.

> Lesson: `ListSubscriptions` paginates — if the Console/CLI shows only 2 of
> 3 subscriptions, follow `NextToken` before assuming one is missing.
