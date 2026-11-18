from backend.Jobs.queue import email_queue
from backend.Jobs.email_tasks import run_email_simulation


class SimulateService:

    def run_simulation(
        self,
        result_id,
        recipient,
        dry_run=False,
    ):

        job = email_queue.enqueue(
            run_email_simulation,
            result_id,
            recipient,
            dry_run,
            job_timeout=300,
        )

        return {
            "success": True,
            "job_id": job.id,
            "status": job.get_status().value,
            "message": "Email simulation has been queued successfully.",
        }
