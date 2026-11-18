# Optional email reply detection

New simulation emails carry a stable Message-ID. Authenticated company users can check their own results; admins can check all results:

GET /email-replies/{result_id}
Authorization: Bearer <access_token>

Returns {"result_id": "...", "replied": true, "replied_at": "...", "source": "current_mailbox"}.

Configure IMAP_HOST, IMAP_USERNAME, IMAP_PASSWORD in the backend process environment (Docker uses the root .env). Optional: IMAP_PORT=993 and IMAP_MAILBOXES=INBOX,[Gmail]/Spam. Gmail Spam is searched automatically because simulation replies can be classified there. Use the mailbox receiving replies to SENDER_EMAIL and enable IMAP with provider-supported credentials/app password. No new dependencies or database migrations are required.

Checks run only when requested. The mailbox is opened read-only and headers are fetched without marking messages read. Bodies and credentials are never stored. Matching requires the employee From address and an exact original Message-ID in In-Reply-To or References. Standard Auto-Submitted automatic responses are excluded. This is header-based correlation, not cryptographic sender verification.

Only emails sent after this change support reliable matching. The first match is persisted, records an EMAIL_REPLIED behavior event, and changes the result outcome to REPLIED unless a higher-priority click or simulated submission already exists. A false result means no matching reply has been detected; deleted/moved replies, stripped threading headers, replies from another address, and automatic replies without identifying headers can affect results. Mailbox errors return 503 instead of falsely reporting no reply. Checks remain on demand rather than continuous.
