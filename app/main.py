
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pathlib import Path

from app.routes import auth, devices, ingest, rules, alerts, readings
from app.services.ingestion_worker import start_worker


app = FastAPI(
    title="IoT Sensor Monitoring and Alert Platform",
    description="An IoT platform for monitoring sensors and generating alerts.",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():
    start_worker()


@app.get("/")
def dashboard():
    return FileResponse(
        Path(__file__).parent / "static" / "index.html"
    )


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(devices.router, prefix="/devices", tags=["Devices and Sensors"])
app.include_router(ingest.router, prefix="/api/ingest", tags=["Sensor Data Ingestion"])
app.include_router(rules.router, prefix="/rules", tags=["Rules"])
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
app.include_router(readings.router, prefix="/readings", tags=["Reading History and Analytics"])
