from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import FileResponse
import uuid
import os

from app.services.report_service import generate_store_report, get_report_status

def create_app():
    app = FastAPI(
        title="Store Monitoring API",
        description="Endpoints to generate uptime/downtime reports",
        version="0.2"   # I’ll keep bumping this whenever I feel like it
    )

    REPORTS_FOLDER = "reports"
    if not os.path.exists(REPORTS_FOLDER):
        os.makedirs(REPORTS_FOLDER)

    # in-memory state for jobs (TODO: this dies on restart, maybe Redis later)
    jobs = {}

    @app.post("/trigger_report")
    def trigger_report(background: BackgroundTasks):
        job_id = str(uuid.uuid4())
        jobs[job_id] = "Running"

        # offload to background
        background.add_task(generate_store_report, job_id, jobs)
        return {"report_id": job_id}

    @app.get("/get_report/{rid}")
    def get_report(rid: str):
        status = get_report_status(rid, jobs)

        if status == "Running":
            return {"status": "Running... please wait"}
        elif status == "Complete":
            file_name = f"{REPORTS_FOLDER}/{rid}.csv"
            if os.path.isfile(file_name):
                return FileResponse(
                    file_name,
                    media_type="text/csv",
                    filename=f"store_report_{rid}.csv"
                )
            return {"status": "Error", "message": "Expected CSV not found"}
        elif status == "Error":
            return {"status": "Error", "message": "Job crashed"}
        else:
            return {"status": "NotFound", "message": f"Unknown ID: {rid}"}

    @app.get("/health")
    def health_check():
        # nice and boring health check
        return {"status": "ok", "service": "store-monitor"}

    return app
