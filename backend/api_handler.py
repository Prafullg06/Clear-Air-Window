import json
from pathlib import Path
from database import load
from recommendation import compare

def handler(event, context):
    grounds = json.loads(Path(__file__).with_name("grounds.json").read_text())
    return {"statusCode": 200, "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"}, "body": json.dumps(compare(grounds, load()))}
