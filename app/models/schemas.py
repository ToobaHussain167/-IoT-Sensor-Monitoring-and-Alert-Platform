from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# -------------------------
# User Schemas
# -------------------------

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: str
    is_active: bool


# -------------------------
# Device Schemas
# -------------------------

class DeviceCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    location: Optional[str] = None
    description: Optional[str] = None


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    location: Optional[str]
    description: Optional[str]
    is_active: bool
    owner_id: int
    last_seen: Optional[datetime]


# -------------------------
# Sensor Schemas
# -------------------------

class SensorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    sensor_type: str = Field(min_length=2, max_length=50)
    unit: str = Field(min_length=1, max_length=20)
    device_id: int = Field(gt=0)


class SensorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sensor_type: str
    unit: str
    is_active: bool
    device_id: int


# -------------------------
# Reading Schemas
# -------------------------

class ReadingCreate(BaseModel):
    sensor_id: int = Field(gt=0)
    value: float


class ReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sensor_id: int
    value: float
    timestamp: datetime


# -------------------------
# Rule Schemas
# -------------------------

class RuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    sensor_id: int = Field(gt=0)
    operator: str = Field(pattern=r"^(>|<|>=|<=|==|!=)$")
    threshold: float
    cooldown_seconds: int = Field(default=60, ge=0)


class RuleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sensor_id: int
    operator: str
    threshold: float
    cooldown_seconds: int
    is_active: bool


# -------------------------
# Alert Schemas
# -------------------------

class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str
    severity: str
    is_read: bool
    created_at: datetime
    rule_id: Optional[int]
    sensor_id: int
    user_id: int


# -------------------------
# Notification Schemas
# -------------------------

class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    message: str
    channel: str
    status: str
    created_at: datetime
    alert_id: int
    user_id: int