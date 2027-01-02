import random
import time
import requests

BASE_URL = "http://127.0.0.1:8000"

EMAIL = "testuser@example.com"
PASSWORD = "Test12345"

INTERVAL = 3

SENSORS = {
    1: {"name": "Temperature", "min": 20, "max": 35, "spike": (42, 55)},
    2: {"name": "Humidity", "min": 30, "max": 70, "spike": (85, 98)},
    3: {"name": "Pressure", "min": 990, "max": 1020, "spike": (1035, 1050)},
    4: {"name": "Light", "min": 100, "max": 800, "spike": (1000, 1500)},
    5: {"name": "Air Quality", "min": 50, "max": 150, "spike": (250, 400)},
    6: {"name": "Gas", "min": 10, "max": 100, "spike": (200, 350)},
    7: {"name": "Soil Moisture", "min": 20, "max": 60, "spike": (5, 10)},
    8: {"name": "Sound", "min": 25, "max": 65, "spike": (85, 110)},
    9: {"name": "Motion", "min": 0, "max": 1, "spike": (1, 1)},
    10: {"name": "Water Level", "min": 10, "max": 80, "spike": (90, 120)}
}


def login():
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={"email": EMAIL, "password": PASSWORD}
    )
    response.raise_for_status()
    return response.json()["access_token"]


def generate_reading(sensor_id, sensor):
    if random.random() < 0.15:
        low, high = sensor["spike"]
    else:
        low, high = sensor["min"], sensor["max"]

    return {
        "sensor_id": sensor_id,
        "value": round(random.uniform(low, high), 2)
    }


def main():
    token = login()
    headers = {"Authorization": f"Bearer {token}"}

    print("10-Sensor IoT Batch Simulator Started")
    print("Sending 10 readings together every 3 seconds.")
    print("Press Ctrl+C to stop.\n")

    while True:
        readings = []

        for sensor_id, sensor in SENSORS.items():
            readings.append(generate_reading(sensor_id, sensor))

        try:
            response = requests.post(
                f"{BASE_URL}/api/ingest/batch",
                json={"readings": readings},
                headers=headers,
                timeout=15
            )

            response.raise_for_status()
            result = response.json()

            print(
                f"Batch sent | "
                f"Readings: {result['queued_readings']} | "
                f"Status: {result['message']}"
            )

            for reading in readings:
                sensor_name = SENSORS[reading["sensor_id"]]["name"]
                print(f"  {sensor_name}: {reading['value']}")

        except requests.RequestException as error:
            print(f"Batch failed: {error}")

        time.sleep(INTERVAL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSimulator stopped.")