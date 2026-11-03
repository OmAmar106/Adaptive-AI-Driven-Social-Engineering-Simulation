SEVERITY_WEIGHTS={"critical":40,"high":25,"medium":15,"low":5}
RISK_THRESHOLDS={"low":(0,19),"medium":(20,44),"high":(45,74),"critical":(75,100)}

def get_risk_level(score):
    for risk_level,(minimum, maximum) in RISK_THRESHOLDS.items():
        if minimum<=score<=maximum:
            return risk_level
    return "critical" if score > 100 else "low"

def deduplicate_findings(findings):
    unique_rules={}
    for finding in findings:
        if not isinstance(finding,dict):
            raise TypeError("Each finding must be a dictionary.")

        rule_id=finding.get("rule_id")
        severity=finding.get("severity","").lower()
        if not rule_id:
            raise ValueError("Every finding must contain a rule_id.")
        if severity not in SEVERITY_WEIGHTS:
            raise ValueError(f"Unknown severity '{severity}' for rule {rule_id}.")
        if rule_id not in unique_rules:
            unique_rules[rule_id]={
                "rule_id":rule_id,
                "severity":severity,
                "message":finding.get("message", ""),
                "evidence":[],
                "occurrences":1
            }
            if finding.get("evidence"):
                unique_rules[rule_id]["evidence"].append(
                    finding["evidence"]
                )
        else:
            existing=unique_rules[rule_id]
            existing["occurrences"]+=1
            if(SEVERITY_WEIGHTS[severity]>SEVERITY_WEIGHTS[existing["severity"]]):
                existing["severity"]=severity
            if finding.get("evidence"):
                existing["evidence"].append(finding["evidence"])
    return list(unique_rules.values())

def calculate_score(unique_findings):
    breakdown=[]
    total_score=0
    for finding in unique_findings:
        severity=finding["severity"]
        points=SEVERITY_WEIGHTS[severity]
        total_score+=points
        breakdown.append({
            "rule_id":finding["rule_id"],
            "severity":severity,
            "points":points,
            "message":finding["message"],
            "evidence":finding["evidence"],
            "occurrences":finding["occurrences"]
        })
    final_score=min(total_score,100)
    return final_score,breakdown

def generate_risk_summary(risk_level,score):
    summaries={
        "low":"Few suspicious indicators were detected.",
        "medium":"Some suspicious indicators were detected. Further verification is recommended.",
        "high":"Multiple suspicious indicators were detected. Treat this email with caution.",
        "critical":"Numerous high-risk indicators were detected. Avoid interacting with this email until it is verified."
    }
    return {"risk_level":risk_level,"score":score,"summary":summaries[risk_level]}

def calculate_risk_score(findings):
    if not isinstance(findings,list):
        raise TypeError("Findings must be provided as a list.")

    unique_findings=deduplicate_findings(findings)
    score, breakdown=calculate_score(unique_findings)
    risk_level=get_risk_level(score)
    summary=generate_risk_summary(risk_level,score)
    return {
        "score":score,
        "risk_level":risk_level,
        "summary":summary["summary"],
        "total_findings":len(findings),
        "unique_rules_triggered":len(unique_findings),
        "duplicate_findings":len(findings)-len(unique_findings),
        "breakdown":breakdown
    }