from fastapi import FastAPI

app = FastAPI(title="IoT Sensor Monitoring and Alert Platform")


@app.get("/health")
def health_check():
    return {"status": "ok"}