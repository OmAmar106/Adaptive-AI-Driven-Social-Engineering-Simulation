import json
from backend.Models.AI_model import AIModel

EMAIL_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "simulation_email",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "subject": {
                    "type": "string"
                },
                "body": {
                    "type": "string"
                },
                "persuasion_technique": {
                    "type": "string"
                }
            },
            "required": [
                "subject",
                "body",
                "persuasion_technique"
            ],
            "additionalProperties": False
        }
    }
}

class EmailGenerator:
    def __init__(self):
        self.ai = AIModel()

    def generate_email(
        self,
        scenario,
        persuasion_technique,
        audience="employees"
    ):

        if not isinstance(scenario,str) or not scenario.strip():
            raise ValueError("Scenario cannot be empty.")

        if not isinstance(persuasion_technique,str) or not persuasion_technique.strip():
            raise ValueError("Persuasion technique cannot be empty.")

        if not isinstance(audience,str) or not audience.strip():
            raise ValueError("Audience cannot be empty.")


        prompt=f"""
                Generate a short cybersecurity awareness simulation email.
                Scenario:{scenario}
                Target audience:{audience}
                Persuasion technique: {persuasion_technique}
                Requirements:
                - Use a fictional organization and scenario.
                - Keep the email concise.
                - Address the recipient using the exact placeholder {{{{employee_name}}}}.
                - Include {{{{employee_name}}}} exactly once in the email body.
                - Place it naturally in the greeting, for example:
                Hello {{{{employee_name}}}},
                - Preserve the placeholder exactly as written.
                - Include the exact placeholder [SIMULATION_LINK] exactly once in the email body.
                - Do not generate or invent any URL.
                - Never request passwords, OTPs or sensitive information.
                - Do not impersonate real organizations.
                - Do not include real login links.
                - This is for an authorized cybersecurity awareness simulation.
            """

        raw_response=self.ai.response(
            text=prompt,
            history=[],
            response_format=EMAIL_SCHEMA
        )
        try:
            return self._parse_response(raw_response)
        except ValueError:
            if self.ai.last_provider != "qwen" or not self.ai.groq_fallback:
                raise
            fallback_response = self.ai.fallback_response(
                text=prompt,
                history=[],
                response_format=EMAIL_SCHEMA,
            )
            return self._parse_response(fallback_response)

    def _parse_response(self,raw_response):

        if not isinstance(raw_response,str):
            raise ValueError("AI returned an invalid response.")

        try:
            data=json.loads(raw_response)
        except json.JSONDecodeError as error:
            raise ValueError("AI returned invalid JSON.") from error

        required_fields={
            "subject",
            "body",
            "persuasion_technique"
        }

        if not isinstance(data,dict):
            raise ValueError("AI response must be a JSON object.")

        if set(data.keys())!=required_fields:
            raise ValueError("AI response contains unexpected or missing fields.")

        for field in required_fields:
            if not isinstance(data[field],str) or not data[field].strip():
                raise ValueError(f"Missing or invalid field: {field}")

        body = data["body"].strip()
        if body.count("{{employee_name}}") != 1:
            raise ValueError("Generated email must contain {{employee_name}} exactly once.")
        if body.count("[SIMULATION_LINK]") != 1:
            raise ValueError("Generated email must contain [SIMULATION_LINK] exactly once.")

        return{
            "subject":data["subject"].strip(),
            "body":body,
            "persuasion_technique":data["persuasion_technique"].strip()
        }
