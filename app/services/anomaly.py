import statistics

from sqlalchemy.orm import Session

from app.models.models import Reading


def detect_anomaly(
    db: Session,
    sensor_id: int,
    new_value: float
) -> bool:

    previous_readings = (
        db.query(Reading.value)
        .filter(Reading.sensor_id == sensor_id)
        .order_by(Reading.timestamp.desc())
        .limit(50)
        .all()
    )

    values = [reading[0] for reading in previous_readings]

    # At least 10 previous readings are required
    if len(values) < 10:
        return False

    average = statistics.mean(values)
    standard_deviation = statistics.stdev(values)

    if standard_deviation == 0:
        return False

    z_score = abs(
        (new_value - average) / standard_deviation
    )

    # A reading more than 3 standard deviations away is unusual
    return z_score > 3