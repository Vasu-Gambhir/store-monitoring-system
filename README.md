# Store Monitoring API

Backend API system for monitoring restaurant uptime/downtime based on periodic polling data.  
This project loads CSVs into a PostgreSQL database, calculates uptime/downtime, and exposes a FastAPI backend for report generation.

---

## Getting Started

First, clone the repository:

```bash
git clone https://github.com/Vasu-Gambhir/store-monitoring-system.git
cd <your-repo-folder>
```

## ⚙️ Setup Instructions

### 1. Database Setup

You have two choices here:

#### Option A: Local PostgreSQL with Docker

If you want to spin up Postgres locally:

```bash
# Pull and run PostgreSQL container
docker run --name store-monitoring-db \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_DB=store_monitoring \
  -p 5432:5432 \
  -d postgres:13
```

#### Option B: Use a Cloud Database (NeonDB, Aiven, etc.)

- Create a free project on [Neon](https://neon.tech) (or your favorite cloud provider).
- Copy the connection string from the dashboard.

---

### 2. Environment Variables

We’re using `python-dotenv` so the app automatically reads from a `.env` file.

Create a `.env` file in the project root:

```
DATABASE_URL=postgresql://username:password@localhost:5432/store_monitoring
```

> ⚠️ Important: Never commit `.env` with real passwords to GitHub.  
> On production servers, you can set this directly as an environment variable instead.

---

### 3. Install Dependencies

Make sure you’re inside a virtual environment (recommended), then install:

```bash
pip install -r requirements.txt
```

Dependencies include:

- `fastapi` (API framework)
- `uvicorn` (server)
- `sqlalchemy` (ORM)
- `psycopg2-binary` (Postgres driver)
- `pandas` + `pytz` (data wrangling + timezone handling)
- `python-dotenv` (env file support)

---

### 4. Download the Data Folder

Since the dataset is too large to be stored in GitHub, you need to download it manually:

1. Download the `data/` folder from this Google Drive link:  
   👉 [Download Data Folder](https://drive.google.com/drive/folders/1tZxNqOI1F5P0QYgzRr8Wk3IFVJ5GzLDL?usp=sharing)

2. Place the entire `data/` folder inside the cloned repository root so the structure looks like:

```
store-monitoring-system/
├── app/
├── data/                # <-- put the downloaded folder here
│   ├── stores.csv
│   ├── business_hours.csv
│   ├── poll_data.csv
├── requirements.txt
├── run.py
├── load_data.py
```

---

### 5. Load Data into Database

```bash
python load_data.py
```

This script:

- Creates all required tables
- Loads the CSV data into Postgres

If the DB connection fails here, double-check your `.env` file.

---

### 6. Run the Application

```bash
python run.py
```

Server should start at:  
👉 http://localhost:8000

Interactive API docs:  
👉 http://localhost:8000/docs

---

## 🧪 Testing the API

### Swagger UI (Recommended)

1. Run the server with `python run.py`
2. Open http://localhost:8000/docs
3. Use the “Try it out” buttons to test:
   - **POST /trigger_report** → start generating a report
   - **GET /get_report/{report_id}** → Enter the report_id from step above to check status or download CSV
   - **GET /health** → quick health check

### Command Line with curl

```bash
# 1. Trigger report
curl -X POST http://localhost:8000/trigger_report

# 2. Check status (replace with real report_id from step 1)
curl http://localhost:8000/get_report/your-report-id

# 3. Download CSV when complete
curl -o report.csv http://localhost:8000/get_report/your-report-id
```

---

## 📂 Project Structure

```
app/
├── api/endpoints.py          # API routes
├── services/report_service.py # Business logic for reports
├── utils/data_loader.py      # CSV loading helpers
├── utils/time_calculator.py  # Uptime/downtime calculations
├── database.py               # Database config (loads DATABASE_URL from .env)
├── schemas.py                # SQLAlchemy models
├── main.py                   # FastAPI entry point
data/                         # CSV data folder (download separately)
reports/                      # Generated reports (created on demand)
```

---

## 🚀 Quick Notes for Developers

- Reports are saved under `reports/` as CSV files.
- `.env` is used locally, but production should rely on real environment variables.
- If you run into DB connection issues, run:

```bash
echo $DATABASE_URL   # Mac/Linux
echo %DATABASE_URL%  # Windows
```

to confirm it’s being picked up.
