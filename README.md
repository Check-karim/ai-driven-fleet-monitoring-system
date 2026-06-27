# Horizon Express Ltd — AI Fleet Monitoring System

An AI-driven fleet monitoring platform for **Horizon Express Ltd**, a logistics company based in **Kigali, Rwanda**. Built with Python (Flask), MySQL, and a modern dark-themed web UI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)

## Features

### Fleet Operations
- **Vehicle Management** — Track trucks, vans, buses across Rwanda with status, odometer, fuel levels
- **Driver Management** — License tracking, ratings, emergency contacts
- **Trip Scheduling** — Schedule, start, complete, and cancel delivery trips
- **Maintenance Records** — Service history, cost tracking, preventive scheduling
- **Fuel Logs** — Consumption and cost monitoring in RWF
- **Live GPS Tracking** — Interactive map with real-time vehicle positions

### AI Intelligence
- **Predictive Maintenance** — Service interval alerts based on odometer and history
- **Fuel Anomaly Detection** — Identifies efficiency drops vs. fleet averages
- **Route Optimization** — Long-haul route recommendations for Rwanda corridors
- **Driver Behavior Analysis** — Performance and license expiry monitoring
- **Fleet Health Score** — Overall fleet availability metrics
- **Cost Saving Insights** — Maintenance spend analysis

### Alerts & Notifications
- Insurance and registration expiry warnings
- AI-generated predictive alerts
- Severity-based alert management

### User Roles

| Capability | Admin | User |
|---|:---:|:---:|
| Dashboard & analytics | ✅ | ✅ (assigned fleet) |
| View vehicles, drivers, trips | ✅ | ✅ (assigned) |
| Schedule & manage trips | ✅ | ✅ |
| Log fuel & maintenance | ✅ | ✅ |
| Live GPS tracking | ✅ | ✅ (assigned) |
| AI insights | ✅ | ✅ (view) |
| Manage alerts | ✅ | ✅ |
| **Export PDF reports** | ✅ | ❌ |
| **Export Excel reports** | ✅ | ❌ |
| User management | ✅ | ❌ |
| Vehicle/driver CRUD | ✅ | ❌ |
| Regenerate AI insights | ✅ | ❌ |

## Quick Start

### Prerequisites
- Python 3.10+
- MySQL 8.0+

### 1. Clone and set up environment

```bash
cd "ai fleet monitoring"
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure database

Copy the environment template and edit with your MySQL credentials:

```bash
copy .env.example .env    # Windows
# cp .env.example .env    # macOS/Linux
```

### 3. Create database

```bash
mysql -u root -p < database/schema.sql
```

### 4. Seed sample data (optional but recommended)

```bash
python seed_data.py
```

This loads demo vehicles, trips, drivers, and sample users. The **admin** account (`admin` / `admin`) is also created automatically on first app startup if missing.

### 5. Run the application

```bash
python run.py
```

Open **http://localhost:5000** for the public homepage, or sign in to access the fleet portal at **/login**.

## Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin` |
| User | `jpierre` | `password123` |
| User | `mclaire` | `password123` |
| User | `ehabimana` | `password123` |

New users can also **self-register** at `/register` (normal user role only).

## Project Structure

```
ai fleet monitoring/
├── app/
│   ├── models/          # SQLAlchemy database models
│   ├── routes/          # Flask blueprints (auth, dashboard, vehicles, etc.)
│   ├── services/        # AI engine & export services
│   ├── templates/       # Jinja2 HTML templates
│   ├── static/          # CSS & JavaScript
│   ├── config.py        # App configuration
│   └── __init__.py      # App factory
├── database/
│   └── schema.sql       # MySQL database schema
├── .cursorrules         # Cursor IDE project rules
├── .env.example         # Environment template
├── .gitignore
├── requirements.txt
├── run.py               # Entry point
├── seed_data.py         # Database seeder
└── README.md
```

## Report Exports (Admin Only)

Admins can export fleet data from the **Reports** page:

- **Fleet Summary PDF** — Vehicle inventory and fleet metrics
- **Trips Report PDF** — Complete trip history
- **Full Fleet Excel** — Multi-sheet workbook (vehicles, trips, maintenance, fuel, alerts)

## Technology Stack

- **Backend:** Flask 3, Flask-Login, SQLAlchemy
- **Database:** MySQL 8 with PyMySQL
- **Reports:** ReportLab (PDF), OpenPyXL (Excel)
- **Frontend:** Jinja2, Chart.js, Leaflet.js, Inter font
- **AI Engine:** Rule-based analytics (no external API keys required)

## License

Proprietary — Horizon Express Ltd, Rwanda.
