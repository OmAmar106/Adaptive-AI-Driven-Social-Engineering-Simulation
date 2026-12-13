from backend.Executions.models import EmployeeSimulationResult

def update_employee_outcome(
    result: EmployeeSimulationResult,
    *,
    sms_viewed: bool = False,
    sms_delivered: bool = False,
) -> str:
    """
    Calculate the employee's current outcome
    from recorded behavioral actions.
    """

    if result.simulated_data_submitted:
        result.outcome = "CRITICAL"
    elif result.link_clicked or result.email_replied:
        result.outcome = "HIGH"
    elif result.reported_phishing:
        result.outcome = "POSITIVE"
    elif result.email_opened or sms_viewed:
        result.outcome = "LOW"
    elif result.email_delivered or sms_delivered:
        result.outcome = "BASELINE"
    else:
        result.outcome = "PENDING"

    return result.outcome
