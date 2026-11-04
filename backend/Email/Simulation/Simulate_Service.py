from Email.Simulation.Email_Generator import EmailGenerator
from Email.Simulation.Email_Sender import send_email

class SimulateService:
    def __init__(self):
        self.generator = EmailGenerator()

    def run_simulation(
            self,
            reciepient,
            scenario,
            persuasion_technique,
            audience="employees"
    ):
        generated_email=self.generator.generate_email(
            scenario=scenario,
            persuasion_technique=persuasion_technique,
            audience=audience
        )

        subject=generated_email["subject"]
        body=generated_email["body"]

        email_result=send_email(
            recipient=reciepient,
            subject=subject,
            body=body
        )

        return {
            "success":email_result["success"],
            "recipient":email_result["recipient"],
            "subject":subject,
            "body":body,
            "persuasion_technique":generated_email["persuasion_technique"],
            "message":email_result["message"]
        }