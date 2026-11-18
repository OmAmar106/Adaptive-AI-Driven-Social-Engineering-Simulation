import unittest
from pydantic import ValidationError

from backend.Employees.schemas import ColdStartTrainingRequest
from backend.Models.cold_start_service import (
    MODEL_INPUT_FEATURES,
    configured_model_path,
    recommend_training,
)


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


if __name__ == "__main__":
    unittest.main()
