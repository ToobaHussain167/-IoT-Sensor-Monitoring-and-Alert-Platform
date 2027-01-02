from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.models import Alert, Device, Reading, Sensor, User
from app.routes.dependencies import get_current_user
from app.services.rules_engine import evaluate_rules
from app.services.anomaly import detect_anomaly

router = APIRouter()
from typing import List
from app.services.ingestion_worker import enqueue_readings

class IngestReading(BaseModel):
    sensor_id: int = Field(gt=0)
    value: float


@router.post("/", status_code=201)
def ingest_reading(
    data: IngestReading,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sensor = (
        db.query(Sensor)
        .join(Device)
        .filter(
            Sensor.id == data.sensor_id,
            Device.owner_id == current_user.id,
            Sensor.is_active == True,
            Device.is_active == True
        )
        .first()
    )

    if not sensor:
        raise HTTPException(
            status_code=404,
            detail="Sensor not found or inactive"
        )

    # Check the new value against previous readings
    anomaly_detected = detect_anomaly(
        db,
        sensor.id,
        data.value
    )

    reading = Reading(
        sensor_id=data.sensor_id,
        value=data.value,
        timestamp=datetime.utcnow()
    )

    sensor.device.last_seen = datetime.utcnow()

    db.add(reading)
    db.commit()
    db.refresh(reading)

    # Check configured threshold rules
    alerts_created = evaluate_rules(
        db,
        sensor,
        data.value
    )

    # Create an additional alert if an anomaly is detected
    if anomaly_detected:
        anomaly_alert = Alert(
            message=(
                f"Anomaly detected: {sensor.name} "
                f"recorded an unusual value of {data.value}"
            ),
            severity="critical",
            rule_id=None,
            sensor_id=sensor.id,
            user_id=current_user.id
        )

        db.add(anomaly_alert)
        db.commit()
        alerts_created += 1

    return {
        "message": "Reading received successfully",
        "reading_id": reading.id,
        "sensor_id": reading.sensor_id,
        "value": reading.value,
        "timestamp": reading.timestamp,
        "alerts_created": alerts_created,
        "anomaly_detected": anomaly_detected
    }
class BatchIngest(BaseModel):
    readings: List[IngestReading] = Field(
        min_length=1,
        max_length=100
    )


@router.post("/batch", status_code=202)
def ingest_batch(
    data: BatchIngest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    batch = []

    for item in data.readings:
        sensor = (
            db.query(Sensor)
            .join(Device)
            .filter(
                Sensor.id == item.sensor_id,
                Device.owner_id == current_user.id,
                Sensor.is_active == True,
                Device.is_active == True
            )
            .first()
        )

        if not sensor:
            raise HTTPException(
                status_code=404,
                detail=f"Sensor {item.sensor_id} not found or inactive"
            )

        batch.append({
            "sensor_id": item.sensor_id,
            "value": item.value,
            "user_id": current_user.id
        })

    enqueue_readings(batch)

    return {
        "message": "Batch queued successfully",
        "queued_readings": len(batch)
    }