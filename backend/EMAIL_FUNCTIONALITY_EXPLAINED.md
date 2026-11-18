# AegisPhish AI: Comprehensive Backend Email Functionality & Architecture Guide

This document provides a complete technical walkthrough of the **Email Functionality** in the AegisPhish AI backend. It details **what is working**, **what is happening**, **why it is happening**, and **where it is happening** in the codebase.

---

## 1. System Overview & Purpose

AegisPhish AI conducts controlled, authorized cognitive social engineering awareness simulations. Its email engine performs:

1. **Intelligent Attack Generation**: Generates customized phishing email templates tailored to target audiences and cognitive persuasion levers (Urgency, Authority, Suspicious Links, Data Requests, Reporting Awareness) using LLMs.
2. **Safe Delivery Pipeline**: Supports both non-intrusive **Dry-Run** mode (mock generation) and **Live SMTP Delivery** safeguarded by strict recipient allowlists.
3. **Multi-Stage Telemetry**: Tracks the entire kill-chain of simulated attacks:
   * **Delivery Status** (SMTP success/failure confirmation).
   * **Email Opens** (via an invisible 1x1 zero-cache tracking pixel).
   * **Link Clicks** (via unique 32-byte cryptographic redirect tokens).
   * **Simulated Credential / Data Submissions** (recording compromise without harvesting real passwords).
   * **Phishing Reporting** (recording proactive employee defense).
   * **Direct Email Replies** (via asynchronous IMAP mailbox inspection).
4. **Behavioral Telemetry & Scoring**: Converts actions into audit events and resolves overall employee simulation outcomes (`PENDING` → `OPENED` → `CLICKED` → `SUBMITTED` / `REPORTED`).

---

## 2. Code Architecture & Component Map ("Where It Is Happening")

