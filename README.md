# 🌊 AquaShield AI — Urban Flood Intelligence Platform

> Hyperlocal street-level flood prediction using AI + Satellite + IoT fusion

## 🚀 Quick Setup

### 1. Install & Run

```bash
# Clone / unzip the project
cd aquashield

# Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install Django (minimum required)
pip install django Pillow

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Seed demo data (creates zones, predictions, reports, users)
python manage.py seed_demo_data

# Start server
python manage.py runserver
```

Open: **http://127.0.0.1:8000**

### 2. Demo Credentials

| Role     | Username  | Password    | Access |
|----------|-----------|-------------|--------|
| Admin    | `admin`   | `admin123`  | Full + /admin/ panel |
| Citizen  | `citizen` | `citizen123`| Report submission |

---

## 📁 Project Structure

```
aquashield/
├── aquashield/          # Django project config
│   ├── settings.py      # All settings
│   └── urls.py          # Root URL routing
│
├── flood/               # Main app
│   ├── models.py        # Zone, FloodReport, Prediction, Alert...
│   ├── views.py         # All view logic + API endpoints
│   ├── urls.py          # App URL patterns
│   ├── admin.py         # Admin customization
│   └── management/
│       └── commands/
│           └── seed_demo_data.py  # Demo data seeder
│
├── templates/
│   ├── base.html        # Full design system + sidebar/nav
│   ├── flood/
│   │   ├── dashboard.html     # Main dashboard with charts
│   │   ├── map.html           # Leaflet interactive flood map
│   │   ├── predictions.html   # AI model predictions
│   │   ├── reports.html       # Citizen report list
│   │   ├── submit_report.html # Report submission form
│   │   ├── zone_detail.html   # Zone analytics
│   │   └── alerts.html        # Alert dispatch center
│   └── registration/
│       ├── login.html
│       └── register.html
│
├── static/              # CSS, JS, images
├── media/               # Uploaded report photos
├── manage.py
└── requirements.txt
```

---

## 🗺️ Pages & Features

| URL | Page | Features |
|-----|------|---------|
| `/dashboard/` | Main Dashboard | KPI cards, rainfall chart, zone risk table, recent alerts |
| `/map/` | Live Flood Map | Leaflet map, color-coded zone markers, route overlays, zone panel |
| `/predictions/` | AI Predictions | Model pipeline, risk bar chart, 6–12h predictions table |
| `/reports/` | Flood Reports | Filterable table, AI confidence bars, status chips |
| `/reports/submit/` | Report Form | Geolocated photo submission, AI auto-verification |
| `/zones/<id>/` | Zone Analytics | Rainfall/water level charts, predictions, recommendations |
| `/alerts/` | Alert Center | Send SMS/push alerts (admin), alert history |
| `/admin/` | Django Admin | Full data management |

---

## 🔌 REST API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/zones/` | GET | All zones with risk data (JSON) |
| `/api/predictions/` | GET | Latest AI predictions (JSON) |
| `/api/heatmap/` | GET | Heatmap weight data for frontend |
| `/api/simulate/` | POST | Simulate real-time sensor update |

---

## 🧠 AI Architecture (Production Plan)

```
DATA SOURCES
    ├── 🛰️  Satellite API    → CNN water detection
    ├── 🌧️  Weather API      → LSTM time-series forecast  
    ├── 📡  IoT Sensors      → Real-time water level
    └── 📚  Historical Data  → XGBoost risk classification
                ↓
        ENSEMBLE FUSION MODEL
                ↓
     Street-Level Risk Score (0–100)
                ↓
    ┌──────────────────────────────┐
    │   Dashboard · Map · Alerts   │
    └──────────────────────────────┘
```

## 🏗️ Full Production Tech Stack

**Backend:** Django 4.2 + Python 3.11  
**Frontend:** HTML5 + CSS Variables + Chart.js + Leaflet.js  
**Database:** SQLite (dev) → PostgreSQL + PostGIS (production)  
**AI/ML:** TensorFlow (CNN/LSTM) + XGBoost + Scikit-learn + OpenCV  
**Maps:** Leaflet.js with CartoDB dark tiles  
**Charts:** Chart.js 4.0  
**Auth:** Django built-in (JWT-ready via djangorestframework-simplejwt)  
**Deployment:** Gunicorn + WhiteNoise → AWS EC2 / Render / Railway  

## ☁️ Deploy to Production

```bash
# Install all deps
pip install -r requirements.txt

# Set environment variables
export DJANGO_SECRET_KEY="your-secret-key"
export DEBUG=False
export ALLOWED_HOSTS="your-domain.com"

# Collect static files
python manage.py collectstatic

# Run with gunicorn
gunicorn aquashield.wsgi:application --bind 0.0.0.0:8000
```

---

**Built for:** Hackathons · Smart City Projects · Disaster Management Research
