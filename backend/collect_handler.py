import json
from pathlib import Path
from openaq_client import nearby
from database import save

def handler(event, context):
    grounds = json.loads(Path(__file__).with_name("grounds.json").read_text())
    readings = {}
    for ground in grounds:
        for r in nearby(ground):
            readings[(r["station_id"], r["timestamp"])] = r
    save(list(readings.values()))
    return {"collected": len(readings)}
