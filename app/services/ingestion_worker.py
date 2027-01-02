import queue
import threading
from datetime import datetime

from app.models.database import SessionLocal
from app.models.models import Alert, Device, Reading, Sensor
from app.services.anomaly import detect_anomaly
from app.services.rules_engine import evaluate_rules


reading_queue = queue.Queue()
worker_thread = None


def process_batch(batch):
    db = SessionLocal()

    try:
        processed = []

        for item in batch:
            sensor = (
                db.query(Sensor)
                .join(Device)
                .filter(
                    Sensor.id == item["sensor_id"],
                    Device.owner_id == item["user_id"],
                    Sensor.is_active == True,
                    Device.is_active == True
                )
                .first()
            )

            if not sensor:
                continue

            anomaly = detect_anomaly(
                db,
                sensor.id,
                item["value"]
            )

            reading = Reading(
                sensor_id=sensor.id,
                value=item["value"],
                timestamp=datetime.utcnow()
            )

            sensor.device.last_seen = datetime.utcnow()

            db.add(reading)

            processed.append({
                "sensor": sensor,
                "value": item["value"],
                "anomaly": anomaly
            })

        # Save the entire batch in one database commit
        db.commit()

        # Evaluate rules and anomalies
        for item in processed:
            sensor = item["sensor"]

            evaluate_rules(
                db,
                sensor,
                item["value"]
            )

            if item["anomaly"]:
                db.add(Alert(
                    message=(
                        f"Anomaly detected: {sensor.name} "
                        f"recorded an unusual value of "
                        f"{item['value']}"
                    ),
                    severity="critical",
                    rule_id=None,
                    sensor_id=sensor.id,
                    user_id=sensor.device.owner_id
                ))

        db.commit()

    except Exception as error:
        db.rollback()
        print(f"Background worker error: {error}")

    finally:
        db.close()


def worker_loop():
    while True:
        batch = reading_queue.get()

        try:
            if batch is None:
                break

            process_batch(batch)

        finally:
            reading_queue.task_done()


def start_worker():
    global worker_thread

    if worker_thread and worker_thread.is_alive():
        return

    worker_thread = threading.Thread(
        target=worker_loop,
        daemon=True
    )

    worker_thread.start()
    print("Background ingestion worker started.")


def enqueue_readings(batch):
    reading_queue.put(batch)


def get_queue_size():
    return reading_queue.qsize()