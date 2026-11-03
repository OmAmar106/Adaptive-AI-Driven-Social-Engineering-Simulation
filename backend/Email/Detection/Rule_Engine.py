URL_RULES={
    "DANGEROUS_SCHEME":{
        "rule_id":"R001",
        "severity":"high",
        "message":"Email contains a URL with a potentially dangerous scheme."
    },
    "URL_USERINFO":{
        "rule_id":"R002",
        "severity":"high",
        "message":"Email contains a URL that uses misleading user information."
    },
    "SUSPICIOUS_FILE_EXTENSION":{
        "rule_id":"R003",
        "severity":"high",
        "message":"Email contains a link to a potentially dangerous file type."
    },
    "IP_BASED_URL":{
        "rule_id":"R004",
        "severity":"medium",
        "message":"Email contains a URL that uses an IP address instead of a domain."
    },
    "SHORTENED_URL":{
        "rule_id":"R005",
        "severity":"medium",
        "message":"Email contains a shortened URL that hides its final destination."
    },
    "NO_HTTPS":{
        "rule_id":"R006",
        "severity":"low",
        "message":"Email contains a URL that does not use HTTPS."
    },
    "UNUSUAL_PORT":{
        "rule_id":"R007",
        "severity":"low",
        "message":"Email contains a URL using a non-standard port."
    },
    "PUNYCODE_DOMAIN":{
        "rule_id":"R013",
        "severity":"medium",
        "message":"Email contains a domain with a punycode label that may disguise its appearance."
    },
    "DOUBLE_ENCODING":{
        "rule_id":"R014",
        "severity":"medium",
        "message":"Email contains a URL with multiple layers of encoding."
    },
    "MALFORMED_URL":{
        "rule_id":"R015",
        "severity":"medium",
        "message":"Email contains a malformed URL."
    },
    "INVALID_HOSTNAME":{
        "rule_id":"R016",
        "severity":"medium",
        "message":"Email contains a URL with an invalid hostname."
    }
}

def create_finding(rule_id,severity,message,evidence=None):
    """Create a standardized rule finding."""
    return{
        "rule_id":rule_id,
        "severity":severity,
        "message":message,
        "evidence":evidence or {}
    }

def evaluate_url_rules(url_results):
    """Convert URL analyzer findings into rule engine findings."""
    findings=[]
    for url_result in url_results or []:
        for url_finding in url_result.get("findings",[]):
            code=url_finding.get("code","")
            rule=URL_RULES.get(code)
            if not rule:
                continue
            findings.append(
                create_finding(
                    rule_id=rule["rule_id"],
                    severity=rule["severity"],
                    message=rule["message"],
                    evidence={
                        "url":url_result.get("url", ""),
                        "hostname":url_result.get("hostname", ""),
                        "indicator":code
                    }
                )
            )
    return findings

def evaluate_sender_rules(features):
    """Evaluate sender-related indicators."""
    findings=[]
    if features.get("reply_to_mismatch",0):
        findings.append(
            create_finding(
                rule_id="R008",
                severity="high",
                message=(
                    "The sender address and Reply-To address "
                    "belong to different domains."
                ),
                evidence={
                    "sender_domain": features.get("sender_domain", ""),
                    "reply_to_domain": features.get("reply_to_domain", "")
                }
            )
        )
    return findings

def evaluate_content_rules(features):
    """Evaluate psychological and language-related indicators."""
    findings=[]
    urgency_count=features.get("urgency_count", 0)
    threat_count=features.get("threat_count", 0)
    authority_count=features.get("authority_count", 0)

    if urgency_count>=3:
        findings.append(
            create_finding(
                rule_id="R009",
                severity="medium",
                message=(
                    "Email uses multiple urgency-related words "
                    "to encourage immediate action."
                ),
                evidence={
                    "urgency_count": urgency_count
                }
            )
        )

    if threat_count>=1:
        findings.append(
            create_finding(
                rule_id="R010",
                severity="medium",
                message=(
                    "Email contains threat-related language "
                    "that may pressure the recipient."
                ),
                evidence={
                    "threat_count": threat_count
                }
            )
        )

    if authority_count>=2:
        findings.append(
            create_finding(
                rule_id="R011",
                severity="low",
                message=(
                    "Email uses multiple authority-related terms "
                    "to influence the recipient."
                ),
                evidence={
                    "authority_count": authority_count
                }
            )
        )
    return findings


def evaluate_combination_rules(features,url_results,findings):
    combined_findings=[]
    urgency_count=features.get("urgency_count",0)
    threat_count=features.get("threat_count",0)
    has_shortened_url=any(finding.get("indicator")=="SHORTENED_URL"
        for finding in [
            item.get("evidence",{}) for item in findings
        ]
    )

    if urgency_count>=2 and threat_count>=1 and has_shortened_url:
        combined_findings.append(
            create_finding(
                rule_id="R012",
                severity="high",
                message=(
                    "Email combines urgency, threat-related language, "
                    "and a shortened URL. This combination may indicate "
                    "a social-engineering attempt."
                ),
                evidence={
                    "urgency_count":urgency_count,
                    "threat_count":threat_count,
                    "shortened_url_present":True
                }
            )
        )
    return combined_findings


def evaluate_rules(features,url_results=None):
    if not isinstance(features,dict):
        raise TypeError("Features must be provided as a dictionary.")

    if url_results is None:
        url_results=[]

    if not isinstance(url_results,list):
        raise TypeError("URL results must be provided as a list.")

    findings=[]
    findings.extend(evaluate_url_rules(url_results))
    findings.extend(evaluate_sender_rules(features))
    findings.extend(evaluate_content_rules(features))
    findings.extend(
        evaluate_combination_rules(
            features,
            url_results,
            findings
        )
    )
    return findings