# Spec 0002 — Public demo via Cloudflare Tunnel (self-hosted on VPS)

**Status:** Implemented in repo (VPS deployment + dashboard steps pending user)
**Principle:** plan before prompting; human owns architecture and edge policy.

## Problem

The demo page (Spec 0001) is self-hosted but only reachable on
localhost/LAN, and it calls API Gateway directly — exposing the
execute-api URL to every visitor, with no edge protection on the API.

## Proposal

Host behind an existing Cloudflare Tunnel on a VPS, proxying **both**
the page and the API through one public hostname
(author deployment: `vuln-demo.pythonpaul.net`):

1. **nginx reverse proxy** (`frontend/nginx.conf.template`): serves the
   static page and proxies `/prod` and `/prod/*` to API Gateway stage
   `prod`. The real API host is injected from the container environment
   via the nginx image's envsubst templating — it lives only in a
   repo-root `.env` on the host (outside the web root, gitignored),
   never in this repo.
2. **Loopback-only bind**: compose publishes `127.0.0.1:18080:80` on the
   VPS, so nginx is reachable only via the tunnel, never directly.
3. **Same-origin demo config**: `frontend/config.js` defaults to
   `API_BASE_URL = '/prod'`; direct/localhost serving uses the existing
   `?api=` override instead of editing files.
4. **Cloudflare edge (user-configured, free)**: public hostname on the
   existing tunnel → `http://localhost:18080`; one rate-limiting rule for
   `/prod/*` (~100 req/min/IP starting point — polling is ~40/min/visitor);
   pre-existing account rules (e.g. US-only traffic) apply to the hostname.
   No Cloudflare Access — the demo is intentionally public.
5. **Kill switch**: deleting the public hostname in the dashboard takes
   the demo offline instantly, without touching VPS or AWS.

## $0 checklist (checkpoint 2)

- [x] Cloudflare Tunnel + free-zone rate limiting: $0.
- [x] VPS Docker: already-owned host; loopback bind adds no exposure.
- [x] AWS: no new resources; optional stage throttling as abuse ceiling.
- [x] Secrets: API host only in host-side `.env` (gitignored, outside web
      root); nginx additionally denies serving `*.template`/`*.env`.

## Alternatives considered

- Tunnel the page only, API direct: simpler, but publishes the
  execute-api URL and leaves the API with no edge rate limiting. Rejected.
- Cloudflare Pages/Workers: easy, but not self-hosted; rejected per goal.
- Cloudflare Access-guarded demo: rejected — the demo should be public;
  US-only rules + rate limiting are the chosen controls.

## Risks / mitigations

- **Public unauthenticated POST endpoint abuse** (burning free-tier API /
  Lambda / DynamoDB usage): edge rate limit + optional API Gateway stage
  throttling + billing alarm + tunnel kill switch.
- **`.env` accidentally web-served**: kept outside `frontend/` (the web
  root), plus nginx deny rule for `*.env`/`*.template`.
- **Stale pages after redeploys**: single static page + `config.js`;
  no cache rule added initially — nginx serving is already fast enough.

## Human checkpoints

- [x] 1 Spec — direction approved (host: VPS w/ existing tunnel;
      hostname: `vuln-demo.<domain>` pattern; public + rate limits).
- [x] 2 IAM/security/cost — loopback bind, env-secret handling, $0 list.
- [ ] 3 Diff review — reviewer reads nginx template/compose/config diff.
- [ ] 4 Post-deploy verification — external-network load test of
      `https://vuln-demo.pythonpaul.net`: send event, burst, feed/chips
      update, execute-api URL absent from page source. (TODO on VPS.)
