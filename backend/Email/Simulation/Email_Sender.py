import os
import re
import smtplib
import ssl
from html import unescape
from email.message import EmailMessage
from email.utils import parseaddr

def validate_email(email):
    if not isinstance(email, str):
        return False
    name,address=parseaddr(email)
    if address!=email.strip():
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",address))

def html_to_text(value: str) -> str:
    value = re.sub(r"(?i)<br\s*/?>", "\n", value)
    value = re.sub(r"(?i)</(p|div)>", "\n", value)
    value = re.sub(r"<[^>]+>", "", value)
    return unescape(value).strip()

def send_email(
    recipient,
    subject,
    body,
    *,
    message_id=None,
    authorization_verified=False,
):
    smtp_host=os.getenv("SMTP_HOST")
    smtp_port=int(os.getenv("SMTP_PORT", "587"))
    smtp_username=os.getenv("SMTP_USERNAME")
    smtp_password=os.getenv("SMTP_PASSWORD")
    sender_email=os.getenv("SENDER_EMAIL")
    approved_recipients={
        address.strip().lower()
        for address in os.getenv("APPROVED_RECIPIENTS", "").split(",")
        if address.strip()
    }
    if not all([
        smtp_host,
        smtp_username,
        smtp_password,
        sender_email
    ]):
        raise ValueError("SMTP configuration is incomplete.")
    if not validate_email(sender_email):
        raise ValueError("Invalid sender email address.")
    if not validate_email(recipient):
        raise ValueError("Invalid recipient email address.")
    if not subject.strip():
        raise ValueError("Email subject cannot be empty.")
    if not body.strip():
        raise ValueError("Email body cannot be empty.")
    if not authorization_verified and recipient.lower() not in approved_recipients:
        raise PermissionError("Recipient is not in the approved recipient list.")
    
    message=EmailMessage()
    message["From"]=sender_email
    message["To"]=recipient
    message["Subject"]=subject
    if message_id is not None:
        message["Message-ID"] = message_id
    message.set_content(html_to_text(body))
    message.add_alternative(body, subtype="html")
    context=ssl.create_default_context()

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(smtp_username, smtp_password)
        server.send_message(message)

    return {
        "success": True,
        "sender": sender_email,
        "recipient": recipient,
        "subject": subject,
        "message": "Email submitted successfully to the SMTP server."
    }

def main():
    recipient=input("Enter recipient email: ").strip()
    subject=input("Enter email subject: ").strip()
    print("\nEnter email body.")
    print("Type END on a separate line when finished:\n")
    body_lines=[]
    while True:
        line=input()
        if line.strip()=="END":
            break
        body_lines.append(line)
    body="\n".join(body_lines)
    try:
        result=send_email(
            recipient=recipient,
            subject=subject,
            body=body
        )
        print("\nSUCCESS!")
        print("Sender:",result["sender"])
        print("Recipient:",result["recipient"])
        print("Message:",result["message"])
    except Exception as error:
        print("\nEMAIL SENDING FAILED")
        print("Reason:",error)

if __name__ == "__main__":
    main()
