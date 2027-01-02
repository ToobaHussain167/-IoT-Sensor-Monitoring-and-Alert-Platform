
import pytest
from datetime import datetime, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.models.database import Base
from app.models.models import Reading
from app.models.schemas import UserCreate, RuleCreate
from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from app.services.rules_engine import check_rule
from app.services.anomaly import detect_anomaly


# Test database fixture
@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# 1. Password security tests

def test_password_hash_is_not_plain_text():
    hashed = hash_password("Test12345")
    assert hashed != "Test12345"


def test_correct_password_is_verified():
    hashed = hash_password("Test12345")
    assert verify_password("Test12345", hashed) is True


def test_wrong_password_is_rejected():
    hashed = hash_password("Test12345")
    assert verify_password("WrongPassword", hashed) is False


def test_invalid_password_hash_is_rejected():
    assert verify_password("Test12345", "invalid-hash") is False


# 2. Authentication tests

def test_access_token_contains_user_information():
    token = create_access_token(1, "user")
    decoded = decode_access_token(token)

    assert decoded["sub"] == "1"
    assert decoded["role"] == "user"


def test_admin_role_is_preserved_in_token():
    token = create_access_token(2, "admin")
    decoded = decode_access_token(token)

    assert decoded["role"] == "admin"


# 3. Input validation tests

def test_valid_user_schema():
    user = UserCreate(
        name="Test User",
        email="test@example.com",
        password="Test12345",
    )

    assert user.name == "Test User"


def test_short_password_is_rejected():
    with pytest.raises(ValueError):
        UserCreate(
            name="Test User",
            email="test@example.com",
            password="123",
        )


def test_invalid_rule_operator_is_rejected():
    with pytest.raises(ValueError):
        RuleCreate(
            name="Temperature Rule",
            sensor_id=1,
            operator="INVALID",
            threshold=40,
        )


# 4. Rule engine tests

def test_greater_than_rule():
    assert check_rule(45, ">", 40) is True


def test_less_than_or_equal_rule():
    assert check_rule(30, "<=", 30) is True


def test_invalid_operator_does_not_trigger():
    assert check_rule(45, "INVALID", 40) is False


# 5. Anomaly detection tests

def test_anomaly_not_detected_with_insufficient_history(db):
    assert detect_anomaly(db, 1, 100) is False


def test_anomaly_not_detected_with_constant_readings(db):
    for i in range(12):
        db.add(
            Reading(
                sensor_id=1,
                value=20,
                timestamp=datetime.utcnow() - timedelta(minutes=i),
            )
        )

    db.commit()

    assert detect_anomaly(db, 1, 20) is False


def test_anomaly_detected_for_unusual_reading(db):
    for i in range(12):
        db.add(
            Reading(
                sensor_id=1,
                value=10 + i,
                timestamp=datetime.utcnow() - timedelta(minutes=i),
            )
        )

    db.commit()

    assert detect_anomaly(db, 1, 100) is True
