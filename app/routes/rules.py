
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.database import get_db
from app.models.models import Device, Rule, Sensor, User
from app.models.schemas import RuleCreate, RuleResponse
from app.routes.dependencies import get_current_user

router = APIRouter()


@router.post("/", response_model=RuleResponse, status_code=201)
def create_rule(
    rule_data: RuleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    sensor = (
        db.query(Sensor)
        .join(Device)
        .filter(
            Sensor.id == rule_data.sensor_id,
            Device.owner_id == current_user.id
        )
        .first()
    )

    if not sensor:
        raise HTTPException(
            status_code=404,
            detail="Sensor not found"
        )

    rule = Rule(
        name=rule_data.name,
        sensor_id=rule_data.sensor_id,
        operator=rule_data.operator,
        threshold=rule_data.threshold,
        cooldown_seconds=rule_data.cooldown_seconds
    )

    db.add(rule)
    db.commit()
    db.refresh(rule)

    return rule


@router.get("/", response_model=list[RuleResponse])
def get_rules(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(Rule)
        .join(Sensor)
        .join(Device)
        .filter(Device.owner_id == current_user.id)
        .all()
    )


@router.patch("/{rule_id}/toggle", response_model=RuleResponse)
def toggle_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rule = (
        db.query(Rule)
        .join(Sensor)
        .join(Device)
        .filter(
            Rule.id == rule_id,
            Device.owner_id == current_user.id
        )
        .first()
    )

    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    rule.is_active = not rule.is_active
    db.commit()
    db.refresh(rule)

    return rule


@router.delete("/{rule_id}")
def delete_rule(
    rule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    rule = (
        db.query(Rule)
        .join(Sensor)
        .join(Device)
        .filter(
            Rule.id == rule_id,
            Device.owner_id == current_user.id
        )
        .first()
    )

    if not rule:
        raise HTTPException(status_code=404, detail="Rule not found")

    db.delete(rule)
    db.commit()

    return {"message": "Rule deleted successfully"}
