
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.models import Alert, Rule, Sensor


def check_rule(value: float, operator: str, threshold: float) -> bool:
    """Check whether a sensor reading matches a rule."""

    operations = {
        ">": value > threshold,
        "<": value < threshold,
        ">=": value >= threshold,
        "<=": value <= threshold,
        "==": value == threshold,
        "!=": value != threshold
    }

    return operations.get(operator, False)


def evaluate_rules(
    db: Session,
    sensor: Sensor,
    value: float
) -> int:
    """Evaluate active rules and create alerts when thresholds are crossed."""

    rules = db.query(Rule).filter(
        Rule.sensor_id == sensor.id,
        Rule.is_active == True
    ).all()

    alerts_created = 0
    now = datetime.utcnow()

    for rule in rules:

        triggered = check_rule(
            value,
            rule.operator,
            rule.threshold
        )

        if not triggered:
            continue

        # Check whether this rule is still in its cooldown period.
        cooldown_start = now - timedelta(
            seconds=rule.cooldown_seconds
        )

        recent_alert = db.query(Alert).filter(
            Alert.rule_id == rule.id,
            Alert.created_at >= cooldown_start
        ).first()

        if recent_alert:
            continue

        alert = Alert(
            message=(
                f"Alert: {sensor.name} reading is {value} "
                f"(rule: {rule.name}, threshold: "
                f"{rule.operator} {rule.threshold})"
            ),
            severity="warning",
            rule_id=rule.id,
            sensor_id=sensor.id,
            user_id=sensor.device.owner_id
        )

        db.add(alert)
        alerts_created += 1

    if alerts_created:
        db.commit()

    return alerts_created