| Component / Layer | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| **Email AI Generator** | [`backend/Email/Simulation/Email_Generator.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/Simulation/Email_Generator.py) | Calls the LLM with strict JSON schema to generate safe, realistic simulation copy with placeholders. |
| **Email SMTP Sender** | [`backend/Email/Simulation/Email_Sender.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/Simulation/Email_Sender.py) | Delivers live emails via TLS/STARTTLS with `APPROVED_RECIPIENTS` allowlist enforcement. |
| **Simulation Service** | [`backend/Email/Simulation/Simulate_Service.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/Simulation/Simulate_Service.py) | Lightweight interface to enqueue individual email jobs into Redis RQ. |
| **Click Tracking Router** | [`backend/Email/router.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/router.py) | Handles `GET /track/{token}`, updates click timestamps, and logs `LINK_CLICKED` events. |
| **Open Tracking Router** | [`backend/Email/open_tracking.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/open_tracking.py) | Handles `GET /open/{token}`, serves a 1x1 transparent GIF with no-cache headers, and logs `EMAIL_OPENED`. |
| **Reply Tracking Router** | [`backend/Email/reply_tracking.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Email/reply_tracking.py) | Handles `GET /email-replies/{result_id}`, inspects an IMAP mailbox for matching `In-Reply-To`/`References`. |
| **Employee Action Router** | [`backend/Executions/employee_router.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Executions/employee_router.py) | Endpoints for reporting phishing (`/report/{token}`), viewing training (`/training/{token}`), and submitting fake credentials (`/submit/{token}`). |
| **Campaign Execution Router** | [`backend/Executions/router.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Executions/router.py) | Admin endpoint (`POST /executions/{request_id}/launch`) validating authorization and kicking off campaign execution. |
| **Parent Execution Task** | [`backend/Jobs/execution_tasks.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Jobs/execution_tasks.py) | RQ task that assigns scenarios, batches emails by scenario, generates templates, and spawns individual email tasks. |
| **Child Email Task** | [`backend/Jobs/email_tasks.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Jobs/email_tasks.py) | RQ task handling one employee: replaces `{{employee_name}}`, generates tracking tokens, injects links, and sends/mocks the email. |
| **Status Reconciler** | [`backend/Jobs/execution_status.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Jobs/execution_status.py) | Computes overall campaign progress counters (`completed_count`, `failed_count`, status transitions). |
| **Outcome Evaluator** | [`backend/Executions/outcome_service.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Executions/outcome_service.py) | Deterministic state machine assigning the employee outcome based on recorded behavioral flags. |
| **Adaptive Scenario Selector** | [`backend/Adaptive/scenario_selector.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Adaptive/scenario_selector.py) | Distributes target employees across baseline or adaptive cognitive vulnerabilities. |
| **Database Models** | [`backend/Executions/models.py`](file:///c:/Users/asus/Desktop/Final%20Year%20Project/backend/Executions/models.py) | SQLAlchemy ORM definitions for executions, results, templates, tokens, and behavior events. |

---

## 3. End-to-End Simulation Lifecycle ("What Is Happening & Why")

```mermaid
sequenceDiagram
    autonumber
    actor Admin
    participant ExecRouter as backend/Executions/router.py
    participant DB as SQLite (auth.db)
    participant Redis as Redis RQ (Queues)
    participant WorkerParent as backend/Jobs/execution_tasks.py
    participant AI as backend/Email/Simulation/Email_Generator.py
    participant WorkerChild as backend/Jobs/email_tasks.py
    participant SMTP as backend/Email/Simulation/Email_Sender.py
    actor Employee
    participant Tracking as backend/Email/router.py & open_tracking.py
    participant Actions as backend/Executions/employee_router.py

    Admin->>ExecRouter: POST /executions/{request_id}/launch
    ExecRouter->>DB: Verify Request Approved & Authorized
    ExecRouter->>DB: Create SimulationExecution (QUEUED) & EmployeeSimulationResult rows
    ExecRouter->>Redis: Enqueue run_simulation_execution to 'simulation-control' queue
    
    Redis->>WorkerParent: Worker picks up run_simulation_execution
    WorkerParent->>WorkerParent: Check execution_mode (ASSESSMENT, ADAPTIVE, LEGACY)
    WorkerParent->>AI: Generate unique email templates for scenario groups
    AI-->>WorkerParent: Returns JSON {subject, body, persuasion_technique}
    WorkerParent->>DB: Save SimulationEmailTemplate rows
    WorkerParent->>Redis: Enqueue run_email_simulation per employee to 'emails' queue
    
    Redis->>WorkerChild: Worker picks up run_email_simulation
    WorkerChild->>DB: Fetch Employee, Template & create EmailTracking (32-byte token)
    WorkerChild->>WorkerChild: Replace {{employee_name}} and inject tracking links / pixel
    alt dry_run == True
        WorkerChild->>DB: Mark status = COMPLETED, email_delivered = None (Mocked)
    else dry_run == False
        WorkerChild->>SMTP: send_email(recipient, subject, body, message_id)
        SMTP->>SMTP: Check APPROVED_RECIPIENTS allowlist & send via TLS
        SMTP-->>WorkerChild: Delivered confirmation
        WorkerChild->>DB: Mark email_delivered = True, status = COMPLETED
    end

    Employee->>WorkerChild: Receives simulation email
    Employee->>Tracking: Opens Email -> GET /open/{token}
    Tracking->>DB: Sets email_opened = True, opened_at, logs EMAIL_OPENED event
    Tracking-->>Employee: Serves 1x1 transparent GIF (Cache-Control: no-cache)

    Employee->>Tracking: Clicks Link -> GET /track/{token}
    Tracking->>DB: Sets link_clicked = True, clicked_at, logs LINK_CLICKED event
    Tracking-->>Employee: Redirects to simulated landing page / educational portal

    alt Employee Submits Fake Data
        Employee->>Actions: POST /employee/submit/{token}
        Actions->>DB: Sets simulated_data_submitted = True (Outcome = SUBMITTED)
    else Employee Reports Phishing
        Employee->>Actions: POST /employee/report/{token}
        Actions->>DB: Sets reported_phishing = True (Outcome = REPORTED)
    end
```

---

## 4. Deep Dive Into Core Email Subsystems

### 4.1. Intelligent Email Generation
* **Where:** `backend/Email/Simulation/Email_Generator.py`
* **What is happening:**
  The `EmailGenerator.generate_email()` method prompts the configured LLM (`backend/Models/AI_model.py`, backed by Groq or local fine-tuned Qwen) using a strict JSON schema:
  ```json
  {
    "type": "object",
    "properties": {
      "subject": { "type": "string" },
      "body": { "type": "string" },
      "persuasion_technique": { "type": "string" }
    },
    "required": ["subject", "body", "persuasion_technique"]
  }
  ```
* **Why it happens:**
  * To ensure syntactic consistency, preventing broken templates or hallucinations.
  * To enforce compliance constraints: the prompt strictly instructs the AI:
    * *Address recipient using exact placeholder `{{employee_name}}` exactly once.*
    * *Include exact placeholder `[SIMULATION_LINK]` exactly once.*
    * *Never generate real URLs, never impersonate real organizations, and never ask for real passwords.*
* **Validation:** Post-processing asserts that `{{employee_name}}` and `[SIMULATION_LINK]` occur **exactly once** in the returned body; otherwise, a `ValueError` is raised and the template is rejected.

---

### 4.2. Delivery Engine & Allowlist Safety
* **Where:** `backend/Email/Simulation/Email_Sender.py`
* **What is happening:**
  `send_email(recipient, subject, body, *, message_id=None)` compiles a dual-alternative MIME email (HTML + Plaintext fallback using `html_to_text`) and connects to the SMTP server over TLS/STARTTLS.
* **Why it happens & Safety Guardrails:**
  * **Recipient Allowlist (`APPROVED_RECIPIENTS`):** Before dialing SMTP, `recipient.lower()` is checked against `os.getenv("APPROVED_RECIPIENTS")`. If an address is not explicitly whitelisted, execution immediately raises:
    ```python
    raise PermissionError("Recipient is not in the approved recipient list.")
    ```
    This completely eliminates accidental live phishing emails being sent to unintended external recipients.
  * **Message-ID Correlation:** A custom RFC-5322 header is stamped on every email:
    ```python
    message_id = f"<simulation.{result_id}@aegisphish.local>"
    ```
    This unique header allows the platform to correlate subsequent direct email replies without relying on recipient address matching alone.

---

### 4.3. Link Click & Landing Page Tracking
* **Where:** `backend/Email/router.py` (`GET /track/{token}`)
* **What is happening:**
  1. The token is looked up in `email_tracking` with row-level locking (`with_for_update()`).
  2. If found, `tracking.count` is incremented.
  3. If `result.link_clicked` is `False`, it marks `result.link_clicked = True`, records `clicked_at = datetime.now(timezone.utc)`, and logs a `LINK_CLICKED` behavioral event.
  4. Calls `update_employee_outcome(result)`.
* **Why it happens:**
  Captures when a user takes the bait. Row-level locking guarantees that concurrent link clicks (e.g. email scanners pre-fetching links or user double-clicking) do not produce duplicate database events or race conditions.

---

### 4.4. Open Tracking (Zero-Cache Invisible Pixel)
* **Where:** `backend/Email/open_tracking.py` (`GET /open/{token}`)
* **What is happening:**
  1. Injected at the bottom of the email HTML:
     ```html
     <img src="https://api.../open/<token>" width="1" height="1" alt="" style="display:none;">
     ```
  2. When the email client renders the HTML, it requests the image.
  3. The server marks `result.email_opened = True`, records `opened_at`, and appends an `EMAIL_OPENED` event.
  4. Returns a 1x1 transparent GIF (`R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=`) with explicit HTTP headers:
     ```http
     Cache-Control: no-store, no-cache, must-revalidate
     Pragma: no-cache
     Content-Type: image/gif
     ```
* **Why it happens:**
  Aggressive no-cache headers force mail clients and intermediate proxies to fetch the image from the server on every open rather than serving it from a local disk cache.

---

### 4.5. Out-of-Band Phishing Reporting & Simulated Submissions
* **Where:** `backend/Executions/employee_router.py`
* **What is happening:**
  * **Phishing Reported (`POST /employee/report/{token}`):** Triggered when an employee reports the simulated email using an Outlook/Gmail reporting add-in or simulated banner button. It records `reported_phishing = True`, `reported_at`, logs `PHISHING_REPORTED`, and updates the outcome to `REPORTED`.
  * **Simulated Data Submission (`POST /employee/submit/{token}`):** Triggered when an employee enters credentials on the simulated landing page. It records `simulated_data_submitted = True`, logs `SIMULATED_DATA_SUBMITTED`, and updates the outcome to `SUBMITTED`. Real passwords are never accepted or stored.
  * **Training Viewed (`POST /employee/training/{token}`):** Triggered when an employee accesses the remediation training debrief. Logs `TRAINING_VIEWED`.

---

### 4.6. Automated IMAP Reply Tracking
* **Where:** `backend/Email/reply_tracking.py` (`GET /email-replies/{result_id}`)
* **What is happening:**
  1. Authenticates against the corporate mailbox via IMAP (`IMAP_HOST`, `IMAP_PORT`, `IMAP_USERNAME`, `IMAP_PASSWORD`).
  2. Searches for messages containing `In-Reply-To` or `References` headers matching:
     ```text
     <simulation.{result_id}@aegisphish.local>
     ```
  3. Inspects candidate headers using `is_employee_reply()`:
     * Verifies `From` header matches `employee.email`.
     * Rejects automated system responses: checks that `Auto-Submitted` is `"no"` and that `X-Autoreply` or `X-Autorespond` headers are absent.
* **Why it happens:**
  Evaluates conversational phishing resilience (e.g. CEO fraud / wire transfer bait) where attackers engage targets over email conversations rather than sending links.

---

### 4.7. Outcome Evaluation Hierarchy
* **Where:** `backend/Executions/outcome_service.py`
* **Logic:**
  ```python
  def update_employee_outcome(result: EmployeeSimulationResult) -> str:
      if result.simulated_data_submitted:
          result.outcome = "SUBMITTED"
      elif result.link_clicked:
          result.outcome = "CLICKED"
      elif result.reported_phishing:
          result.outcome = "REPORTED"
      elif result.email_opened:
          result.outcome = "OPENED"
      else:
          result.outcome = "PENDING"
      return result.outcome
  ```
* **Why this precedence exists:**
  Submitting credentials is the highest severity compromise (`SUBMITTED`), followed by link clicks (`CLICKED`). Proactive reporting is rewarded (`REPORTED`), while opening an email without clicking remains low-risk informational telemetry (`OPENED`).

---

## 5. Database Schema & Relational Structure

```mermaid
erDiagram
    SimulationRequest ||--o{ SimulationExecution : launches
    SimulationExecution ||--o{ SimulationEmailTemplate : generates
    SimulationExecution ||--o{ EmployeeSimulationResult : contains
    SimulationEmailTemplate ||--o{ EmployeeSimulationResult : assigned_to
    EmployeeSimulationResult ||--|| EmailTracking : generates_token
    EmployeeSimulationResult ||--o{ EmployeeBehaviorEvent : logs

    SimulationExecution {
        string execution_id PK
        string request_id FK
        string status "QUEUED, RUNNING, COMPLETED, FAILED"
        string execution_mode "ASSESSMENT, ADAPTIVE, LEGACY"
        string channel "EMAIL"
        boolean dry_run
        int total_employees
        int completed_count
        int failed_count
        datetime started_at
        datetime completed_at
    }

    SimulationEmailTemplate {
        string template_id PK
        string execution_id FK
        string scenario
        string persuasion_technique
        string subject
        text body
    }

    EmployeeSimulationResult {
        string result_id PK
        string execution_id FK
        string employee_id FK
        string email_template_id FK
        string status "QUEUED, RUNNING, COMPLETED, FAILED"
        boolean email_delivered
        boolean email_opened
        boolean link_clicked
        boolean simulated_data_submitted
        boolean reported_phishing
        string outcome "PENDING, OPENED, CLICKED, SUBMITTED, REPORTED"
        datetime opened_at
        datetime clicked_at
        datetime reported_at
    }

    EmailTracking {
        string token PK "32-byte URL-safe string"
        string result_id FK "Unique 1-to-1"
        int count "Total click requests"
    }

    EmployeeBehaviorEvent {
        string event_id PK
        string result_id FK
        string event_type "EMAIL_OPENED, LINK_CLICKED, SIMULATED_DATA_SUBMITTED, PHISHING_REPORTED, TRAINING_VIEWED"
        datetime occurred_at
        json event_metadata
    }
```

---

## 6. API Reference: Email & Tracking Endpoints

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :--- | :--- |
| `POST` | `/executions/{request_id}/launch` | **Admin Only** | Initiates an email simulation campaign for an approved request. |
| `GET` | `/executions/{execution_id}` | Authenticated | Retrieves campaign progress, counters, and execution status. |
| `GET` | `/executions/{execution_id}/results` | Authenticated | Lists all employee simulation results within a campaign. |
| `GET` | `/track/{token}` | Public (No Auth) | Records link click, marks `link_clicked = True`, updates outcome. |
| `GET` | `/open/{token}` | Public (No Auth) | Serves 1x1 tracking pixel, marks `email_opened = True`. |
| `POST` | `/employee/report/{token}` | Public (No Auth) | Marks phishing reported by employee, updates outcome to `REPORTED`. |
| `POST` | `/employee/submit/{token}` | Public (No Auth) | Marks simulated compromise, updates outcome to `SUBMITTED`. |
| `POST` | `/employee/training/{token}` | Public (No Auth) | Logs training module access. |
| `GET` | `/email-replies/{result_id}` | Authenticated | Inspects IMAP mailbox for real employee replies to simulation emails. |

---

## 7. Required Environment Configuration

The email subsystem reads configuration parameters from `.env`:

```env
# --- Application Base URL (Used for generating tracking links) ---
BACKEND_BASE_URL=http://localhost:8000

# --- SMTP Outbound Delivery ---
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-account@gmail.com
SMTP_PASSWORD=your-app-password
SENDER_EMAIL=security-simulation@aegisphish.local

# --- Safety Guardrail: Approved Recipient Whitelist (Comma-separated) ---
APPROVED_RECIPIENTS=analyst@company.com,target.tester@company.com

# --- IMAP Inbound Reply Tracking ---
IMAP_HOST=imap.gmail.com
IMAP_PORT=993
IMAP_USERNAME=your-account@gmail.com
IMAP_PASSWORD=your-app-password
IMAP_MAILBOX=INBOX

# --- Redis RQ Task Queue ---
REDIS_URL=redis://localhost:6379/0

# --- AI Model for Email Generation ---
GROQ_API_KEY=gsk_...
GROQ_MODEL=openai/gpt-oss-20b
```

---

## 8. Summary of What Is Working

1. **AI Synthesis**: Generates clean, realistic phishing email subject lines and bodies targeting specific cognitive vulnerabilities while respecting security guardrails (`{{employee_name}}` and `[SIMULATION_LINK]` placeholders).
2. **Asynchronous Processing**: Uses Redis RQ (`simulation-control` and `emails` queues) so campaign launches never block HTTP request threads.
3. **Allowlist Containment**: Strictly blocks any email from reaching unapproved email addresses during live runs.
4. **Dry-Run Mode**: Allows testing full generation and workflow logic without sending real emails.
5. **Real-time Telemetry**:
   * Open tracking via zero-cache GIF.
   * Click tracking with row-level locks.
   * Fake credential submission detection without storing sensitive inputs.
   * Phishing reporting logging.
   * Out-of-office resistant IMAP reply detection.
6. **Immutable Audit Trails**: Every behavior is stamped into `employee_behavior_events` for executive analytics and resilience score calculation.
