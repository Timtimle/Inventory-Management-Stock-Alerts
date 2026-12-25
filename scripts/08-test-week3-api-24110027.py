#!/usr/bin/env python3
"""Week 3 API checks with SigV4 (24110027). Run in AWS CloudShell:

  API_URL=https://xxxx.execute-api.us-east-1.amazonaws.com python3 scripts/08-test-week3-api-24110027.py
  READER_PASSWORD=... python3 scripts/08-test-week3-api-24110027.py reader   # create read-only DB login

Prints only status codes and non-secret fields.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

API = os.environ["API_URL"].rstrip("/")
REGION = os.environ.get("AWS_REGION", "us-east-1")
CREDS = boto3.Session().get_credentials().get_frozen_credentials()


def call(method, path, body=None, signed=True):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    if signed:
        req = AWSRequest(method=method, url=API + path, data=data, headers=headers)
        SigV4Auth(CREDS, "execute-api", REGION).add_auth(req)
        headers = dict(req.headers)
    request = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as err:
        raw = err.read() or b"{}"
        try:
            return err.code, json.loads(raw)
        except ValueError:
            return err.code, {"raw": raw.decode(errors="replace")[:200]}


def show(step, status, body, expect):
    mark = "PASS" if status == expect else "FAIL"
    print(f"[{mark}] {step}: HTTP {status} (expect {expect}) {json.dumps(body, default=str)[:300]}")
    return status == expect


def reader():
    password = os.environ["READER_PASSWORD"]
    status, body = call("POST", "/admin/report-reader", {"password": password})
    sys.exit(0 if show("create read-only login inv_report_reader", status, body, 200) else 1)


def main():
    results = []
    status, body = call("GET", "/health", signed=False)
    results.append(show("unsigned GET /health is rejected", status, body, 403))
    status, body = call("GET", "/health")
    results.append(show("signed GET /health (TLS info)", status, body, 200))
    status, body = call("POST", "/admin/init-db")
    results.append(show("POST /admin/init-db", status, body, 200))

    sku = f"SKU-W3-{int(time.time())}"
    status, body = call("POST", "/products", {"sku": sku, "name": "Wireless Mouse", "unit": "pcs",
                                              "reorder_threshold": 5, "initial_quantity": 20})
    results.append(show(f"POST /products {sku} qty 20", status, body, 201))
    product_id = body.get("product", {}).get("id")
    status, body = call("POST", "/stock/in", {"product_id": product_id, "quantity": 10, "note": "W3 restock"})
    results.append(show("POST /stock/in +10 -> 30", status, body, 200))
    status, body = call("POST", "/stock/out", {"product_id": product_id, "quantity": 26, "note": "W3 order"})
    results.append(show("POST /stock/out -26 -> 4", status, body, 200))
    status, body = call("POST", "/stock/out", {"product_id": product_id, "quantity": 100, "note": "W3 overdraw"})
    results.append(show("POST /stock/out -100 rolled back", status, body, 400))
    status, body = call("GET", "/inventory?low_stock=true")
    item = next((i for i in body.get("items", []) if i.get("product_id") == product_id), {})
    results.append(show("GET /inventory still 4 after rollback", status,
                        {"product_id": product_id, "quantity_on_hand": item.get("quantity_on_hand")},
                        200 if item.get("quantity_on_hand") == 4 else -1))
    status, body = call("GET", f"/movements?product_id={product_id}")
    results.append(show("GET /movements has 3 rows (IN initial, IN, OUT)", status,
                        {"count": len(body.get("items", []))}, 200 if len(body.get("items", [])) == 3 else -1))
    print(f"\n{sum(results)}/{len(results)} checks passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    reader() if sys.argv[1:] == ["reader"] else main()
