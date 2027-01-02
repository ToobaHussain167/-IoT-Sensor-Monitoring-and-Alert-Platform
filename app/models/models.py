from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.models.database import Base


# 1. Users table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="user", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    devices = relationship("Device", back_populates="owner")


# 2. Devices table
class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    location = Column(String(150), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    last_seen = Column(DateTime, nullable=True)

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="devices")
    sensors = relationship(
        "Sensor", back_populates="device", cascade="all, delete-orphan"
    )


# 3. Sensors table
class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    sensor_type = Column(String(50), nullable=False)
    unit = Column(String(20), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)

    device = relationship("Device", back_populates="sensors")
    readings = relationship(
        "Reading", back_populates="sensor", cascade="all, delete-orphan"
    )


# 4. Readings table
class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)
    value = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    sensor_id = Column(Integer, ForeignKey("sensors.id"), nullable=False)

    sensor = relationship("Sensor", back_populates="readings")


Index("idx_readings_sensor_timestamp", Reading.sensor_id, Reading.timestamp)


# 5. Rules table
class Rule(Base):
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    operator = Column(String(10), nullable=False)
    threshold = Column(Float, nullable=False)
    cooldown_seconds = Column(Integer, default=60, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    sensor_id = Column(Integer, ForeignKey("sensors.id"), nullable=False)


# 6. Alerts table
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text, nullable=False)
    severity = Column(String(20), default="warning", nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    rule_id = Column(Integer, ForeignKey("rules.id"), nullable=True)
    sensor_id = Column(Integer, ForeignKey("sensors.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)


# 7. Notifications table
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(Text, nullable=False)
    channel = Column(String(30), nullable=False)
    status = Column(String(20), default="pending", nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    alert_id = Column(Integer, ForeignKey("alerts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)