import duckdb
import pandas as pd


# -----------------------------
# Connect to DuckDB
# -----------------------------
def connect_db():

    con = duckdb.connect("database/fleet_telemetry.db")

    return con


# -----------------------------
# Create Dimension Tables
# -----------------------------
def create_dimensions(con, vehicles, drivers, customers, telemetry):

    # -------------------------
    # Customer Dimension
    # -------------------------
    dim_customer = customers[
        ["customer_id", "customer_name", "city", "industry"]
    ]

    con.register("dim_customer_df", dim_customer)

    con.execute("""
    CREATE OR REPLACE TABLE dim_customer AS
    SELECT * FROM dim_customer_df
    """)


    # -------------------------
    # Vehicle Dimension
    # -------------------------
    dim_vehicle = vehicles[
        ["vehicle_id", "vehicle_number", "vehicle_type",
         "customer_id", "registration_date"]
    ]

    con.register("dim_vehicle_df", dim_vehicle)

    con.execute("""
    CREATE OR REPLACE TABLE dim_vehicle AS
    SELECT * FROM dim_vehicle_df
    """)


    # -------------------------
    # Driver Dimension
    # -------------------------
    dim_driver = drivers[
        ["driver_id", "driver_name", "phone",
         "license_number", "vehicle_id", "joining_date"]
    ]

    con.register("dim_driver_df", dim_driver)

    con.execute("""
    CREATE OR REPLACE TABLE dim_driver AS
    SELECT * FROM dim_driver_df
    """)


    # -------------------------
    # Date Dimension
    # -------------------------
    dates = pd.DataFrame({
        "date": pd.to_datetime(
            telemetry["event_timestamp"]
        ).dt.date.unique()
    })

    dates["date"] = pd.to_datetime(dates["date"])

    dates["day"] = dates["date"].dt.day
    dates["month"] = dates["date"].dt.month
    dates["year"] = dates["date"].dt.year
    dates["weekday"] = dates["date"].dt.day_name()

    con.register("dim_date_df", dates)

    con.execute("""
    CREATE OR REPLACE TABLE dim_date AS
    SELECT * FROM dim_date_df
    """)


    # -------------------------
    # Time Dimension (FIXED)
    # -------------------------
    times = []

    for h in range(24):
        for m in range(60):

            times.append({
                "hour": h,
                "minute": m
            })

    times = pd.DataFrame(times)

    con.register("dim_time_df", times)

    con.execute("""
    CREATE OR REPLACE TABLE dim_time AS
    SELECT * FROM dim_time_df
    """)


# -----------------------------
# Fact Tables
# -----------------------------
def load_fact_trip(con, trip_summary):

    con.register("trip_summary_df", trip_summary)

    con.execute("""
    CREATE OR REPLACE TABLE fact_trip_summary AS
    SELECT * FROM trip_summary_df
    """)


def load_fact_daily(con, daily_summary):

    con.register("daily_summary_df", daily_summary)

    con.execute("""
    CREATE OR REPLACE TABLE fact_daily_vehicle_summary AS
    SELECT * FROM daily_summary_df
    """)


def load_fact_anomaly(con, anomaly_events):

    con.register("anomaly_events_df", anomaly_events)

    con.execute("""
    CREATE OR REPLACE TABLE fact_anomaly_events AS
    SELECT * FROM anomaly_events_df
    """)


# -----------------------------
# Master Warehouse Loader
# -----------------------------
def load_datawarehouse(
        vehicles,
        drivers,
        customers,
        telemetry,
        trip_summary,
        daily_summary,
        anomaly_events):

    con = connect_db()

    print("Creating dimension tables")

    create_dimensions(
        con,
        vehicles,
        drivers,
        customers,
        telemetry
    )
    print("Loading fact tables")

    load_fact_trip(con, trip_summary)
    load_fact_daily(con, daily_summary)
    load_fact_anomaly(con, anomaly_events)
    

    print("Warehouse load completed")

    con.close()




