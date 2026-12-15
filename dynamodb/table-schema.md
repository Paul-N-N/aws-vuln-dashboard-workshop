# DynamoDB Table: vuln-assets

- Key schema: `pk` (HASH, String), `sk` (RANGE, String)
- Capacity: provisioned 5 RCU / 5 WCU (free-tier friendly; on-demand also works)
- Access pattern: processors write one item per event —
  `pk = VULN#<asset_id>` | `ASSET#<asset_id>` | `EXCEPTION#<id>`,
  `sk = EVENT#<uuid>`, plus `event_type`, `severity`, `title`,
  `created_at`, `raw` (original payload).

## Console navigation

1. DynamoDB Console → Tables → **Create table**.
2. Name `vuln-assets`; partition key `pk` (String); sort key `sk` (String).
3. Provisioned capacity 5/5 → **Create table**. Wait for status `Active`.

CLI equivalent: see `scripts/recreate-aws.sh`.
