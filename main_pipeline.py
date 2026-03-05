import pandas as pd
from etl.transform import transform_pipeline
from etl.load_to_duckdb import load_datawarehouse
from etl.facts import (
generate_trip_summary,
generate_daily_summary,
generate_anomaly_table
)

print("Loading datasets...")

telemetry = pd.read_parquet("data/Raw-data/telemetry_events.parquet")

vehicles = pd.read_csv("data/Raw-data/vehicles.csv")
drivers = pd.read_csv("data/Raw-data/drivers.csv")
customers = pd.read_csv("data/Raw-data/customers.csv")
trips = pd.read_csv("data/Raw-data/trips.csv")

print("Data loaded successfully")

print("\nDataset sizes:")

print("Telemetry:", telemetry.shape)
print("Vehicles:", vehicles.shape)
print("Drivers:", drivers.shape)
print("Customers:", customers.shape)
print("Trips:", trips.shape)

print("\nTelemetry Columns:")
print(telemetry.columns)

telemetry["event_timestamp"] = pd.to_datetime(
    telemetry["event_timestamp"]
)

print(telemetry.dtypes)


print("\nNull values:")
print(telemetry.isnull().sum())

duplicate_events = telemetry.duplicated(
    subset="event_id"
).sum()

print("Duplicate events:", duplicate_events)


invalid_gps = telemetry[
    (telemetry.latitude == 0) |
    (telemetry.longitude == 0)
]

print("Invalid GPS records:", len(invalid_gps))


negative_speed = telemetry[
    telemetry.speed_kmph < 0
]

print("Negative speeds:", len(negative_speed))


orphan_records = telemetry[
    ~telemetry.vehicle_id.isin(vehicles.vehicle_id)
]

print("Orphan vehicle records:", len(orphan_records))

telemetry.head(10000).to_csv(
"data/processed/telemetry_preview.csv",
index=False
)

print("\nPhase 1 Completed Successfully")
print("Data loaded and validated")


print("Running transformation pipeline")

telemetry_clean = transform_pipeline(
telemetry,
vehicles
)

print("Clean telemetry shape:", telemetry_clean.shape)

telemetry_clean.to_parquet(
"data/processed/telemetry_clean.parquet",
index=False
)





print("Generating fact tables")

trip_summary = generate_trip_summary(
    telemetry_clean
)

daily_summary = generate_daily_summary(
    telemetry_clean
)

anomaly_events = generate_anomaly_table(
    telemetry_clean,
    vehicles
)


trip_summary.to_parquet(
"data/processed/fact_trip_summary.parquet",
index=False
)

daily_summary.to_parquet(
"data/processed/fact_daily_vehicle_summary.parquet",
index=False
)

anomaly_events.to_parquet(
"data/processed/fact_anomaly_events.parquet",
index=False
)


load_datawarehouse(
    vehicles,
    drivers,
    customers,
    telemetry_clean,
    trip_summary,
    daily_summary,
    anomaly_events
)