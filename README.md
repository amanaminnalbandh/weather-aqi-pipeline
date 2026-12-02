# weather-aqi-pipeline
End-to-end automated weather &amp; AQI data pipeline and forecasting dashboard powered by Python, Neon PostgreSQL, GitHub Actions, and Scikit-learn.

# 🌦️ Automated Live Weather & Air Quality (AQI) Pipeline + Forecaster

An end-to-end Cloud Data Engineering and Data Science pipeline that automatically ingests live meteorological and air quality metrics, transforms and categorizes environmental readings, stores time-series records in a serverless cloud PostgreSQL database, and forecasts future AQI trends.

![Python](https://img.shields.io/badge/Python-3.12%2B-blue?logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon%20Serverless-336791?logo=postgresql&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/Automation-GitHub%20Actions-2088FF?logo=github-actions&logoColor=white)
![Open-Meteo](https://img.shields.io/badge/API-Open--Meteo-orange)

---

## 📌 Project Overview

Static CSV datasets do not reflect how production data systems operate. This project implements a scheduled cloud ETL (Extract, Transform, Load) workflow tracking real-time weather and air pollution metrics (`PM2.5`, `PM10`, `US AQI`) for **Surat, India**. 

Every hour, an automated cloud runner fetches fresh API data, standardizes timestamps and health categories, deduplicates entries, and appends records into a cloud database—building a continuously growing time-series dataset for machine learning forecasting and live dashboarding.

---

## 🏗️ System Architecture

```text
┌─────────────────────────┐
│     Open-Meteo APIs     │
│  (Weather & Air Quality)│
└────────────┬────────────┘
             │ HTTP GET (JSON)
             ▼
┌─────────────────────────┐      ┌──────────────────────────┐
│     GitHub Actions      │─────▶│     Python ETL Layer     │
│ (Hourly Cron Scheduler) │      │  extract → transform →   │
└─────────────────────────┘      │           load           │
                                 └────────────┬─────────────┘
                                              │ psycopg2 (SSL)
                                              ▼
                                 ┌──────────────────────────┐
                                 │  Neon Cloud PostgreSQL   │
                                 │  (weather_aqi table)     │
                                 └────────────┬─────────────┘
                                              │
                         ┌────────────────────┴────────────────────┐
                         ▼                                         ▼
          ┌─────────────────────────────┐           ┌─────────────────────────────┐
          │   Time-Series Forecasting   │           │     Streamlit Dashboard     │
          │  (Scikit-learn / Prophet)   │           │  (Live Metrics & Trends)    │
          └─────────────────────────────┘           └─────────────────────────────┘
```

### Pipeline Stages
1. **Extract (`src/extract.py`):** Queries Open-Meteo's Forecast and Air Quality REST APIs for temperature, relative humidity, wind speed, PM10, PM2.5, and US AQI.
2. **Transform (`src/transform.py`):** Parses raw JSON payloads into a structured Pandas DataFrame, normalizes timestamps to `Asia/Kolkata`, and maps numeric US AQI values into EPA health categories (*Good*, *Moderate*, *Unhealthy for Sensitive Groups*, etc.).
3. **Load (`src/load.py`):** Connects securely via SSL to Neon PostgreSQL, initializes the schema if absent, and executes idempotent `INSERT ... ON CONFLICT DO NOTHING` writes to prevent duplicate records.
4. **Automate (`.github/workflows/etl_schedule.yml`):** Executes the pipeline automatically every hour on Ubuntu runners using encrypted GitHub Repository Secrets.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Data Ingestion** | Open-Meteo REST API | Free, real-time & historical weather and air quality data |
| **ETL & Processing** | Python, `requests`, `pandas` | API extraction, schema mapping, and data cleaning |
| **Cloud Database** | Neon (Serverless PostgreSQL) | Managed cloud storage for time-series environmental data |
| **Database Driver** | `psycopg2-binary`, `python-dotenv` | Secure SSL database connectivity and environment management |
| **Cloud Automation** | GitHub Actions (Cron) | Serverless hourly scheduling without local machine dependency |
| **Forecasting & UI** | Scikit-learn, Streamlit *(Planned)* | Short-term AQI/temperature prediction and interactive visualization |

---

## 🗄️ Database Schema

Data is stored in the `weather_aqi` table on Neon PostgreSQL with a composite unique constraint on `(recorded_at, city)` to guarantee idempotency:

```sql
CREATE TABLE IF NOT EXISTS weather_aqi (
    id SERIAL PRIMARY KEY,
    recorded_at TIMESTAMP NOT NULL,
    city VARCHAR(100) NOT NULL,
    temperature_c FLOAT,
    humidity_pct INT,
    wind_speed_kmh FLOAT,
    pm10 FLOAT,
    pm2_5 FLOAT,
    us_aqi INT,
    aqi_category VARCHAR(50),
    UNIQUE (recorded_at, city)
);
```

---

## 📂 Repository Structure

```text
weather-aqi-pipeline/
├── .github/
│   └── workflows/
│       └── etl_schedule.yml    # Hourly GitHub Actions cron workflow
├── src/
│   ├── extract.py              # Fetches live weather & AQI JSON from Open-Meteo
│   ├── transform.py            # Cleans data & assigns AQI health categories
│   ├── load.py                 # Loads transformed records into Neon PostgreSQL
│   └── forecast.py             # [Upcoming] Time-series ML forecasting model
├── app.py                      # [Upcoming] Interactive Streamlit web dashboard
├── .gitignore                  # Excludes .venv/ and .env secrets
├── requirements.txt            # Python package dependencies
└── README.md                   # Project documentation
```

---

## 🚀 Local Setup & Installation

### 1. Clone the Repository
```bash
git clone [https://github.com/amanaminnalbandh/weather-aqi-pipeline.git](https://github.com/amanaminnalbandh/weather-aqi-pipeline.git)
cd weather-aqi-pipeline
```

### 2. Create and Activate a Virtual Environment
**Windows (PowerShell):**
```powershell
py -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the project root and add your Neon PostgreSQL connection string:
```env
DATABASE_URL="postgresql://user:password@your-neon-host/neondb?sslmode=require"
```

### 5. Run the ETL Pipeline Manually
```bash
python src/load.py
```

---

## ☁️ Cloud Automation Setup

To run this pipeline automatically in the cloud:
1. Fork or push this repository to GitHub.
2. Navigate to **Settings → Secrets and variables → Actions** in your repository.
3. Add a new repository secret named `DATABASE_URL` containing your Neon connection string.
4. Open the **Actions** tab, select **Hourly Weather and AQI ETL**, and enable workflows (or click **Run workflow** to trigger an immediate run).

---

## 🗺️ Roadmap

- [x] **Extract & Transform:** Live Open-Meteo weather and AQI ingestion with Pandas cleaning.
- [x] **Cloud Storage:** Serverless PostgreSQL integration on Neon with duplicate protection.
- [x] **Cloud Orchestration:** Automated hourly execution via GitHub Actions.
- [ ] **Historical Backfill:** Ingest 30+ days of historical archive data to bootstrap model training.
- [ ] **ML Forecasting:** Train a regression/time-series model (`src/forecast.py`) to predict 24-hour AQI trends.
- [ ] **Live Dashboard:** Build and deploy an interactive Streamlit app (`app.py`) connected to Neon.

---

## 👤 Author

**Amanul Amin Nalbandh**  
GitHub: [@amanaminnalbandh](https://github.com/amanaminnalbandh)
