# AegisPhish Backend API Audit

Last verified: **18 November 2026**

This document describes every current HTTP API endpoint, what it does, who can call it, what was tested, and which external services are still required for live operation.

## Audit result

```text
API checks passed: 37
HTTP routes covered: 36 / 36
SUCCESS: all declared HTTP API routes passed the non-destructive audit
```

The audit uses a temporary SQLite database. It does not modify `backend/auth.db`, send email, send SMS, contact Groq, or enqueue real Redis jobs.

External boundaries are mocked while the route, authentication, validation, database changes, response serialization, and business rules are exercised.

Run the audit from the repository root:

```powershell
uv python install 3.12
uv venv --python 3.12 backend\.venv-api
uv pip install --python backend\.venv-api\Scripts\python.exe -r requirements.txt
.\backend\.venv-api\Scripts\python.exe -u -m backend.api_check
```

The reusable audit implementation is `backend/api_check.py`.

## Status meanings

| Status | Meaning |
|---|---|
| Verified | Route and its main database/business workflow passed using the isolated audit database. |
| Guard verified | The route correctly rejected an invalid or ineligible operation; a live external integration was not contacted. |
| Live unavailable | Required credentials or services were missing/down during this audit. |
| External mocked | The API workflow passed, but its outbound network or queue boundary was replaced by a deterministic mock. |

## Authentication roles

| Label | Authentication |
|---|---|
| Public | No JWT required. Usually protected by an unguessable tracking/invitation token or webhook signature. |
| User | Company-user Bearer JWT from `/auth/login`. |
| Admin | Admin Bearer JWT. Admin accounts are not created by the public registration endpoint. |
| SMS session | Short-lived employee Bearer JWT returned by `/sms/session/exchange`. |

## Authentication APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `POST /auth/register` | Public | Register a company user with a hashed password. Public registration always creates `user`, never `admin`. | Verified: `201` |
| `POST /auth/login` | Public, rate limited | Validate credentials and return a Bearer access token. | Verified: `200` |
| `GET /auth/me` | User/Admin | Return the authenticated user ID and type. | Verified: `200` |

## Simulation request APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `POST /requests/` | User | Upload an authorized employee CSV and create a pending simulation request. Creates/reuses company employee records. | Verified with a real multipart CSV: `201` |
| `GET /requests/my` | User | List only the authenticated company's simulation requests. | Verified: `200` |

Required CSV columns are `employee_id`, `name`, `email`, `department`, and `job_role`. Optional columns are `phone`, `location`, and `preferred_language`. The upload is limited to 5 MB and 1,000 valid employees.

## Admin review APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `GET /admin/requests` | Admin | List all requests, optionally filtered by `PENDING`, `APPROVED`, `REJECTED`, or `NEEDS_REVISION`. | Verified: `200` |
| `GET /admin/requests/{request_id}` | Admin | Return request details and its uploaded employee rows. | Verified: `200` |
| `PATCH /admin/requests/{request_id}/approve` | Admin | Change a pending request to `APPROVED`. | Verified: `200` |
| `PATCH /admin/requests/{request_id}/reject` | Admin | Change a pending request to `REJECTED`; accepts a review reason. | Verified: `200` |
| `PATCH /admin/requests/{request_id}/revision` | Admin | Change a pending request to `NEEDS_REVISION`; accepts a review reason. | Verified: `200` |

Only requests currently in `PENDING` can be reviewed. Re-review attempts return `409`.

## Execution APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `POST /executions/{request_id}/launch` | Admin | Create an execution and one result per employee, then enqueue the control job. Supports `EMAIL`/`SMS`, `ASSESSMENT`/`ADAPTIVE`, and dry-run mode. | Verified: `201`; Redis enqueue mocked |
| `GET /executions/` | Admin | Paginated execution list with optional status and request filters. | Verified: `200` |
| `GET /executions/{execution_id}` | Admin | Return one execution and its status/counters. | Verified: `200` |
| `GET /executions/{execution_id}/employees` | Admin | Return all employee results for an execution. | Verified: `200` |
| `GET /executions/{execution_id}/events` | Admin | Return paginated behavior events across an execution. | Verified: `200` |
| `GET /executions/{execution_id}/employees/{result_id}/events` | Admin | Return paginated behavior events for one employee result. | Verified: `200` |
| `POST /executions/{execution_id}/retry` | Admin | Requeue failed generation/email work using the saved execution configuration. | Verified: `200`; Redis enqueue mocked |

Launch requires an approved, authorized request with matching employee counts and no active execution. Live launch/retry requires Redis and the RQ workers.

## Email tracking and employee interaction APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `GET /track/{token}` | Public token | Record a simulated email-link click, update outcome, and add `LINK_CLICKED`. Hidden from OpenAPI. | Verified: `200` |
| `GET /open/{token}` | Public token | Return a 1×1 GIF, record first email open, and add `EMAIL_OPENED`. Hidden from OpenAPI. | Verified: `200` |
| `POST /employee/report/{token}` | Public token | Record that the employee reported phishing and recalculate the outcome. | Verified: `200` |
| `POST /employee/training/{token}` | Public token | Idempotently record a `TRAINING_VIEWED` event. | Verified: `200` |
| `POST /employee/submit/{token}` | Public token | Record simulated data submission and recalculate the outcome. No real sensitive data is accepted. | Verified: `200` |
| `GET /email-replies/{result_id}` | Owning User/Admin | Search IMAP for a reply from the expected employee that references the simulation Message-ID. | Guard verified: ineligible dry run returned `409`; live IMAP unavailable |

