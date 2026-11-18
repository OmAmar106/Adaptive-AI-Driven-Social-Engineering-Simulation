import unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
from pydantic import ValidationError

from backend.Employees.schemas import ColdStartTrainingRequest
from backend.Models.cold_start_service import (
    MODEL_INPUT_FEATURES,
    build_synthetic_profile,
    configured_model_path,
    recommend_training,
)
from backend.Adaptive.scenario_selector import (
    assign_assessment_scenarios,
    choose_assessment_channel,
)
from backend.Jobs.sms_tasks import build_sms_message
from backend.Utils.csv_validator import validate_employee_csv


class FakeUpload:
    filename = "test-employees.csv"

    def __init__(self, content: bytes):
        self.content = content

    async def read(self, _size: int):
        return self.content

    async def close(self):
        pass


VALID_PROFILE = {
    "employee_id": "EMP-001",
    "name": "Test Employee",
    "email": "employee@example.invalid",
    "department": "Finance",
    "job_role": "Analyst",
    "location": "Mumbai",
    "preferred_language": "en",
    "seniority_level": "Individual Contributor",
    "employment_type": "Permanent",
    "work_mode": "Hybrid",
    "handles_payments": True,
    "external_communication_level": "Medium",
    "privileged_system_access": False,
    "age": 32,
    "description": "Processes vendor invoices and communicates with suppliers.",
}


class ColdStartServiceTests(unittest.TestCase):
    def test_packaged_model_exists(self):
        self.assertTrue(configured_model_path().is_file())

    def test_schema_contains_all_model_inputs(self):
        validated = ColdStartTrainingRequest(**VALID_PROFILE).model_dump()
        self.assertTrue(set(MODEL_INPUT_FEATURES).issubset(validated))

    def test_recommendation_returns_ranked_probabilities(self):
        validated = ColdStartTrainingRequest(**VALID_PROFILE).model_dump()
        result = recommend_training(validated)
        self.assertEqual(
            result["recommended_initial_training_type"],
            result["ranking"][0]["scam_type"],
        )
        self.assertEqual(len(result["ranking"]), 6)
        self.assertAlmostEqual(
            sum(item["probability"] for item in result["ranking"]),
            1.0,
        )

    def test_age_validation_rejects_out_of_range_value(self):
        with self.assertRaises(ValidationError):
            ColdStartTrainingRequest(**{**VALID_PROFILE, "age": 12})

    def test_csv_employee_profile_is_complete_and_deterministic(self):
        employee = SimpleNamespace(
            id="request-employee-1",
            employee_id="EMP-001",
            department="Finance",
            job_role="Accounts Payable Analyst",
            location="Mumbai",
            preferred_language="en",
            description="This employee gets scammed when someone emails them hi for testing purpose.",
        )
        first = build_synthetic_profile(employee)
        second = build_synthetic_profile(employee)
        self.assertEqual(first, second)
        self.assertTrue(set(MODEL_INPUT_FEATURES).issubset(first))
        self.assertTrue(first["handles_payments"])
        self.assertEqual(first["description"], employee.description)

        assignment = assign_assessment_scenarios([employee])[employee.id]
        self.assertIn("Cold-start model selected", assignment["selection_reason"])
        self.assertTrue(assignment["selected_scenario"])
        self.assertTrue(assignment["selected_persuasion_technique"])

    def test_sample_csv_accepts_description(self):
        path = Path(__file__).parents[2] / "frontend" / "public" / "test-employees.csv"
        validation = validate_employee_csv(FakeUpload(path.read_bytes()))
        with self.assertRaises(StopIteration) as completed:
            validation.send(None)
        rows = completed.exception.value
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(rows[0]["email"], "pranayx17@gmail.com")
        self.assertEqual(
            rows[0]["description"],
            "This employee gets scammed when someone emails them hi for testing purpose.",
        )

    def test_automatic_channel_requires_all_phone_numbers_for_sms(self):
        employees = [SimpleNamespace(phone="+919999999999"), SimpleNamespace(phone=None)]
        channel, reason = choose_assessment_channel(employees)
        self.assertEqual(channel, "EMAIL")
        self.assertIn("no valid phone number", reason)

    @patch("backend.Adaptive.scenario_selector.recommend_scam_type")
    def test_automatic_channel_uses_model_majority(self, recommend):
        recommend.side_effect = ["delivery_shipping", "tech_support", "invoice_payment"]
        employees = [SimpleNamespace(phone="+919999999999") for _ in range(3)]
        channel, reason = choose_assessment_channel(employees)
        self.assertEqual(channel, "SMS")
        self.assertIn("2 of 3", reason)

    def test_sms_message_is_identified_as_authorized_training(self):
        message = build_sms_message(
            "Test Employee",
            "Urgent account security notification",
            "https://training.example/track/token",
        )
        self.assertIn("authorized security-awareness exercise", message)
        self.assertIn("https://training.example/track/token", message)


if __name__ == "__main__":
    unittest.main()
