from datetime import datetime, timezone
from backend.recommendation import evaluate, distance

def test_distance_and_freshness():
    g = {"latitude": 18.52, "longitude": 73.85}
    now = datetime(2026, 12, 18, 12, tzinfo=timezone.utc)
    r = {**g, "timestamp": "2026-12-18T11:45:00Z", "pm25": 40}
    assert distance(g, g) == 0
    assert evaluate(g, [r], now)["reading"]["confidence"] > 90
    assert evaluate(g, [{**r, "timestamp": "2026-12-18T08:00:00Z"}], now)["reading"] is None

def test_missing():
    assert evaluate({"latitude":0,"longitude":0}, [])["reading"] is None
