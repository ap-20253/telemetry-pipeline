import pandas as pd
import numpy as np

def clean_telemetry(telemetry, vehicles):

    print("Starting data cleaning...")

    original_count = len(telemetry)

    # 1 Remove duplicate events
    telemetry = telemetry.drop_duplicates(subset="event_id")

    print("Duplicates removed:", original_count - len(telemetry))

    # 2 Remove invalid GPS
    telemetry = telemetry[
        (telemetry.latitude.between(6,36)) &
        (telemetry.longitude.between(68,97))
    ]

    # 3 Remove negative speeds
    telemetry = telemetry[
        telemetry.speed_kmph >= 0
    ]

    # 4 Remove orphan vehicle records
    telemetry = telemetry[
        telemetry.vehicle_id.isin(vehicles.vehicle_id)
    ]

    print("Cleaning complete")

    return telemetry


def enrich_telemetry(telemetry):

    print("Adding derived columns...")

    telemetry["event_timestamp"] = pd.to_datetime(
        telemetry["event_timestamp"]
    )

    telemetry["event_date"] = telemetry["event_timestamp"].dt.date

    telemetry["event_hour"] = telemetry["event_timestamp"].dt.hour

    telemetry["event_minute"] = telemetry["event_timestamp"].dt.minute

    return telemetry


def haversine(lat1, lon1, lat2, lon2):

    R = 6371

    lat1, lon1, lat2, lon2 = map(
        np.radians,
        [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = np.sin(dlat/2)**2 + \
        np.cos(lat1)*np.cos(lat2)*np.sin(dlon/2)**2

    c = 2 * np.arcsin(np.sqrt(a))

    return R * c

def calculate_distance(telemetry):

    print("Calculating distance travelled...")

    telemetry = telemetry.sort_values(
        ["vehicle_id","event_timestamp"]
    )

    telemetry["prev_lat"] = telemetry.groupby(
        "vehicle_id"
    )["latitude"].shift()

    telemetry["prev_lon"] = telemetry.groupby(
        "vehicle_id"
    )["longitude"].shift()

    telemetry["distance_km"] = haversine(
        telemetry["prev_lat"],
        telemetry["prev_lon"],
        telemetry["latitude"],
        telemetry["longitude"]
    )

    telemetry["distance_km"] = telemetry["distance_km"].fillna(0)

    return telemetry


def calculate_time_diff(telemetry):

    telemetry["prev_time"] = telemetry.groupby(
        "vehicle_id"
    )["event_timestamp"].shift()

    telemetry["time_diff_sec"] = (
        telemetry["event_timestamp"] -
        telemetry["prev_time"]
    ).dt.total_seconds()

    telemetry["time_diff_sec"] = telemetry["time_diff_sec"].fillna(0)

    return telemetry


def add_idle_flag(telemetry):

    telemetry["is_idle"] = np.where(
        (telemetry["ignition_status"] == "ON") &
        (telemetry["speed_kmph"] == 0),
        1,
        0
    )

    return telemetry


def add_running_flag(telemetry):

    telemetry["is_running"] = np.where(
        telemetry["speed_kmph"] > 0,
        1,
        0
    )

    return telemetry


def transform_pipeline(telemetry, vehicles):

    telemetry = clean_telemetry(telemetry, vehicles)

    telemetry = enrich_telemetry(telemetry)

    telemetry = calculate_distance(telemetry)

    telemetry = calculate_time_diff(telemetry)

    telemetry = add_idle_flag(telemetry)

    telemetry = add_running_flag(telemetry)

    print("Transformation complete")

    return telemetry