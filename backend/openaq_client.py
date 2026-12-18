import os
import requests

BASE = "https://api.openaq.org/v3"

def get(path, **params):
    key = os.environ["OPENAQ_API_KEY"]
    r = requests.get(BASE + path, headers={"X-API-Key": key}, params=params, timeout=20)
    r.raise_for_status()
    return r.json()["results"]

def nearby(ground):
    locations = get("/locations", coordinates=f"{ground['latitude']},{ground['longitude']}", radius=10000, limit=100)
    readings = []
    for location in locations:
        sensors = {s["id"] for s in location.get("sensors", []) if s.get("parameter", {}).get("name") == "pm25" and s.get("parameter", {}).get("units") in ("µg/m³", "µg/m3", "ug/m3")}
        if not sensors:
            continue
        for reading in get(f"/locations/{location['id']}/latest", limit=100):
            if reading.get("sensorsId") not in sensors:
                continue
            coords = location.get("coordinates") or {}
            if coords.get("latitude") is None or coords.get("longitude") is None:
                continue
            readings.append({"station": location.get("name"), "station_id": location["id"], "latitude": coords["latitude"], "longitude": coords["longitude"], "pm25": reading["value"], "timestamp": reading["datetime"]["utc"]})
    return readings
