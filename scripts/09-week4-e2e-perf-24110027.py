#!/usr/bin/env python3
"""Week 4 E2E integration, integrated RDS report, and API performance benchmark (24110027).

Run on AWS terminal / CloudShell:
  API_URL="https://xxxx.execute-api.us-east-1.amazonaws.com" \
  REPORT_FN="inventory-reports-rds-24110027-dev" \
  python3 scripts/09-week4-e2e-perf-24110027.py
"""
import concurrent.futures
import csv
import io
import json
import math
import os
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest


STANDARD_SKUS = [
    ("SKU001", "USB-C Cable", "pcs", 5, 3),
    ("SKU002", "Laptop Stand", "pcs", 5, 18),
    ("SKU003", "Wireless Mouse", "pcs", 4, 0),
    ("SKU004", "HDMI Adapter", "pcs", 5, 5),
]


def signed_call(api_url, creds, region, method, path, body=None, signed=True, timeout=30):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    url = api_url.rstrip("/") + path
    if signed:
        req = AWSRequest(method=method, url=url, data=data, headers=headers)
        SigV4Auth(creds, "execute-api", region).add_auth(req)
        headers = dict(req.headers)
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            payload = resp.read()
            ms = (time.perf_counter() - t0) * 1000.0
            return resp.status, json.loads(payload or b"{}"), ms
    except urllib.error.HTTPError as err:
        with err:
            raw = err.read() or b"{}"
        ms = (time.perf_counter() - t0) * 1000.0
        try:
            return err.code, json.loads(raw), ms
        except ValueError:
            return err.code, {"raw": raw.decode("utf-8", errors="replace")[:200]}, ms


def summarize_latencies(latencies_ms):
    """Compute min, avg, p50, p95, max in milliseconds."""
    if not latencies_ms:
        return {"count": 0, "min_ms": 0.0, "avg_ms": 0.0, "p50_ms": 0.0, "p95_ms": 0.0, "max_ms": 0.0}
    ordered = sorted(latencies_ms)
    n = len(ordered)

    def pct(p):
        idx = max(0, min(n - 1, math.ceil((p / 100.0) * n) - 1))
        return round(ordered[idx], 2)

    return {
        "count": n,
        "min_ms": round(ordered[0], 2),
        "avg_ms": round(sum(ordered) / n, 2),
        "p50_ms": pct(50),
        "p95_ms": pct(95),
        "max_ms": round(ordered[-1], 2),
    }


def parse_csv_skus(csv_bytes):
    """Return {sku: (name, quantity, threshold, status)} from report CSV bytes."""
    text = csv_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    return {
        row["sku"]: (row["name"], int(row["quantity"]), int(row["threshold"]), row["status"])
        for row in reader
    }


