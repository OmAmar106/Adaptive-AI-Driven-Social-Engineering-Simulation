# Aegis frontend

Minimal React workspace for the project’s implemented API workflow.

## Included

- Register, sign in, and role-aware navigation
- Company request submission with an authorized employee CSV
- Request status and employee directory
- Detailed per-employee reports with behavior graphs, vulnerability indicators, and simulation history
- Cold-start initial training recommendation from company-known employee details
- Admin request review, execution launch, monitoring, and retry

Public tracking links, SMS inbox views, provider webhooks, payments, and speculative analytics are intentionally not exposed in this interface.

## Run locally

Start the backend on port `8000`, then:

```bash
npm ci
npm run dev
```

Vite proxies `/api` to `http://localhost:8000`. Set `VITE_API_PROXY_TARGET` to use another backend during development, or set `VITE_API_URL` when the browser should call an explicit API origin.

```bash
npm run build
```

With Docker Compose, the frontend proxy targets the `backend` service automatically.
