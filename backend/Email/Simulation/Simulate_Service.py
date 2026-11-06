from backend.Jobs.queue import email_queue
from backend.Jobs.email_tasks import run_email_simulation


class SimulateService:

    def run_simulation(
        self,
        recipient,
        scenario,
        persuasion_technique,
        audience="employees",
    ):

        job = email_queue.enqueue(
            run_email_simulation,
            recipient,
            scenario,
            persuasion_technique,
            audience,
            job_timeout=300,
        )

        return {
            "success": True,
            "job_id": job.id,
            "status": job.get_status().value,
            "message": "Email simulation has been queued successfully.",
        }
