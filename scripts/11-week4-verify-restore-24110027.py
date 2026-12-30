#!/usr/bin/env python3
"""Verify restored PostgreSQL data through a temporary read-only VPC Lambda."""
import io
import json
import os
import sys
import urllib.request
import uuid
import zipfile

import boto3


PROBE = '''
import os
from contextlib import closing
from rds_report import connect, load_inventory_from_rds

def handler(event, context):
    with closing(connect()) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT current_database(), ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid()")
        database, tls, version = cursor.fetchone()
        cursor.execute("SELECT inet_server_addr()::text")
        address = cursor.fetchone()[0]
        cursor.close()
        rows = load_inventory_from_rds(conn)
    return {
        "database": database, "tls": tls, "tls_version": version,
        "host": os.environ["DB_HOST"], "server_address": address, "inventory_rows": len(rows),
        "sample": [list(row) for row in rows if row[0] in event["expected_skus"]],
    }
'''


def main():
    aws = boto3.Session(region_name=os.environ.get("AWS_REGION", "us-east-1"))
    account = aws.client("sts").get_caller_identity()["Account"]
    if account != "595433644752":
        raise SystemExit(f"Unexpected AWS account {account}")

    rds = aws.client("rds")
    restored = rds.describe_db_instances(
        DBInstanceIdentifier=os.environ.get("RESTORE_DB_ID", "inv-alerts-w4-restore-24110027")
    )["DBInstances"][0]
    tags = {item["Key"]: item["Value"] for item in restored["TagList"]}
    if (tags.get("Owner"), tags.get("Week"), tags.get("Project")) != (
        "24110027", "Week4", "InventoryStockAlerts"
    ):
        raise SystemExit("Target lacks the project restore tags")
    if restored["DBInstanceStatus"] != "available" or restored["PubliclyAccessible"] or not restored["StorageEncrypted"]:
        raise SystemExit("Restore must be available, private and encrypted")
    endpoint = restored["Endpoint"]["Address"]
    functions = aws.client("lambda")
    source = functions.get_function(
        FunctionName=os.environ.get("REPORT_FN", "inventory-reports-rds-24110027-dev")
    )
    cfg = source["Configuration"]
    source_env = cfg["Environment"]["Variables"]
    env = {key: source_env[key] for key in ("DB_NAME", "DB_USER", "DB_PASSWORD", "RDS_CA_BUNDLE")}
    env.update(DB_HOST=endpoint, DB_PORT=str(restored["Endpoint"]["Port"]))
    with urllib.request.urlopen(source["Code"]["Location"], timeout=30) as response:
        package = io.BytesIO(response.read())
    with zipfile.ZipFile(package, "a", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("week4_restore_probe.py", PROBE)

    name = "inventory-w4-restore-probe-" + uuid.uuid4().hex[:10]
    functions.create_function(
        FunctionName=name, Runtime=cfg["Runtime"], Role=cfg["Role"],
        Handler="week4_restore_probe.handler", Timeout=30, Code={"ZipFile": package.getvalue()},
        VpcConfig={key: cfg["VpcConfig"][key] for key in ("SubnetIds", "SecurityGroupIds")},
        Environment={"Variables": env},
        Tags={"Project": "InventoryStockAlerts", "Owner": "24110027", "Week": "Week4"},
    )
    try:
        functions.get_waiter("function_active_v2").wait(FunctionName=name)
        expected = json.loads(os.environ.get(
            "EXPECTED_SNAPSHOT_ROWS", '{"SKU-TEST-1797521268":4,"SKU-W3-1798175753":4}'
        ))
        response = functions.invoke(FunctionName=name, Payload=json.dumps({"expected_skus": list(expected)}).encode())
        result = json.loads(response["Payload"].read())
        if "FunctionError" in response:
            raise RuntimeError(f"Probe failed ({result.get('errorType', 'unknown')})")
        quantities = {sku: quantity for sku, _, quantity, _ in result["sample"]}
        print(json.dumps(result), flush=True)
        if result["host"] != endpoint or result["tls"] is not True or quantities != expected:
            raise SystemExit(f"Unexpected restore rows or TLS. Expected quantities {expected}")
        print("RESTORE_DATA_VERIFIED", flush=True)
    finally:
        functions.delete_function(FunctionName=name)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError:
        sys.exit("Unable to download the report Lambda deployment archive")
