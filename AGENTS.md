# Agent rules for this repo (agentic engineering harness)

This repo is a hands-on AWS workshop **and** a showcase of disciplined
agentic engineering (spec-first, test-gated, human-reviewed). Agents working
here must follow these rules — they are the process being demonstrated.

## Non-negotiables

1. **$0 rule.** Never provision an AWS resource that can incur a cost.
   Before creating anything: verify free-tier eligibility at demo scale,
   prefer reusing existing resources (`workshop-*` in your chosen region),
   and document teardown next to the creation steps. If cost is ambiguous
   or non-zero, stop and ask the human. No OpenSearch/EKS/S3 without
   explicit approval with a cost estimate shown first.
2. **Spec before code.** Every change starts as a spec in `docs/spec/`.
   The agent implements only scoped tasks from an approved spec.
3. **Tests gate "done".** `python3 -m pytest tests/ -q` must pass (boto3 is
   stubbed in tests — never call live AWS from the test suite). The agent
   may iterate against tests but cannot approve its own work.
4. **Human checkpoints.** Spec approval, IAM/security/cost re-check, diff
   review with an explain-it-back summary, and post-deploy verification in
   the AWS Console. No rubber stamps.
5. **No secrets.** Never commit credentials, RDS passwords, CA certificates
   (`*.pem` is gitignored), or tokens.
6. **Brownfield.** Extend this repo; do not rewrite it. Keep AWS Console
   click-paths documented beside CLI/MCP equivalents (the human is here to
   rebuild muscle memory).
7. **Debug-first.** When something breaks, the human investigates for ~30
   minutes before agent assistance. Log hypothesis → attempts → agent input
   → lesson in `docs/journal.md`.
8. **Honest labels.** Throwaway spikes are labelled vibe coding and deleted.
   Merged work is agentic engineering: spec + tests + review + journal entry.

## Environment

- AWS: your account, one chosen region only (examples use `us-east-2`).
- Resources: IAM role `workshop-lambda-role`, SNS `workshop-events`,
  6 SQS queues, DynamoDB `vuln-assets`, RDS `workshop-scratch-db`,
  5 Lambdas (ingress + 3 processors + read), API `workshop-ingress-api`
  — see `aws-inventory.md`.
- Demo page is **self-hosted** (localhost or LAN Docker), never AWS-hosted.

## Git workflow

- **Commits:** [Conventional Commits](https://www.conventionalcommits.org/)
  `type(scope): imperative summary` (e.g. `docs(spec): tunnel demo proxy`).
  Enable the gate once per clone: `git config core.hooksPath .githooks`.
  CI (`commit-check` workflow) re-validates every PR/push range.
- Spec-first still rules: behavioural changes land in `docs/spec/` first,
  then scoped implementation commits referencing the spec.

### ✅ Always
- Tests + spec/journal updates in the same change as behaviour changes

### ⚠️ Ask first
- New AWS services/resources (cost!), IAM policy changes, CI changes

### 🚫 Never
- Commit credentials, account IDs (placeholders only), or real endpoints
