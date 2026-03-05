
import duckdb

con = duckdb.connect("database/fleet_telemetry.db")

tables = con.execute("SHOW TABLES").fetchall()

print("Tables in DB:")
print(tables)