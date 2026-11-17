# TextBee SMS simulation setup

TextBee sends SMS through a registered Android device and SIM. Create an account at [TextBee](https://app.textbee.dev), install the Android app on the sender phone, register the device, enable its SMS gateway, and create an API key.

Add these values to `backend/.env`:

```dotenv
TEXTBEE_API_KEY=your_textbee_api_key
TEXTBEE_DEVICE_ID=optional_specific_device_id
TEXTBEE_WEBHOOK_SECRET=a_private_secret_at_least_20_characters_long
```

Run the normal API with Redis for authenticated admin endpoints. The send endpoint is `POST /textbee/simulations/{result_id}/send`, with a JSON body containing `message`, `auto_reply`, and optionally `device_id`. It only sends for an approved, authorized, non-dry-run simulation whose employee has a phone number.

For receiving replies and delivery reports, run the lightweight webhook service:

```powershell
& "C:\Users\Kshi2\AppData\Local\Programs\Python\Python314\python.exe" -m uvicorn backend.WhatsApp.webhook_app:app --host 127.0.0.1 --port 8002
```

Expose the existing port 8002 through ngrok, then create a TextBee webhook with this delivery URL:

```text
https://YOUR_NGROK_HOST/textbee/webhook
```

Select `MESSAGE_RECEIVED`, `MESSAGE_SENT`, `MESSAGE_DELIVERED`, and `MESSAGE_FAILED`, and enter the exact `TEXTBEE_WEBHOOK_SECRET`. The endpoint verifies TextBee's timestamped HMAC signature and deduplicates deliveries using `idempotencyKey`.

`MESSAGE_RECEIVED` records the employee's text reply. When `auto_reply` is true, the Groq-backed simulation assistant decides whether to send a safe text response through the same TextBee device. `STOP`, `UNSUBSCRIBE`, and `OPT OUT` deactivate the conversation.

TextBee references: [sending SMS](https://textbee.dev/docs/sending-sms/sending-sms), [receiving SMS](https://textbee.dev/docs/receiving-sms), and [webhooks](https://textbee.dev/docs/webhooks).
