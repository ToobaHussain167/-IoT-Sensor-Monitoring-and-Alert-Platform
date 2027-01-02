
from app.models.database import SessionLocal
from app.models.models import User, Device, Sensor, Rule
from app.utils.security import hash_password


def seed_database():
    db = SessionLocal()

    try:
        # 1. Create demo admin user
        admin_email = "admin@iotplatform.com"

        admin = db.query(User).filter(
            User.email == admin_email
        ).first()

        if not admin:
            admin = User(
                name="Demo Admin",
                email=admin_email,
                hashed_password=hash_password("Admin12345"),
                role="admin",
                is_active=True,
            )
            db.add(admin)
            db.flush()
            print("Admin user created.")
        else:
            print("Admin user already exists.")

        # 2. Create demo device
        device_name = "Smart IoT Monitoring Device"

        device = db.query(Device).filter(
            Device.name == device_name,
            Device.owner_id == admin.id,
        ).first()

        if not device:
            device = Device(
                name=device_name,
                location="UCP Laboratory",
                description="Demo device containing multiple IoT sensors.",
                is_active=True,
                owner_id=admin.id,
            )
            db.add(device)
            db.flush()
            print("Demo device created.")
        else:
            print("Demo device already exists.")

        # 3. Create 10 sensors
        sensor_data = [
            ("Temperature", "temperature", "°C"),
            ("Humidity", "humidity", "%"),
            ("Pressure", "pressure", "hPa"),
            ("Light", "light", "lux"),
            ("Air Quality", "air_quality", "AQI"),
            ("Gas", "gas", "ppm"),
            ("Soil Moisture", "soil_moisture", "%"),
            ("Sound", "sound", "dB"),
            ("Motion", "motion", "boolean"),
            ("Water Level", "water_level", "cm"),
        ]

        sensors = {}

        for name, sensor_type, unit in sensor_data:
            sensor = db.query(Sensor).filter(
                Sensor.device_id == device.id,
                Sensor.name == name,
            ).first()

            if not sensor:
                sensor = Sensor(
                    name=name,
                    sensor_type=sensor_type,
                    unit=unit,
                    is_active=True,
                    device_id=device.id,
                )
                db.add(sensor)
                db.flush()
                print(f"Created sensor: {name}")

            sensors[name] = sensor

        # 4. Create sample monitoring rules
        rule_data = [
            ("High Temperature Alert", "Temperature", ">", 40),
            ("Low Humidity Alert", "Humidity", "<", 30),
            ("Poor Air Quality Alert", "Air Quality", ">", 150),
        ]

        for rule_name, sensor_name, operator, threshold in rule_data:
            sensor = sensors[sensor_name]

            existing_rule = db.query(Rule).filter(
                Rule.name == rule_name,
                Rule.sensor_id == sensor.id,
            ).first()

            if not existing_rule:
                rule = Rule(
                    name=rule_name,
                    operator=operator,
                    threshold=threshold,
                    cooldown_seconds=60,
                    is_active=True,
                    sensor_id=sensor.id,
                )
                db.add(rule)
                print(f"Created rule: {rule_name}")

        db.commit()

        print("\nDatabase seeding completed successfully!")
        print("Admin login:")
        print("Email: admin@iotplatform.com")
        print("Password: Admin12345")

    except Exception as error:
        db.rollback()
        print(f"Seeding failed: {error}")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
