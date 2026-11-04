import json
import re
from Models.AI_model import AIModel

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

        prompt=f"""
                Generate a short cybersecurity awareness simulation email.
                Scenario:{scenario}
                Target audience:{audience}
                Persuasion technique: {persuasion_technique}
                Return ONLY a valid JSON object with these fields:
                {{
                    "subject": "Email subject",
                    "body": "Email body",
                    "persuasion_technique": "Technique used"
                }}
                Rules:
                - Use a fictional organization and scenario.
                - Keep the email concise.
                - Use a safe placeholder such as [SIMULATION_LINK].
                - Never request passwords, OTPs or sensitive information.
                - Do not include real company impersonation or real login links.
                - Do not include Markdown or code fences.
            """

        raw_response=self.ai.response(
            text=prompt,
            history=[]
        )
        return self._parse_response(raw_response)

    def _parse_response(self,raw_response):

        if not isinstance(raw_response,str):
            raise ValueError("AI returned an invalid response.")

        cleaned=re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            raw_response.strip(),
            flags=re.IGNORECASE
        )
        try:
            data=json.loads(cleaned)
        except json.JSONDecodeError as error:
            raise ValueError("AI did not return valid JSON.") from error

        required_fields=[
            "subject",
            "body",
            "persuasion_technique"
        ]

        if not isinstance(data,dict):
            raise ValueError("AI response must be a JSON object.")

        for field in required_fields:
            if (
                field not in data
                or not isinstance(data[field],str)
                or not data[field].strip()
            ):
                raise ValueError(f"Missing or invalid field:{field}")

        return {
            "subject": data["subject"].strip(),
            "body": data["body"].strip(),
            "persuasion_technique": (
                data["persuasion_technique"].strip()
            )
        }