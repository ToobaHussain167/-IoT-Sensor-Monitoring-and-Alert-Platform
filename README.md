
# IoT Sensor Monitoring and Alert Platform

A Python-based IoT platform that simulates sensor data, monitors readings in real time, detects abnormal values, and generates alerts through a web dashboard.

## Features

- **10 IoT sensors:** Temperature, Humidity, Pressure, Light, Air Quality, Gas, Soil Moisture, Sound, Motion, and Water Level.
- **Live Dashboard:** Displays sensor readings, device status, alerts, and monitoring rules.
- **Sensor Data Ingestion:** Supports individual and batch sensor readings through REST APIs.
- **Background Processing:** Uses a background worker thread and queue to process incoming readings.
- **Rule Engine:** Allows users to create, toggle, and delete threshold-based monitoring rules.
- **Anomaly Detection:** Uses statistical z-score analysis to identify unusual readings.
- **Alert Management:** Generates alerts and allows users to mark them as read.
- **Data Analytics:** Provides sensor summaries and hourly/daily aggregation.
- **CSV Export:** Allows historical sensor readings to be exported.
- **Authentication:** Supports registration, login, hashed passwords, and user/admin roles.

## Technologies Used

- Python 3
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- HTML, CSS, JavaScript
- Chart.js
- JWT Authentication
- Pytest

## Project Structure

```text
IoT-Sensor-Monitoring-and-Alert-Platform/
│
├── app/
│   ├── models/
│   ├── routes/
│   ├── services/
│   ├── static/
│   ├── utils/
│   ├── config.py
│   └── main.py
│
├── scripts/
│   └── seed_data.py
│
├── simulator/
│   └── simulate.py
│
├── tests/
│   └── test_core.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ToobaHussain167/-IoT-Sensor-Monitoring-and-Alert-Platform.git
cd -IoT-Sensor-Monitoring-and-Alert-Platform
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Set a secure JWT secret key and configure the database URL.

### 5. Seed the database

```bash
python scripts/seed_data.py
```

This creates the demo administrator, an IoT device, 10 sensors, and sample monitoring rules.

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

### 7. Open the application

- Dashboard: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs
- Health Check: http://127.0.0.1:8000/health

## Demo Login

**Administrator account**

- Email: `admin@iotplatform.com`
- Password: `Admin12345`

**Regular user account**

Register a user through the registration endpoint or dashboard.

Change demo credentials before using the application outside a local demonstration environment.

## Running the Sensor Simulator

With the application running, open another terminal, activate the virtual environment, and run:

```bash
python simulator/simulate.py
```

The simulator continuously generates readings for the configured sensors and sends them to the ingestion API in batches.

## Running Tests

Run the automated test suite:

```bash
python -m pytest tests -v
```

The project includes tests for password security, authentication tokens, input validation, rule evaluation, and anomaly detection.

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | User login |
| GET | `/auth/users` | Admin-only user listing |
| GET | `/devices/` | List devices |
| POST | `/devices/` | Create a device |
| POST | `/api/ingest/` | Submit a sensor reading |
| POST | `/api/ingest/batch` | Submit readings in batches |
| GET | `/rules/` | List monitoring rules |
| POST | `/rules/` | Create a monitoring rule |
| DELETE | `/rules/{rule_id}` | Delete a monitoring rule |
| GET | `/alerts/` | View generated alerts |
| GET | `/readings/{sensor_id}` | View sensor readings |
| GET | `/readings/{sensor_id}/summary` | View sensor statistics |
| GET | `/readings/{sensor_id}/aggregate` | View hourly or daily aggregation |
| GET | `/readings/{sensor_id}/export` | Export readings as CSV |

Most application endpoints require authentication.

## Team Contributions

Update this section with the actual names and contributions of all group members.

- **Tooba Hussain:** Backend Development, API Integration, Database Management, User Authentication, and System Integration.
- **Anoosha Mansoor:** IoT Sensor Simulation, Data Ingestion, Batch Processing, and Anomaly Detection.
- **Emaan Basharat:** Dashboard Development, Real-Time Data Visualization, Alert Management, and Data Analytics.

## Project Information

**Project:** IoT Sensor Monitoring and Alert Platform  
**Language:** Python  
**Backend:** FastAPI  
**Database:** SQLite  
**Interface:** Web-based Dashboard
