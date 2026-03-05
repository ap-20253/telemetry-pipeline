
---

# Setup Instructions

This guide explains how to run the **Fleet Telemetry Data Pipeline** and reproduce the analytics datasets used in the Power BI dashboard.

The pipeline performs:

* Data ingestion from raw telemetry files
* Data cleaning and transformation
* Feature engineering
* Aggregated fact table generation
* Anomaly detection
* Loading results into **DuckDB** and exporting datasets for **Power BI**

---

# 1. Prerequisites

Ensure the following software is installed.

| Tool             | Version |
| ---------------- | ------- |
| Python           | 3.9+    |
| Git              | Latest  |
| Power BI Desktop | Latest  |

Download Power BI Desktop:
[https://powerbi.microsoft.com/en-us/desktop/](https://powerbi.microsoft.com/en-us/desktop/)

---

# 2. Clone the Repository

Clone the project from GitHub.

```bash
git clone https://github.com/<your-username>/telemetry-pipeline.git
cd telemetry-pipeline
```

---

# 3. Create Python Virtual Environment

Create and activate a virtual environment.

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Mac / Linux

```bash
python -m venv venv
source venv/bin/activate
```

---

# 4. Install Dependencies

Install the required Python libraries.

```bash
pip install pandas duckdb pyarrow numpy geopy
```

These libraries are used for:

| Library | Purpose               |
| ------- | --------------------- |
| pandas  | Data processing       |
| duckdb  | Analytical database   |
| pyarrow | Parquet file handling |
| numpy   | Numerical operations  |
| geopy   | Distance calculation  |

---

# 5. Project Directory Structure

```text
fleet-telemetry-pipeline
│
├── data
│   ├── Raw-data
│   │   ├── telemetry_events.parquet
│   │   ├── vehicles.csv
│   │   ├── drivers.csv
│   │   ├── customers.csv
│   │   └── trips.csv
│   │
│   └── Processed
│       ├── telemetry_clean.parquet
│       ├── fact_trip_summary.parquet
│       ├── fact_daily_vehicle_summary.parquet
│       └── fact_anomaly_events.parquet
│
├── database
│   └── fleet_telemetry.db
│
├── etl
│   ├── transform.py
│   ├── facts.py
│   └── load_to_duckdb.py
│
├── powerbi
│   ├── dim_customer.parquet
│   ├── dim_driver.parquet
│   ├── dim_vehicle.parquet
│   ├── fact_trip_summary.parquet
│   ├── fact_daily_vehicle_summary.parquet
│   └── fact_anomaly_events.parquet
│
├── main_pipeline.py
├── conversion.py
└── test.py
```

---

# 6. Run the ETL Pipeline

Execute the pipeline from the root project folder.

```bash
python main_pipeline.py
```

The pipeline will perform the following steps:

### Step 1 — Data Extraction

Load raw telemetry and master data files from:

```
data/Raw-data
```

---

### Step 2 — Data Cleaning

The transformation step removes:

* Duplicate telemetry events
* Invalid GPS coordinates
* Negative speed values
* Missing vehicle references

Output:

```
data/Processed/telemetry_clean.parquet
```

---

### Step 3 — Feature Engineering

Additional fields are derived:

* trip distance calculation
* running hours
* idle duration
* stoppage detection

---

### Step 4 — Fact Table Generation

Three analytical tables are created:

| Table                      | Description               |
| -------------------------- | ------------------------- |
| fact_trip_summary          | Trip level metrics        |
| fact_daily_vehicle_summary | Daily vehicle performance |
| fact_anomaly_events        | Detected safety anomalies |

Output location:

```
data/Processed/
```

---

### Step 5 — Anomaly Detection

The system detects fleet anomalies including:

**Overspeeding**

| Vehicle Type | Speed Limit |
| ------------ | ----------- |
| BIKE         | 60 km/h     |
| 3W           | 50 km/h     |
| LCV          | 80 km/h     |
| HCV          | 70 km/h     |

Severity rules:

```
HIGH → >20% above limit
MEDIUM → within 20%
```

---

**Excessive Idling**

Condition:

```
Ignition ON
Speed = 0
Duration > 15 minutes
```

Severity:

```
LOW → <30 minutes
MEDIUM → <1 hour
HIGH → >1 hour
```

---

**GPS Jump**

Detected when:

```
Calculated speed between two GPS points > 200 km/h
```

---

### Step 6 — Load into DuckDB

The processed tables are loaded into the analytical database:

```
database/fleet_telemetry.db
```

Tables created:

```
dim_customer
dim_vehicle
dim_driver
dim_date
fact_trip_summary
fact_daily_vehicle_summary
fact_anomaly_events
```

---

### Step 7 — Export Data for Power BI

Final analytics datasets are exported as **Parquet files** to:

```
powerbi/
```

These files are used directly in the Power BI dashboard.

---

# 7. Open the Power BI Dashboard

Open the Power BI report file:

```
fleet_dashboard.pbix
```

Load the datasets from:

```
powerbi/
```

The dashboard contains **three analytical pages**:

### Fleet Overview

* Total vehicles
* Total distance
* Fleet activity trends
* Distance by vehicle type

---

### Anomaly Analysis

* Anomaly type breakdown
* Customer vs anomaly matrix
* Top vehicles with most anomalies
* Hour vs weekday anomaly heatmap

---

### Driver Scorecard

* Driver performance KPIs
* Trip counts
* Distance covered
* Safety score
* Recent anomaly events

---

# 8. Verify Database Tables

You can verify the DuckDB database with:

```python
import duckdb

con = duckdb.connect("database/fleet_telemetry.db")

print(con.execute("SHOW TABLES").fetchall())
```

Expected tables:

```
dim_customer
dim_vehicle
dim_driver
dim_date
fact_trip_summary
fact_daily_vehicle_summary
fact_anomaly_events
```

---

# 9. Re-running the Pipeline

To regenerate all analytics tables:

```bash
python main_pipeline.py
```

This will overwrite existing processed datasets and update the DuckDB warehouse.

---

# 10. Power BI Refresh

After running the pipeline:

1. Open Power BI
2. Click **Refresh**
3. Dashboard visuals will update automatically.

---

# Project Highlights

This project demonstrates:

* End-to-end **data engineering pipeline**
* **Dimensional modeling (star schema)**
* **Fleet anomaly detection**
* **Analytical data warehouse using DuckDB**
* **Operational BI dashboard using Power BI**

---

If you'd like, I can also give you a **short 1-page architecture + data model diagram section for the README** that makes the repo look **much more professional for reviewers.**
