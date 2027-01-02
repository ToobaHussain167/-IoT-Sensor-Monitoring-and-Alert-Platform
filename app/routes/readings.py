import csv
import io

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.models import Device, Reading, Sensor, User
from app.routes.dependencies import get_current_user

router = APIRouter()


def get_user_sensor(
    sensor_id: int,
    db: Session,
    user_id: int
):
    sensor = (
        db.query(Sensor)
        .join(Device)
        .filter(
            Sensor.id == sensor_id,
            Device.owner_id == user_id
        )
        .first()
    )

    if not sensor:
        raise HTTPException(
            status_code=404,
            detail="Sensor not found"
        )

    return sensor


@router.get("/{sensor_id}")
def get_readings(
    sensor_id: int,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if limit < 1 or limit > 1000:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 1000"
        )

    get_user_sensor(sensor_id, db, current_user.id)

    readings = (
        db.query(Reading)
        .filter(Reading.sensor_id == sensor_id)
        .order_by(Reading.timestamp.desc())
        .limit(limit)
        .all()
    )

    return readings


@router.get("/{sensor_id}/summary")
def get_reading_summary(
    sensor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_user_sensor(sensor_id, db, current_user.id)

    result = db.query(
        func.count(Reading.id),
        func.min(Reading.value),
        func.max(Reading.value),
        func.avg(Reading.value)
    ).filter(
        Reading.sensor_id == sensor_id
    ).first()

    return {
        "sensor_id": sensor_id,
        "total_readings": result[0],
        "minimum": result[1],
        "maximum": result[2],
        "average": result[3]
    }


@router.get("/{sensor_id}/export")
def export_readings(
    sensor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    get_user_sensor(sensor_id, db, current_user.id)

    readings = (
        db.query(Reading)
        .filter(Reading.sensor_id == sensor_id)
        .order_by(Reading.timestamp.asc())
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "Reading ID",
        "Sensor ID",
        "Value",
        "Timestamp"
    ])

    for reading in readings:
        writer.writerow([
            reading.id,
            reading.sensor_id,
            reading.value,
            reading.timestamp
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            f"attachment; filename=sensor_{sensor_id}_readings.csv"
        }
    )