import unittest
from types import SimpleNamespace

from backend.Executions.outcome_service import update_employee_outcome


class OutcomePriorityTests(unittest.TestCase):
    def test_priority_and_delivery_boundary(self):
        result = SimpleNamespace(
            simulated_data_submitted=False,
            link_clicked=False,
            email_replied=False,
            reported_phishing=False,
            email_opened=False,
            email_delivered=False,
            outcome="PENDING",
        )
        self.assertEqual(update_employee_outcome(result), "PENDING")
        result.email_delivered = True
        self.assertEqual(update_employee_outcome(result), "BASELINE")
        result.email_opened = True
        self.assertEqual(update_employee_outcome(result), "LOW")
        result.reported_phishing = True
        self.assertEqual(update_employee_outcome(result), "POSITIVE")
        result.link_clicked = True
        self.assertEqual(update_employee_outcome(result), "HIGH")
        result.simulated_data_submitted = True
        self.assertEqual(update_employee_outcome(result), "CRITICAL")

    def test_sms_view_and_delivery(self):
        result = SimpleNamespace(
            simulated_data_submitted=False,
            link_clicked=False,
            email_replied=False,
            reported_phishing=False,
            email_opened=False,
            email_delivered=None,
            outcome="PENDING",
        )
        self.assertEqual(update_employee_outcome(result, sms_delivered=True), "BASELINE")
        self.assertEqual(update_employee_outcome(result, sms_viewed=True), "LOW")


if __name__ == "__main__":
    unittest.main()
