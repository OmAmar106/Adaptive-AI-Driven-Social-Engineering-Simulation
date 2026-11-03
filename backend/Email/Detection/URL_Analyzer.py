import ipaddress
import re
from html import unescape
from urllib.parse import urlsplit,unquote

SHORTENED_DOMAINS={"bit.ly","tinyurl.com","t.co","is.gd","cutt.ly","rb.gy","ow.ly","buff.ly","shorturl.at","rebrand.ly","lnkd.in","soo.gd",}
SUSPICIOUS_EXTENSIONS={".exe",".scr",".bat",".cmd",".com",".js",".vbs",".ps1",".msi",".hta",".jar",}
DANGEROUS_SCHEMES={"javascript","data","file","vbscript",}
STANDARD_PORTS={80,443}

def add_finding(findings,code,severity,message):
    """Add a structured security finding."""
    findings.append({
        "code":code,
        "severity":severity,
        "message":message
    })

def get_domain(hostname):
    """Normalize a hostname for comparison. This does not determine the registered/root domain."""
    if not hostname:
        return ""
    hostname=hostname.lower().rstrip(".")
    try:
        hostname=hostname.encode("idna").decode("ascii")
    except UnicodeError:
        return ""
    
    return hostname

def is_ip_address(hostname):
    """Check whether a hostname is an IPv4 or IPv6 address."""
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False

def is_shortened_url(hostname):
    """Check whether the hostname belongs to a known URL shortener."""
    hostname=get_domain(hostname)
    return hostname in SHORTENED_DOMAINS

def analyze_url(url):
    """Perform static security analysis on a single URL. Does not open, visit, or download anything from the URL."""
    if not isinstance(url, str) or not url.strip():
        return {
            "url":str(url),
            "valid":False,
            "hostname":"",
            "is_suspicious":True,
            "findings":[{
                "code":"EMPTY_URL",
                "severity":"high",
                "message":"URL is empty or invalid."
            }]
        }

    original_url=url.strip()
    cleaned_url=unescape(original_url)
    findings=[]

    if any(ord(char)<32 or ord(char)==127 for char in cleaned_url):
        add_finding(
            findings,
            "CONTROL_CHARACTERS",
            "medium",
            "URL contains unusual control characters."
        )

    if any(char.isspace() for char in cleaned_url):
        add_finding(
            findings,
            "URL_WHITESPACE",
            "low",
            "URL contains whitespace."
        )

    if len(cleaned_url)>200:
        add_finding(
            findings,
            "LONG_URL",
            "low",
            "URL is unusually long."
        )

    decoded_url=unquote(cleaned_url)
    if re.search(r"%[0-9a-fA-F]{2}",cleaned_url):
        add_finding(
            findings,
            "URL_ENCODING",
            "low",
            "URL contains percent-encoded characters."
        )

    if unquote(decoded_url)!=decoded_url:
        add_finding(
            findings,
            "DOUBLE_ENCODING",
            "medium",
            "URL contains multiple layers of percent encoding."
        )

    try:
        parsed=urlsplit(cleaned_url)
        scheme=parsed.scheme.lower()
        hostname=parsed.hostname

    except ValueError:
        parsed=None
        scheme=""
        hostname=None

    if parsed is None:
        add_finding(
            findings,
            "MALFORMED_URL",
            "high",
            "URL could not be parsed correctly."
        )

        return{
            "url":original_url,
            "valid":False,
            "hostname":"",
            "is_suspicious":True,
            "findings":findings
        }

    if scheme in DANGEROUS_SCHEMES:
        add_finding(
            findings,
            "DANGEROUS_SCHEME",
            "high",
            f"URL uses a potentially dangerous scheme: {scheme}."
        )

    elif scheme not in {"http", "https"}:
        add_finding(
            findings,
            "UNSUPPORTED_SCHEME",
            "medium",
            f"URL uses an unsupported scheme: {scheme or 'missing'}."
        )

    if not hostname:
        add_finding(
            findings,
            "MISSING_HOSTNAME",
            "high",
            "URL does not contain a valid hostname."
        )

        return{
            "url":original_url,
            "valid":False,
            "hostname":"",
            "is_suspicious":True,
            "findings":findings
        }

    hostname=get_domain(hostname)

    if not hostname:
        add_finding(
            findings,
            "INVALID_HOSTNAME",
            "high",
            "Hostname could not be normalized."
        )

        return{
            "url":original_url,
            "valid":False,
            "hostname":"",
            "is_suspicious":True,
            "findings":findings
        }

    if is_ip_address(hostname):
        add_finding(
            findings,
            "IP_BASED_URL",
            "medium",
            "URL uses an IP address instead of a domain name."
        )

    if is_shortened_url(hostname):
        add_finding(
            findings,
            "SHORTENED_URL",
            "medium",
            "URL uses a known URL shortening service."
        )

    if scheme=="http":
        add_finding(
            findings,
            "NO_HTTPS",
            "low",
            "URL does not use HTTPS."
        )

    if parsed.username is not None or parsed.password is not None:
        add_finding(
            findings,
            "URL_USERINFO",
            "high",
            "URL contains user information before the hostname."
        )

    try:
        port=parsed.port
        if port is not None and port not in STANDARD_PORTS:
            add_finding(
                findings,
                "UNUSUAL_PORT",
                "low",
                f"URL uses a non-standard web port: {port}."
            )

    except ValueError:
        add_finding(
            findings,
            "INVALID_PORT",
            "medium",
            "URL contains an invalid port."
        )

    if any(label.startswith("xn--") for label in hostname.split(".")):
        add_finding(
            findings,
            "PUNYCODE_DOMAIN",
            "medium",
            "Hostname contains an internationalized punycode label."
        )

    if len(hostname.split("."))>5:
        add_finding(
            findings,
            "MANY_SUBDOMAINS",
            "low",
            "Hostname contains an unusually large number of subdomains."
        )

    path = parsed.path.lower()
    if any(path.endswith(ext) for ext in SUSPICIOUS_EXTENSIONS):
        add_finding(
            findings,
            "SUSPICIOUS_FILE_EXTENSION",
            "high",
            "URL points to a file type commonly abused in attacks."
        )

    if re.search(r"\.\./|%2e%2e",path,re.IGNORECASE):
        add_finding(
            findings,
            "PATH_TRAVERSAL_PATTERN",
            "medium",
            "URL contains a path traversal pattern."
        )

    return {
        "url":original_url,
        "valid":scheme in {"http","https"} and bool(hostname),
        "hostname":hostname,
        "is_suspicious":len(findings)>0,
        "findings":findings
    }

def analyze_urls(urls):
    """Analyze multiple URLs and return individual results."""
    if not urls:
        return []
    results=[]
    for url in urls:
        results.append(analyze_url(url))
    return results