from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from email.utils import parseaddr
from io import BytesIO
import re


class HTMLTextExtractor(HTMLParser):
    """Extract readable text from HTML email content."""

    def __init__(self):
        super().__init__()
        self.text_parts=[]

    def handle_data(self, data):
        text=data.strip()
        if text:
            self.text_parts.append(text)

    def get_text(self):
        return " ".join(self.text_parts)


def extract_body(message):
    """Extract plain text from multipart or HTML emails."""

    plain_text=[]
    html_text=[]
    parts=message.walk() if message.is_multipart() else [message]

    for part in parts:
        if part.get_content_disposition()=="attachment":
            continue
        content_type = part.get_content_type()
        if content_type not in("text/plain","text/html"):
            continue

        try:
            content=part.get_content()
        except Exception:
            continue

        if not isinstance(content,str):
            continue

        if content_type=="text/plain":
            plain_text.append(content)

        elif content_type=="text/html":
            extractor=HTMLTextExtractor()
            extractor.feed(content)
            html_text.append(extractor.get_text())

    if plain_text:
        return "\n".join(plain_text)

    return "\n".join(html_text)


def parse_email(raw_content: bytes):
    """Parse raw email bytes and return standardized email information."""

    if not raw_content:
        raise ValueError("Email content cannot be empty.")

    message=BytesParser(policy=policy.default).parsebytes(raw_content)

    sender=parseaddr(message.get("From", ""))[1]

    reply_to=parseaddr(message.get("Reply-To", ""))[1]

    email_data={
        "sender":sender,
        "reply_to":reply_to,
        "recipient":message.get("To",""),
        "subject":message.get("Subject",""),
        "date":message.get("Date",""),
        "message_id":message.get("Message-ID",""),
        "return_path":message.get("Return-Path",""),
        "authentication_results":message.get("Authentication-Results",""),
        "body": extract_body(message)
    }

    return email_data


def parse_pasted_email(content: str):
    """Accept either complete email headers + body or plain pasted email text."""

    if not content or not content.strip():
        raise ValueError("Please provide email content.")

    raw_content=content.encode("utf-8")

    has_headers=bool(
        re.search(
            r"(?im)^(From|To|Subject|Date|Reply-To):",
            content
        )
    )

    if has_headers:
        return parse_email(raw_content)

    return {
        "sender":"",
        "reply_to":"",
        "recipient":"",
        "subject":"",
        "date":"",
        "message_id":"",
        "return_path":"",
        "authentication_results":"",
        "body":content.strip()
    }