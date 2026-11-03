import re
import ipaddress
from urllib.parse import urlparse
from collections import Counter
URGENCY_KEYWORDS={
    "urgent","immediately","asap","deadline","expire", "expired", "suspended", "suspension","limited time","act now","within 24 hours","final notice","immediate action"
}

AUTHORITY_KEYWORDS={
    "administrator","admin","manager","ceo","director","hr department","it department","security team","official","compliance","supervisor","executive"
}

THREAT_KEYWORDS={
    "blocked","terminated","penalty","suspended","unauthorized","legal action","account closure","lose access","security breach"
}

REWARD_KEYWORDS={
    "winner","won","reward","prize","bonus","free gift","congratulations","claim now","cashback","exclusive offer"
}

SHORTENED_DOMAINS={
    "bit.ly","tinyurl.com","t.co","is.gd","cutt.ly","shorturl.at","rebrand.ly"
}

def extract_urls(email_data: dict)->list:
    body = email_data.get("body", "")
    url_pattern = r'https?://[^\s<>"\']+'
    urls = re.findall(url_pattern, body, re.IGNORECASE)
    return list(set(urls))

def extract_url_features(urls: list)->dict:

    url_count=len(urls)
    ip_url_count=0
    shortened_url_count=0
    suspicious_url_count=0
    https_count=0
    for url in urls:
        try:
            parsed=urlparse(url)
            domain=parsed.hostname
            if not domain:
                suspicious_url_count+=1
                continue
            if parsed.scheme.lower()=="https":
                https_count+=1

            try:
                ipaddress.ip_address(domain)
                ip_url_count+=1
            except ValueError:
                pass

            if domain.lower() in SHORTENED_DOMAINS:
                shortened_url_count+=1

            if (
                "@" in url
                or len(url) > 150
                or parsed.username is not None
                or parsed.password is not None
            ):
                suspicious_url_count+=1

        except Exception:
            suspicious_url_count+=1

    return {
        "url_count":url_count,
        "ip_url_count":ip_url_count,
        "shortened_url_count":shortened_url_count,
        "suspicious_url_count":suspicious_url_count,
        "https_url_count":https_count
    }

def extract_sender_features(email_data: dict)->dict:
    sender=email_data.get("sender","").lower()
    reply_to=email_data.get("reply_to", "").lower()
    sender_domain=(
        sender.split("@")[-1]
        if "@" in sender else ""
    )
    reply_to_domain=(
        reply_to.split("@")[-1]
        if "@" in reply_to else ""
    )
    reply_to_mismatch=int(
        bool(sender_domain and reply_to_domain) and sender_domain != reply_to_domain
    )

    return {
        "sender_domain":sender_domain,
        "reply_to_domain":reply_to_domain,
        "reply_to_mismatch":reply_to_mismatch,
        "has_sender":int(bool(sender)),
        "has_reply_to":int(bool(reply_to))
    }

def count_keywords(text: str, keywords: set)->int:
    text=text.lower()
    return sum(
        len(re.findall(r'(?<!\w)'+re.escape(keyword)+r'(?!\w)',text))
        for keyword in keywords
    )


def extract_text_features(email_data: dict)->dict:
    subject=email_data.get("subject","")
    body=email_data.get("body", "")
    text=subject+" "+body
    words=re.findall(r'\b\w+\b', text)
    return {
        "word_count":len(words),
        "subject_length":len(subject),
        "body_length":len(body),
        "exclamation_count":text.count("!"),
        "uppercase_word_count":sum(
            1 for word in words
            if len(word) > 1 and word.isupper()
        ),
        "suspicious_keyword_count":(count_keywords(text,URGENCY_KEYWORDS)+count_keywords(text, THREAT_KEYWORDS)+count_keywords(text, REWARD_KEYWORDS))
    }

def extract_urgency_features(email_data: dict)->dict:
    text = (email_data.get("subject","")+" "+email_data.get("body",""))
    urgency_count=count_keywords(text,URGENCY_KEYWORDS)
    authority_count=count_keywords(text,AUTHORITY_KEYWORDS)
    threat_count=count_keywords(text,THREAT_KEYWORDS)
    reward_count=count_keywords(text,REWARD_KEYWORDS)
    return {
        "urgency_count":urgency_count,
        "authority_count":authority_count,
        "threat_count":threat_count,
        "reward_count":reward_count
    }

def extract_all_features(email_data: dict)->dict:
    urls=extract_urls(email_data)
    features={}
    features.update(extract_url_features(urls))
    features.update(extract_sender_features(email_data))
    features.update(extract_text_features(email_data))
    features.update(extract_urgency_features(email_data))
    return features