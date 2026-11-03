import re
from html import unescape

def clean_text(text: str)->str:
    if not text:
        return ""

    text=unescape(text)
    text=re.sub(r"\s+", " ", text)
    return text.strip()

def preprocess_email(email_data: dict)->dict:
    processed=email_data.copy()

    processed["subject"]=clean_text(
        email_data.get("subject","")
    )
    processed["body"]=clean_text(
        email_data.get("body","")
    )
    processed["sender"]=(
        email_data.get("sender","").strip().lower()
    )
    processed["reply_to"]=(
        email_data.get("reply_to","").strip().lower()
    )
    return processed