# API Gateway: workshop-ingress-api

- Invoke URL: `https://<API_ID>.execute-api.<region>.amazonaws.com/prod`

## Methods

| Resource | Method | Integration |
|----------|--------|-------------|
| `/` | POST | AWS_PROXY → `workshop-ingress` |
| `/items` | GET | AWS_PROXY → `workshop-read` |
| `/status` | GET | AWS_PROXY → `workshop-read` |
| `/`, `/items`, `/status` | OPTIONS | MOCK (CORS preflight) |

## Console navigation

1. API Gateway Console → **Create API** → REST API → Build.
2. Name `workshop-ingress-api`; on `/` create **POST** → Lambda proxy →
   `workshop-ingress`.
3. Create resources `/items` and `/status` → **GET** → Lambda proxy →
   `workshop-read` (accept the permission prompt, or add the Lambda
   permission manually per `docs/spec/0001-live-demo-read-api.md`).
4. Add **OPTIONS** on each resource: Mock integration, 200 response with
   `Access-Control-Allow-Origin/Headers/Methods` headers — required for
   browser calls from the self-hosted demo origin.
5. **Actions → Deploy API** → stage `prod`.

> Lesson: API Gateway deployments are snapshots. If a fresh deployment
> returns `403 Missing Authentication Token` on new routes, the snapshot
> raced method propagation — wait, then deploy again. See `docs/journal.md`.
