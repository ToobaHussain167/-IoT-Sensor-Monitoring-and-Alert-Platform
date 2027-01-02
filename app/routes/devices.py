
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.models import Device, Sensor, User
from app.models.schemas import (
    DeviceCreate,
    DeviceResponse,
    SensorCreate,
    SensorResponse
)
from app.routes.dependencies import get_current_user

router = APIRouter()


@router.post("/", response_model=DeviceResponse, status_code=201)
def create_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    device = Device(
        name=device_data.name,
        location=device_data.location,
        description=device_data.description,
        owner_id=current_user.id
    )

    db.add(device)
    db.commit()
    db.refresh(device)

    return device


@router.get("/", response_model=list[DeviceResponse])
def get_devices(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return db.query(Device).filter(
        Device.owner_id == current_user.id
    ).all()


@router.get("/{device_id}", response_model=DeviceResponse)
def get_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    device = db.query(Device).filter(
        Device.id == device_id,
        Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return device


@router.post(
    "/{device_id}/sensors",
    response_model=SensorResponse,
    status_code=201
)
def create_sensor(
    device_id: int,
    sensor_data: SensorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    device = db.query(Device).filter(
        Device.id == device_id,
        Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    sensor = Sensor(
        name=sensor_data.name,
        sensor_type=sensor_data.sensor_type,
        unit=sensor_data.unit,
        device_id=device_id
    )

    db.add(sensor)
    db.commit()
    db.refresh(sensor)

    return sensor


@router.get("/{device_id}/sensors", response_model=list[SensorResponse])
def get_sensors(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    device = db.query(Device).filter(
        Device.id == device_id,
        Device.owner_id == current_user.id
    ).first()

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return db.query(Sensor).filter(
        Sensor.device_id == device_id
    ).all()
