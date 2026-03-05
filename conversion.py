import duckdb

con = duckdb.connect("database/fleet_telemetry.db")

con.execute("""
COPY fact_trip_summary
TO 'powerbi/fact_trip_summary.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY fact_daily_vehicle_summary
TO 'powerbi/fact_daily_vehicle_summary.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY fact_anomaly_events
TO 'powerbi/fact_anomaly_events.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY dim_vehicle
TO 'powerbi/dim_vehicle.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY dim_customer
TO 'powerbi/dim_customer.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY dim_driver
TO 'powerbi/dim_driver.parquet'
(FORMAT PARQUET)
""")

con.execute("""
COPY dim_time
TO 'powerbi/dim_time.parquet'
(FORMAT PARQUET)
""")