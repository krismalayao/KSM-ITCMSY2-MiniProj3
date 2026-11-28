import time
import uuid

import boto3
from boto3.dynamodb.conditions import Key
from flask import Flask, jsonify, request

REGION = "us-east-1"
TABLE_NAME = "WallOfMessages"
PAGE_ID = "home"

app = Flask(__name__)
table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)


@app.get("/api/messages")
def list_messages():
    result = table.query(
        KeyConditionExpression=Key("pageId").eq(PAGE_ID),
        ScanIndexForward=False,
        Limit=50,
    )
    return jsonify(result["Items"])


@app.post("/api/messages")
def add_message():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()[:100]
    message = str(data.get("message", "")).strip()[:1000]
    if not name or not message:
        return jsonify(error="Name and message are required."), 400
    table.put_item(
        Item={
            "pageId": PAGE_ID,
            "createdAt": f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:6]}",
            "name": name,
            "message": message,
        }
    )
    return jsonify(ok=True), 201