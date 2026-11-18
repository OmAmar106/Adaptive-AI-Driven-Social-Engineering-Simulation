from backend.Executions.models import EmployeeSimulationResult

def update_employee_outcome(
    result: EmployeeSimulationResult,
) -> str:
    """
    Calculate the employee's current outcome
    from recorded behavioral actions.
    """

    if result.simulated_data_submitted:
        result.outcome = "SUBMITTED"

    elif result.link_clicked:
        result.outcome = "CLICKED"

    elif result.email_replied:
        result.outcome = "REPLIED"

    elif result.reported_phishing:
        result.outcome = "REPORTED"

    elif result.email_opened:
        result.outcome = "OPENED"

    else:
        result.outcome = "PENDING"

    return result.outcome
