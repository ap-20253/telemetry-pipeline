import pandas as pd
import numpy as np


def generate_trip_summary(telemetry):

    print("Generating fact_trip_summary")
    trip_data = telemetry[telemetry["trip_id"].notna()]
    trip_summary = trip_data.groupby("trip_id").agg(
        vehicle_id=("vehicle_id","first"),
        driver_id=("driver_id","first"),
        actual_start=("event_timestamp","min"),
        actual_end=("event_timestamp","max"),
        actual_distance_km=("distance_km","sum"),
        avg_speed=("speed_kmph","mean"),
        idle_time_mins=("is_idle","sum"),
        stoppage_count=("is_idle","sum")
    ).reset_index()

    trip_summary["idle_time_mins"] = trip_summary["idle_time_mins"] / 60

    return trip_summary


def generate_daily_summary(telemetry):

    print("Generating fact_daily_vehicle_summary")

    telemetry["event_date"] = pd.to_datetime(
        telemetry["event_timestamp"]
    ).dt.date

    daily = telemetry.groupby(
        ["vehicle_id","event_date"]
    ).agg(

        total_distance_km=("distance_km","sum"),
        avg_speed=("speed_kmph","mean"),
        max_speed=("speed_kmph","max"),
        trip_count=("trip_id","nunique"),
        idle_hours=("is_idle","sum"),
        running_hours=("is_running","sum")

    ).reset_index()

    daily["idle_hours"] = daily["idle_hours"] / 3600
    daily["running_hours"] = daily["running_hours"] / 3600

    return daily

def detect_overspeed(telemetry, vehicles):

    print("Detecting overspeed anomalies")

    df = telemetry.merge(
        vehicles[["vehicle_id","vehicle_type"]],
        on="vehicle_id",
        how="left"
    )

    speed_limits = {
        "BIKE":60,
        "3W":50,
        "LCV":80,
        "HCV":70
    }

    df["speed_limit"] = df["vehicle_type"].map(speed_limits)

    overspeed = df[df["speed_kmph"] > df["speed_limit"]].copy()

    overspeed["severity"] = np.where(
        overspeed["speed_kmph"] >
        overspeed["speed_limit"] * 1.2,
        "HIGH",
        "MEDIUM"
    ).copy()

    overspeed["anomaly_type"] = "OVERSPEED"

    return overspeed


def detect_excessive_idle(telemetry):

    print("Detecting excessive idle")

    idle = telemetry[
        (telemetry["ignition_status"]=="ON") &
        (telemetry["speed_kmph"]==0)
    ].copy()

    idle["time_diff"] = idle.groupby(
        "vehicle_id"
    )["event_timestamp"].diff().dt.seconds

    idle_anomaly = idle[idle["time_diff"] > 900].copy()

    idle_anomaly["anomaly_type"] = "EXCESS_IDLE"

    idle_anomaly["severity"] = "LOW"

    return idle_anomaly


def detect_gps_jump(telemetry):

    print("Detecting GPS jump")

    telemetry["calc_speed"] = (
        telemetry["distance_km"] /
        (telemetry["time_diff_sec"]/3600)
    )

    gps_jump = telemetry[
        telemetry["calc_speed"] > 200
    ].copy()

    gps_jump["anomaly_type"] = "GPS_JUMP"

    gps_jump["severity"] = "HIGH"

    return gps_jump


def generate_anomaly_table(
    telemetry,
    vehicles
):

    overspeed = detect_overspeed(
        telemetry,
        vehicles
    )

    idle = detect_excessive_idle(
        telemetry
    )

    gps = detect_gps_jump(
        telemetry
    )

    anomalies = pd.concat(
        [overspeed,idle,gps],
        ignore_index=True
    )

    anomaly_table = anomalies[[
        "event_id",
        "vehicle_id",
        "trip_id",
        "event_timestamp",
        "latitude",
        "longitude",
        "anomaly_type",
        "severity"
    ]]

    return anomaly_table