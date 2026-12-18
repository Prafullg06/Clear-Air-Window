import os
import json
from decimal import Decimal
import boto3

def table():
    return boto3.resource("dynamodb").Table(os.environ["TABLE_NAME"])

def save(readings):
    with table().batch_writer() as batch:
        for r in readings:
            item = json.loads(json.dumps(r), parse_float=Decimal)
            batch.put_item(Item=item)

def load():
    t = table()
    page = t.scan()
    items = page.get("Items", [])
    while "LastEvaluatedKey" in page:
        page = t.scan(ExclusiveStartKey=page["LastEvaluatedKey"])
        items.extend(page.get("Items", []))
    return json.loads(json.dumps(items, default=float))