def run_e2e_and_report(api_url, creds, region, lambda_client, s3_client, report_fn):
    print("=== 1) E2E BACKEND + INTEGRATED REPORT CHECK ===")
    st, body, ms = signed_call(api_url, creds, region, "GET", "/health", signed=False)
    assert st == 403, f"Expected 403 for unsigned /health, got {st}"
    print(f"[PASS] Unsigned GET /health -> HTTP {st} ({ms:.1f} ms)")

    st, body, ms = signed_call(api_url, creds, region, "GET", "/health")
    assert st == 200 and body["tls"]["active"] and body["tls"]["ca_verified"], f"/health failed: {st} {body}"
    print(f"[PASS] Signed GET /health -> HTTP 200 TLS={body['tls']} ({ms:.1f} ms)")

    st, body, _ = signed_call(api_url, creds, region, "GET", "/products")
    assert st == 200, f"GET /products failed: {st} {body}"
    existing = {item["sku"]: item for item in body.get("items", [])}
    for sku, name, unit, thr, qty in STANDARD_SKUS:
        if sku not in existing:
            c_st, c_body, _ = signed_call(
                api_url, creds, region, "POST", "/products",
                {"sku": sku, "name": name, "unit": unit, "reorder_threshold": thr, "initial_quantity": qty},
            )
            assert c_st == 201, f"Seed {sku} failed: {c_st} {c_body}"
            print(f"[SEED] Created {sku} (qty={qty}, threshold={thr})")

    w4_sku = f"SKU-W4-{uuid.uuid4().hex[:12]}"
    st, body, _ = signed_call(
        api_url, creds, region, "POST", "/products",
        {"sku": w4_sku, "name": "Docking Station", "unit": "pcs", "reorder_threshold": 5, "initial_quantity": 10},
    )
    assert st == 201, f"Create {w4_sku} failed: {st} {body}"
    pid = body["product"]["id"]

    st, body, _ = signed_call(api_url, creds, region, "POST", "/stock/in", {"product_id": pid, "quantity": 5, "note": "W4 restock"})
    assert st == 200 and body["quantity_on_hand"] == 15
    st, body, _ = signed_call(api_url, creds, region, "POST", "/stock/out", {"product_id": pid, "quantity": 12, "note": "W4 order"})
    assert st == 200 and body["quantity_on_hand"] == 3
    st, body, _ = signed_call(api_url, creds, region, "POST", "/stock/out", {"product_id": pid, "quantity": 50, "note": "W4 overdraw"})
    assert st == 400 and body.get("error") == "INSUFFICIENT_STOCK"
    print(f"[PASS] E2E CRUD + IN/OUT + Rollback for {w4_sku} (final qty=3, LOW_STOCK)")

    inv_st, inv_body, _ = signed_call(api_url, creds, region, "GET", "/inventory")
    assert inv_st == 200
    inv_map = {item["sku"]: item for item in inv_body.get("items", [])}
    assert inv_map[w4_sku]["quantity_on_hand"] == 3
    st, movements, _ = signed_call(api_url, creds, region, "GET", f"/movements?product_id={pid}")
    assert st == 200 and len(movements["items"]) == 3, f"Unexpected stock history: {st} {movements}"

    resp = lambda_client.invoke(FunctionName=report_fn, Payload=b"{}")
    assert resp["StatusCode"] == 200 and "FunctionError" not in resp, f"Report Lambda failed: {resp}"
    rpt = json.loads(resp["Payload"].read())
    csv_obj = s3_client.get_object(Bucket=rpt["bucket"], Key=rpt["keys"]["csv"])
    pdf_obj = s3_client.get_object(Bucket=rpt["bucket"], Key=rpt["keys"]["pdf"])
    csv_skus = parse_csv_skus(csv_obj["Body"].read())
    with pdf_obj["Body"] as pdf_stream:
        pdf = pdf_stream.read()
    assert pdf.startswith(b"%PDF-1.4") and b"%%EOF" in pdf[-100:], "Invalid PDF file"
    assert w4_sku in csv_skus and csv_skus[w4_sku] == ("Docking Station", 3, 5, "LOW_STOCK")
    for sku, *_ in STANDARD_SKUS:
        assert sku in csv_skus, f"Missing {sku} in integrated CSV report"
    print(f"[PASS] Integrated Report: {rpt['rows']} rows -> s3://{rpt['bucket']}/{rpt['keys']['csv']} & .pdf")
    return {"test_sku": w4_sku, "report": rpt}


def run_perf_benchmark(api_url, creds, region, total_requests=20, concurrency=4):
    print(f"\n=== 2) API PERFORMANCE BENCHMARK ({total_requests} signed GET /inventory, concurrency={concurrency}) ===")
    # Warm up Lambda/RDS connection first
    signed_call(api_url, creds, region, "GET", "/health")

    def worker(_):
        return signed_call(api_url, creds, region, "GET", "/inventory")

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        outcomes = list(pool.map(worker, range(total_requests)))

    ok_latencies = [ms for st, _, ms in outcomes if st == 200]
    throttled = sum(1 for st, _, _ in outcomes if st == 429)
    errors = sum(1 for st, _, _ in outcomes if st not in (200, 429))
    stats = summarize_latencies(ok_latencies)
    print(f"[PERF] HTTP 200={len(ok_latencies)}/{total_requests}, HTTP 429={throttled}, Errors={errors}")
    print(f"[PERF] Latency (ms): {json.dumps(stats)}")
    return {"total": total_requests, "ok": len(ok_latencies), "throttled_429": throttled, "errors": errors, "latency": stats}


def main():
    api_url = os.environ["API_URL"].rstrip("/")
    report_fn = os.environ.get("REPORT_FN", "inventory-reports-rds-24110027-dev")
    region = os.environ.get("AWS_REGION", "us-east-1")
    session = boto3.Session(region_name=region)
    creds = session.get_credentials().get_frozen_credentials()
    lambda_client = session.client("lambda")
    s3_client = session.client("s3")

    e2e = run_e2e_and_report(api_url, creds, region, lambda_client, s3_client, report_fn)
    perf = run_perf_benchmark(api_url, creds, region)
    print("\nSUMMARY:", json.dumps({
        "utc": datetime.now(timezone.utc).isoformat(),
        "region": region,
        "e2e": e2e,
        "perf": perf,
    }))
    if perf["errors"] or not perf["ok"]:
        raise SystemExit("Benchmark returned unexpected HTTP errors or no successful requests")


if __name__ == "__main__":
    main()
