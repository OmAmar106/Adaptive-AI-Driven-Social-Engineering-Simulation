from pathlib import Path


SCENARIOS = (
    "urgency",
    "authority",
    "suspicious_link",
    "data_request",
    "reporting_awareness",
)

MINIMUM_HISTORY = 3
DEFAULT_RANDOM_SEED = 42
PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_DATASET_PATH = PACKAGE_ROOT / "data" / "synthetic_employee_scenarios.csv"
DEFAULT_ARTIFACT_ROOT = PACKAGE_ROOT / "artifacts"

CATEGORICAL_FEATURES = (
    "department",
    "job_role",
    "employee_category",
    "last_scenario",
)

NUMERIC_FEATURES = (
    "years_experience",
    "previous_simulations",
    "email_open_rate",
    "link_click_rate",
    "data_submission_rate",
    "phishing_reporting_rate",
    "median_response_minutes",
    "failed_simulations",
    "performance_improvement",
    "urgency_failure_rate",
    "authority_failure_rate",
    "suspicious_link_failure_rate",
    "data_request_failure_rate",
    "reporting_awareness_failure_rate",
    "urgency_times_tested",
    "authority_times_tested",
    "suspicious_link_times_tested",
    "data_request_times_tested",
    "reporting_awareness_times_tested",
)

FEATURE_COLUMNS = CATEGORICAL_FEATURES + NUMERIC_FEATURES
TARGET_COLUMN = "recommended_scenario"

DEPARTMENTS = (
    "IT",
    "Engineering",
    "Finance",
    "Human Resources",
    "Sales",
    "Marketing",
    "Operations",
    "Legal",
    "Customer Support",
)

JOB_ROLES = {
    "IT": ("System Administrator", "Security Analyst", "IT Support"),
    "Engineering": ("Developer", "QA Engineer", "Engineering Manager"),
    "Finance": ("Accountant", "Financial Analyst", "Finance Manager"),
    "Human Resources": ("Recruiter", "HR Executive", "HR Manager"),
    "Sales": ("Sales Executive", "Account Manager", "Sales Manager"),
    "Marketing": ("Marketing Executive", "Content Specialist", "Marketing Manager"),
    "Operations": ("Operations Analyst", "Coordinator", "Operations Manager"),
    "Legal": ("Legal Associate", "Compliance Analyst", "Legal Manager"),
    "Customer Support": ("Support Agent", "Support Specialist", "Support Manager"),
}