Reply checks require a sent, non-dry-run email execution with `email_delivered=true`. Auto-replies are rejected. Required live variables are `IMAP_HOST`, `IMAP_USERNAME`, and `IMAP_PASSWORD`.

## Employee reporting APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `GET /employees/` | User/Admin JWT | Paginated company-scoped employee list and simulation counts. | Verified: `200` |
| `GET /employees/analytics` | User/Admin JWT | Company dashboard totals and security behavior analytics. | Verified: `200` |
| `GET /employees/{employee_id}/report` | User/Admin JWT | Individual employee history/report, scoped to the JWT's company. | Verified: `200` |
| `GET /employees/{employee_id}/vulnerability-profile` | User/Admin JWT | Derived vulnerability profile and risk indicators for a company employee. | Verified: `200` |

These services scope queries by `current_user.user_id`; a company cannot request another company's employee record.

## Internal simulated SMS APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `POST /sms/admin/executions/{execution_id}/employees/{result_id}/invitation` | Admin | Generate/rotate a one-time invitation for an eligible simulated SMS result. Only the token hash is stored. | Verified: `200` |
| `POST /sms/session/exchange` | Public invitation | Consume the invitation once and return a 30-minute SMS-session JWT. | Verified: `200` |
| `GET /sms/inbox` | SMS session | Return the employee's single simulated inbox message. | Verified: `200` |
| `POST /sms/{sms_id}/view` | SMS session | Idempotently record SMS viewing and `SMS_VIEWED`. | Verified: `200` |
| `POST /sms/{sms_id}/click` | SMS session | Record the training-link click and `SMS_CLICKED`. | Verified: `200` |
| `POST /sms/{sms_id}/report` | SMS session | Record phishing reporting and `SMS_REPORTED`. | Verified: `200` |

These APIs simulate the employee SMS experience inside AegisPhish. They do not send a carrier SMS.

## TextBee real-SMS APIs

| Method and path | Access | Purpose | Audit status |
|---|---|---|---|
| `POST /textbee/simulations/{result_id}/send` | Admin | Send a real SMS through TextBee and create a conversation/message audit trail. Dry runs are rejected. | Verified: `200`; TextBee network call mocked |
| `GET /textbee/simulations/{result_id}/messages` | Admin | List inbound and outbound messages for the result. | Verified: `200` |
| `POST /textbee/webhook` | Signed webhook | Validate the timestamped HMAC signature, deduplicate delivery, record delivery state/replies, opt-outs, and optional safe AI reply scheduling. | Verified with real HMAC signature: `200`; external delivery mocked |

Live TextBee requires `TEXTBEE_API_KEY`, `TEXTBEE_DEVICE_ID`, and `TEXTBEE_WEBHOOK_SECRET`.

## Socket.IO real-time layer

`backend.app.socket_app` wraps the FastAPI application with Socket.IO. This is not an OpenAPI HTTP endpoint.

- Connection authentication uses the short-lived SMS-session JWT.
- A valid employee joins room `employee:{result_id}`.
- `publish_employee_event()` publishes through Redis to that room.
- Redis must be available for the `AsyncRedisManager`.

Socket.IO live connectivity was not tested because Redis/Docker was unavailable.

## Live integration readiness on 18 November 2026

Only presence/availability was checked; secret values were never printed.

| Integration | Configuration/runtime status | Result |
|---|---|---|
| SQLite | Local and available | Verified through all database workflows |
| `SECRET_KEY` | Configured | JWT workflows verified |
| Redis/RQ | `REDIS_URL` absent; localhost Redis timed out; Docker Desktop not running | Live unavailable |
| SMTP email | SMTP host, username, password, sender and approved recipients configured | Configuration present; no real email sent during audit |
| IMAP reply tracking | Host, username and password missing | Live unavailable |
| Groq | API key configured | Configuration present; no paid/external model request made |
| TextBee | API key, device ID and webhook secret missing | Live unavailable |
| VoiceTTS | Independent local module | Tested separately by `backend.VoiceTTS.check` |

## What is working now

- All 36 HTTP routes import, validate, authenticate, execute their database logic, and serialize responses in the isolated integration audit.
- Full register/login/JWT flow works.
- CSV request submission and company employee creation work.
- Admin approve/reject/revision workflows work.
- Execution creation and retry logic work when queue enqueue succeeds.
- Email open/click/report/training/submission event recording works.
- Company analytics, reports, and vulnerability profiles work.
- Internal SMS invitation, one-time exchange, inbox and behavior events work.
- TextBee API persistence, message history, and signed webhook processing work when delivery is accepted.
- No tested API returned an unexpected `500` response.

## What remains before a full live-system claim

1. Start Docker Desktop and Redis, then run the backend plus both RQ workers.
2. Run one approved dry-run EMAIL execution through the real Redis queues.
3. Send one authorized real email to an address in `APPROVED_RECIPIENTS` and verify SMTP delivery.
4. Configure IMAP and confirm the same employee's reply through `/email-replies/{result_id}`.
5. Configure TextBee and test one authorized device/number plus signed webhook delivery.
6. Test a real Groq generation request and document quota/failure behavior.
7. Test Socket.IO connection and room delivery with live Redis.

These are intentionally not performed by `api_check.py`, because they cause real external effects, consume quotas, or require credentials/devices.

## Running the live backend

With Docker Desktop running:

```powershell
docker compose up -d redis
docker compose up -d backend control-worker email-worker
docker compose ps
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

Stop services:

```powershell
docker compose down
```

Do not use `DOCS_ONLY=1` for normal execution. That setting intentionally skips database initialization and Redis connection for contract/audit use.
