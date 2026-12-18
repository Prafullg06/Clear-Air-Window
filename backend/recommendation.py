from math import radians, sin, cos, asin, sqrt, isfinite
from datetime import datetime, timezone

def distance(a, b):
    lat1, lat2 = radians(a["latitude"]), radians(b["latitude"])
    dlat = lat2 - lat1
    dlon = radians(b["longitude"] - a["longitude"])
    h = sin(dlat/2)**2 + cos(lat1)*cos(lat2)*sin(dlon/2)**2
    return 6371 * 2 * asin(sqrt(min(1, h)))

def evaluate(ground, readings, now=None):
    now = now or datetime.now(timezone.utc)
    candidates = []
    for r in readings:
        try:
            age = (now - datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00"))).total_seconds()/60
            d = distance(ground, r)
            pm = float(r["pm25"])
            if not isfinite(pm) or pm < 0 or not 0 <= age <= 120 or d > 5:
                continue
            confidence = 100*(0.5*max(0, 1-d/10)+0.5*max(0, 1-age/240))
            candidates.append({**r, "pm25": pm, "distance_km": round(d, 2), "age_minutes": round(age, 1), "confidence": round(confidence, 1)})
        except (KeyError, ValueError, TypeError):
            continue
    best = max(candidates, key=lambda r: r["confidence"], default=None)
    return {"ground": ground, "reading": best}

def compare(grounds, readings):
    results = [evaluate(g, readings) for g in grounds]
    eligible = [r for r in results if r["reading"] and r["reading"]["confidence"] >= 75]
    best = min(eligible, key=lambda r: r["reading"]["pm25"], default=None)
    return {"grounds": results, "preferred": best, "note": "Relative PM2.5 comparison only; not a guarantee of safe outdoor activity."}
