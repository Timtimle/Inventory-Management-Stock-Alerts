#!/usr/bin/env python3
"""Week 4 overall testing, cost check and cleanup for 24110008.

Run in CloudShell of account 459503953615, region us-east-1:
  python3 scripts/12-week4-overall-24110008.py inventory
  python3 scripts/12-week4-overall-24110008.py deploy --memory 128 --schedule "rate(1 minute)"
  python3 scripts/12-week4-overall-24110008.py report | schedule | versioning | low-stock | alarm
  python3 scripts/12-week4-overall-24110008.py tune
  python3 scripts/12-week4-overall-24110008.py cost
  python3 scripts/12-week4-overall-24110008.py cleanup

Each step appends what it observed to ~/week4-results.jsonl.
"""
import argparse
import base64
import csv
import hashlib
import importlib.util
import io
import json
import math
import pathlib
import re
import sys
import time
from datetime import datetime, timedelta, timezone

ACCOUNT = "459503953615"
REGION = "us-east-1"
OWNER = "24110008"
REPORT = "inventory-reports-24110008-dev"
LOW_STOCK = "inventory-low-stock-24110008"
TOPIC_ARN = f"arn:aws:sns:{REGION}:{ACCOUNT}:{LOW_STOCK}"
SKUS = 10000
LINES_PER_PAGE = 45
# On-demand x86 price in us-east-1, https://aws.amazon.com/lambda/pricing/
GB_SECOND = 0.0000166667
PER_REQUEST = 0.20 / 1_000_000
ROOT = pathlib.Path(__file__).resolve().parents[1]
RESULTS = pathlib.Path.home() / "week4-results.jsonl"
VN = timezone(timedelta(hours=7))


def load_renderer():
    spec = importlib.util.spec_from_file_location("report", ROOT / "src/lambda_report/handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def parse_report_line(log):
    """Read the figures Lambda writes on its REPORT line."""
    def number(label):
        found = re.search(rf"{label}: ([\d.]+) (?:ms|MB)", log)
        return float(found.group(1)) if found else None
    return {"duration_ms": number(r"\tDuration"), "billed_ms": number("Billed Duration"),
            "memory_mb": number("Memory Size"), "max_memory_mb": number("Max Memory Used"),
            "init_ms": number("Init Duration")}


def invocation_cost(billed_ms, memory_mb):
    return billed_ms / 1000 * memory_mb / 1024 * GB_SECOND + PER_REQUEST


def check_csv(body, expected):
    rows = list(csv.reader(io.StringIO(body.decode("utf-8-sig"))))
    data = [(sku, name, int(quantity), int(threshold), status)
            for sku, name, quantity, threshold, status in rows[1:]]
    return {"rows": len(data), "unique_skus": len({row[0] for row in data}),
            "matches_source": data == expected}


def check_pdf(body, expected):
    """The renderer writes uncompressed text, so every table line can be read back."""
    found = re.findall(rb"\((SKU\d{5}) +(.+?) +(\d+) +(\d+) +(OUT_OF_STOCK|LOW_STOCK|IN_STOCK) *\) Tj", body)
    data = [(sku.decode(), int(quantity), int(threshold), status.decode())
            for sku, _, quantity, threshold, status in found]
    pages = int(re.search(rb"/Type /Pages /Count (\d+)", body).group(1))
    offset = int(body.split(b"startxref\n")[1].splitlines()[0])
    return {"rows": len(data), "pages": pages,
            "pages_expected": math.ceil(len(expected) / LINES_PER_PAGE),
            "matches_source": data == [(r[0], r[2], r[3], r[4]) for r in expected],
            "valid_xref": body[offset:].startswith(b"xref\n") and body.rstrip().endswith(b"%%EOF")}


def status_counts(rows):
    return {name: sum(row[4] == name for row in rows)
            for name in ("OUT_OF_STOCK", "LOW_STOCK", "IN_STOCK")}


class Week4:
    def __init__(self):
        import boto3
        from botocore.exceptions import ClientError

        self.ClientError = ClientError
        self.session = boto3.session.Session(region_name=REGION)
        self.clients = {}
        account = self.aws("sts").get_caller_identity()["Account"]
        if account != ACCOUNT:
            sys.exit(f"Sai tài khoản: {account}. Script chỉ chạy trên {ACCOUNT}.")
        self.bucket_name = None

    def aws(self, name):
        if name not in self.clients:
            self.clients[name] = self.session.client(name)
        return self.clients[name]

    def record(self, step, **data):
        now = datetime.now(VN).strftime("%Y-%m-%d %H:%M:%S")
        with RESULTS.open("a", encoding="utf-8") as output:
            output.write(json.dumps({"step": step, "time_vn": now, **data},
                                    ensure_ascii=False, default=str) + "\n")
        print(f"[{now} UTC+7] {step}")
        for key, value in data.items():
            if isinstance(value, list) and value and not isinstance(value[0], str):
                print(f"  {key}:")
                for item in value:
                    print("   ", json.dumps(item, ensure_ascii=False, default=str))
            else:
                print(f"  {key}: {json.dumps(value, ensure_ascii=False, default=str)}")

    def bucket(self):
        if not self.bucket_name:
            resource = self.aws("cloudformation").describe_stack_resource(
                StackName=REPORT, LogicalResourceId="Reports")
            self.bucket_name = resource["StackResourceDetail"]["PhysicalResourceId"]
        return self.bucket_name

    def stack_status(self, name):
        try:
            return self.aws("cloudformation").describe_stacks(StackName=name)["Stacks"][0]["StackStatus"]
        except self.ClientError as error:
            if "does not exist" in str(error):
                return None
            raise

    def invoke(self, function, payload):
        started = time.time()
        response = self.aws("lambda").invoke(FunctionName=function, LogType="Tail",
                                             Payload=json.dumps(payload).encode())
        body = json.loads(response["Payload"].read())
        log = base64.b64decode(response["LogResult"]).decode()
        return {"request_id": response["ResponseMetadata"]["RequestId"],
                "error": response.get("FunctionError"), "body": body,
                "round_trip_ms": round((time.time() - started) * 1000), **parse_report_line(log)}

    def read(self, key, **version):
        return self.aws("s3").get_object(Bucket=self.bucket(), Key=key, **version)["Body"].read()

    def logs_since(self, function, start_ms, pattern):
        try:
            pages = self.aws("logs").get_paginator("filter_log_events").paginate(
                logGroupName=f"/aws/lambda/{function}", startTime=start_ms, filterPattern=pattern)
            return [event for page in pages for event in page["events"]]
        except self.aws("logs").exceptions.ResourceNotFoundException:
            return []

    # --- steps -----------------------------------------------------------

    def inventory(self, args):
        stacks = [{"name": s["StackName"], "status": s["StackStatus"]}
                  for s in self.aws("cloudformation").describe_stacks()["Stacks"]]
        functions = [{"name": f["FunctionName"], "memory": f["MemorySize"], "timeout": f["Timeout"]}
                     for f in self.aws("lambda").list_functions()["Functions"] if OWNER in f["FunctionName"]]
        rules = [{"name": r["Name"], "state": r["State"], "schedule": r.get("ScheduleExpression")}
                 for r in self.aws("events").list_rules()["Rules"] if OWNER in r["Name"]]
        logs = [{"name": g["logGroupName"], "retention": g.get("retentionInDays"), "bytes": g["storedBytes"]}
                for g in self.aws("logs").describe_log_groups()["logGroups"] if OWNER in g["logGroupName"]]
        alarms = [a["AlarmName"] for a in self.aws("cloudwatch").describe_alarms()["MetricAlarms"]
                  if OWNER in a["AlarmName"]]
        dashboards = [d["DashboardName"] for d in self.aws("cloudwatch").list_dashboards()["DashboardEntries"]]
        self.record("inventory", stacks=stacks, functions=functions, rules=rules, log_groups=logs,
                    alarms=alarms, dashboards=dashboards,
                    buckets=[b["Name"] for b in self.aws("s3").list_buckets()["Buckets"]],
                    dynamodb_tables=self.aws("dynamodb").list_tables()["TableNames"],
                    http_apis=[a["Name"] for a in self.aws("apigatewayv2").get_apis()["Items"]],
                    rest_apis=[a["name"] for a in self.aws("apigateway").get_rest_apis()["items"]],
                    rds=[d["DBInstanceIdentifier"] for d in self.aws("rds").describe_db_instances()["DBInstances"]])

    def deploy(self, args):
        cloudformation = self.aws("cloudformation")
        body = (ROOT / "infra/week3-reports-24110008.yaml").read_text(encoding="utf-8")
        cloudformation.validate_template(TemplateBody=body)
        values = {"Environment": "dev", "ScheduleState": "DISABLED", "ScheduleExpression": args.schedule,
                  "ExistingTopicArn": TOPIC_ARN, "SampleSkuCount": str(args.skus)}
        for key, value in {"MemorySize": args.memory, "FunctionTimeout": args.timeout,
                           "EnableDashboard": args.dashboard}.items():
            if value is not None:
                values[key] = str(value)
        request = dict(StackName=REPORT, TemplateBody=body,
                       Parameters=[{"ParameterKey": k, "ParameterValue": v} for k, v in values.items()],
                       Tags=[{"Key": "Project", "Value": "InventoryStockAlerts"}, {"Key": "Owner", "Value": OWNER}])
        started = time.time()
        action = "update" if self.stack_status(REPORT) else "create"
        try:
            getattr(cloudformation, f"{action}_stack")(**request)
            cloudformation.get_waiter(f"stack_{action}_complete").wait(
                StackName=REPORT, WaiterConfig={"Delay": 5, "MaxAttempts": 120})
        except self.ClientError as error:
            if "No updates are to be performed" not in str(error):
                raise
            action = "no change"
        stack = cloudformation.describe_stacks(StackName=REPORT)["Stacks"][0]
        resources = cloudformation.describe_stack_resources(StackName=REPORT)["StackResources"]
        self.record("deploy", action=action, seconds=round(time.time() - started), status=stack["StackStatus"],
                    stack_id=stack["StackId"], resources=len(resources),
                    parameters={p["ParameterKey"]: p["ParameterValue"] for p in stack["Parameters"]
                                if p["ParameterKey"] != "AlertEmail"},
                    bucket=self.bucket())

    def report(self, args):
        renderer = load_renderer()
        expected = renderer.report_rows(renderer.sample_inventory(SKUS))
        run = self.invoke(REPORT, {})
        if run["error"]:
            sys.exit(json.dumps(run, ensure_ascii=False))
        files = {name: self.read(key) for name, key in run["body"]["keys"].items()}
        body = run.pop("body")
        self.record("report-10000", **run, rows=body["rows"], keys=body["keys"],
                    csv_bytes=len(files["csv"]), pdf_bytes=len(files["pdf"]),
                    csv_check=check_csv(files["csv"], expected), pdf_check=check_pdf(files["pdf"], expected),
                    status_expected=status_counts(expected))

    def schedule(self, args):
        """Turn the demo rule on until one scheduled run is logged, then always turn it off."""
        start = int(time.time() * 1000)
        events = self.aws("events")
        found = []
        events.enable_rule(Name=REPORT)
        try:
            while not found and time.time() * 1000 - start < 240_000:
                time.sleep(10)
                found = self.logs_since(REPORT, start, '{ $.source = "aws.events" }')
        finally:
            events.disable_rule(Name=REPORT)
        rule = events.describe_rule(Name=REPORT)
        self.record("eventbridge", expression=rule["ScheduleExpression"], state_after=rule["State"],
                    runs=[json.loads(event["message"]) for event in found])

    def versioning(self, args):
        s3 = self.aws("s3")
        bucket = self.bucket()
        status = s3.get_bucket_versioning(Bucket=bucket).get("Status")
        objects = s3.list_objects_v2(Bucket=bucket, Prefix="reports/")["Contents"]
        key = max((o for o in objects if o["Key"].endswith(".csv")), key=lambda o: o["LastModified"])["Key"]
        original = s3.head_object(Bucket=bucket, Key=key)["VersionId"]
        digest = hashlib.sha256(self.read(key)).hexdigest()
        # 1. The report is overwritten by mistake.
        s3.put_object(Bucket=bucket, Key=key, Body=b"overwritten by mistake", ServerSideEncryption="AES256")
        overwritten = hashlib.sha256(self.read(key)).hexdigest()
        started = time.time()
        s3.copy_object(Bucket=bucket, Key=key, CopySource={"Bucket": bucket, "Key": key, "VersionId": original},
                       ServerSideEncryption="AES256")
        after_overwrite = hashlib.sha256(self.read(key)).hexdigest()
        overwrite_seconds = round(time.time() - started, 2)
        # 2. The report is deleted by mistake.
        marker = s3.delete_object(Bucket=bucket, Key=key)["VersionId"]
        try:
            s3.head_object(Bucket=bucket, Key=key)
            missing = False
        except self.ClientError as error:
            missing = error.response["ResponseMetadata"]["HTTPStatusCode"] == 404
        started = time.time()
        s3.delete_object(Bucket=bucket, Key=key, VersionId=marker)
        after_delete = hashlib.sha256(self.read(key)).hexdigest()
        delete_seconds = round(time.time() - started, 2)
        self.record("s3-versioning", versioning=status, key=key, original_version=original, sha256=digest,
                    overwritten_differs=overwritten != digest, restored_after_overwrite=after_overwrite == digest,
                    overwrite_restore_seconds=overwrite_seconds, returned_404_after_delete=missing,
                    restored_after_delete=after_delete == digest, delete_restore_seconds=delete_seconds)

    def low_stock(self, args):
        """The week 2 function turns its own rule off before it publishes."""
        events = self.aws("events")
        subscriptions = self.aws("sns").list_subscriptions_by_topic(TopicArn=TOPIC_ARN)["Subscriptions"]
        confirmed = sum(s["SubscriptionArn"].startswith("arn:") for s in subscriptions)
        start = int(time.time() * 1000)
        found = []
        events.enable_rule(Name=LOW_STOCK)
        try:
            while not found and time.time() * 1000 - start < 240_000:
                time.sleep(10)
                found = self.logs_since(LOW_STOCK, start, '{ $.source = "aws.events" }')
        finally:
            events.disable_rule(Name=LOW_STOCK)
        self.record("low-stock", confirmed_email_subscriptions=confirmed,
                    state_after=events.describe_rule(Name=LOW_STOCK)["State"],
                    runs=[json.loads(event["message"]) for event in found])

    def alarm(self, args):
        cloudwatch = self.aws("cloudwatch")
        name = f"{REPORT}-errors"
        start = datetime.now(timezone.utc)

        def wait_for(state):
            limit = time.time() + 420
            while time.time() < limit:
                current = cloudwatch.describe_alarms(AlarmNames=[name])["MetricAlarms"][0]
                if current["StateValue"] == state and current["StateUpdatedTimestamp"] >= start:
                    return current["StateUpdatedTimestamp"].astimezone(VN).strftime("%H:%M:%S")
                time.sleep(10)
            return None

        run = self.invoke(REPORT, {"force_error": True})
        raised = wait_for("ALARM")
        recovered = wait_for("OK") if raised else None
        history = cloudwatch.describe_alarm_history(AlarmName=name, StartDate=start, EndDate=datetime.now(timezone.utc),
                                                    HistoryItemType="Action")["AlarmHistoryItems"]
        self.record("cloudwatch-alarm", request_id=run["request_id"], error=run["error"],
                    message=run["body"].get("errorMessage"), alarm_at=raised, ok_at=recovered,
                    actions=[item["HistorySummary"] for item in history],
                    states={a["AlarmName"]: a["StateValue"] for a in cloudwatch.describe_alarms(
                        AlarmNamePrefix=REPORT)["MetricAlarms"]})

    def tune(self, args):
        """Measure one cold and five warm 10,000-SKU runs at each memory size, then restore the setting."""
        functions = self.aws("lambda")
        before = functions.get_function_configuration(FunctionName=REPORT)["MemorySize"]
        table = []
        try:
            for memory in (128, 256, 512, 1024):
                functions.update_function_configuration(
                    FunctionName=REPORT, MemorySize=memory, Description=f"week 4 tuning {memory} {time.time():.0f}")
                functions.get_waiter("function_updated_v2").wait(FunctionName=REPORT)
                runs = [self.invoke(REPORT, {}) for _ in range(6)]
                if any(run["error"] or run["memory_mb"] != memory for run in runs):
                    sys.exit(json.dumps(runs, ensure_ascii=False))
                warm = sorted(run["billed_ms"] for run in runs[1:])
                table.append({"memory_mb": memory, "cold_ms": runs[0]["duration_ms"], "init_ms": runs[0]["init_ms"],
                              "warm_median_ms": warm[2], "warm_max_ms": warm[-1],
                              "max_memory_mb": max(run["max_memory_mb"] for run in runs),
                              "usd_per_1000_warm": round(invocation_cost(warm[2], memory) * 1000, 6)})
                print("  ", table[-1])
        finally:
            functions.update_function_configuration(FunctionName=REPORT, MemorySize=before, Description="")
            functions.get_waiter("function_updated_v2").wait(FunctionName=REPORT)
        self.record("lambda-tuning", skus=SKUS, table=table, restored_memory=before)

    def cost(self, args):
        """Month-to-date usage before credits. Each Cost Explorer request costs 0.01 USD."""
        now = datetime.now(timezone.utc)
        start = now.replace(day=1).strftime("%Y-%m-%d")
        end = (now + timedelta(days=1)).strftime("%Y-%m-%d")
        groups = self.aws("ce").get_cost_and_usage(
            TimePeriod={"Start": start, "End": end}, Granularity="MONTHLY",
            Metrics=["UnblendedCost", "UsageQuantity"],
            Filter={"Not": {"Dimensions": {"Key": "RECORD_TYPE", "Values": ["Credit", "Refund"]}}},
            GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}, {"Type": "DIMENSION", "Key": "USAGE_TYPE"}],
        )["ResultsByTime"]
        rows = [{"month": period["TimePeriod"]["Start"], "service": g["Keys"][0], "usage": g["Keys"][1],
                 "usd": round(float(g["Metrics"]["UnblendedCost"]["Amount"]), 6),
                 "quantity": round(float(g["Metrics"]["UsageQuantity"]["Amount"]), 4)}
                for period in groups for g in period["Groups"]]
        rows.sort(key=lambda row: -row["usd"])
        self.record("cost-explorer", start=start, end=end, total_usd=round(sum(r["usd"] for r in rows), 6),
                    top=rows[:12])

    def retention(self, args):
        self.aws("logs").put_retention_policy(logGroupName=f"/aws/lambda/{LOW_STOCK}", retentionInDays=7)
        group = self.aws("logs").describe_log_groups(logGroupNamePrefix=f"/aws/lambda/{LOW_STOCK}")["logGroups"][0]
        self.record("log-retention", log_group=group["logGroupName"], days=group["retentionInDays"])

    def cleanup(self, args):
        """Delete only the report stack and the objects in its own bucket."""
        cloudformation, s3 = self.aws("cloudformation"), self.aws("s3")
        if self.stack_status(REPORT) is None:
            self.record("cleanup", stack=REPORT, result="stack không tồn tại")
            return
        stack_id = cloudformation.describe_stacks(StackName=REPORT)["Stacks"][0]["StackId"]
        bucket = self.bucket()
        tags = {t["Key"]: t["Value"] for t in s3.get_bucket_tagging(Bucket=bucket)["TagSet"]}
        if tags.get("Owner") != OWNER or tags.get("aws:cloudformation:stack-id") != stack_id:
            sys.exit(f"Dừng: bucket {bucket} không thuộc stack của {OWNER}.")
        versions, markers = [], []
        for page in s3.get_paginator("list_object_versions").paginate(Bucket=bucket):
            versions += page.get("Versions", [])
            markers += page.get("DeleteMarkers", [])
        print(f"Sẽ xóa vĩnh viễn: stack {REPORT}\n  bucket {bucket}: {len(versions)} phiên bản, "
              f"{len(markers)} delete marker\nGiữ lại: {LOW_STOCK} và tài nguyên của Learner Lab.")
        if input("Gõ XOA để tiếp tục: ").strip() != "XOA":
            sys.exit("Đã hủy, chưa xóa gì.")
        self.aws("events").disable_rule(Name=REPORT)
        targets = [{"Key": item["Key"], "VersionId": item["VersionId"]} for item in versions + markers]
        errors = []
        for index in range(0, len(targets), 1000):
            errors += s3.delete_objects(Bucket=bucket, Delete={
                "Objects": targets[index:index + 1000], "Quiet": True}).get("Errors", [])
        if errors:
            sys.exit(json.dumps(errors, ensure_ascii=False))
        started = time.time()
        cloudformation.delete_stack(StackName=REPORT)
        cloudformation.get_waiter("stack_delete_complete").wait(
            StackName=stack_id, WaiterConfig={"Delay": 5, "MaxAttempts": 120})
        stack = cloudformation.describe_stacks(StackName=stack_id)["Stacks"][0]
        self.record("cleanup", stack_id=stack_id, status=stack["StackStatus"],
                    deleted_at=stack.get("DeletionTime", datetime.now(VN)).astimezone(VN).strftime("%Y-%m-%d %H:%M:%S"),
                    seconds=round(time.time() - started), bucket=bucket,
                    deleted_versions=len(versions), deleted_markers=len(markers))
        self.verify(args)

    def verify(self, args):
        """List whatever is still named after the report stack."""
        prefix = REPORT
        left = {
            "bucket": [b["Name"] for b in self.aws("s3").list_buckets()["Buckets"] if b["Name"].startswith(prefix)],
            "lambda": [f["FunctionName"] for f in self.aws("lambda").list_functions()["Functions"]
                       if f["FunctionName"].startswith(prefix)],
            "rule": [r["Name"] for r in self.aws("events").list_rules(NamePrefix=prefix)["Rules"]],
            "log_group": [g["logGroupName"] for g in self.aws("logs").describe_log_groups(
                logGroupNamePrefix=f"/aws/lambda/{prefix}")["logGroups"]],
            "alarm": [a["AlarmName"] for a in self.aws("cloudwatch").describe_alarms(
                AlarmNamePrefix=prefix)["MetricAlarms"]],
            "dashboard": [d["DashboardName"] for d in self.aws("cloudwatch").list_dashboards()["DashboardEntries"]
                          if prefix in d["DashboardName"]],
        }
        self.record("verify-cleanup", stack=self.stack_status(REPORT) or "không còn", remaining=left,
                    clean=not any(left.values()),
                    low_stock_rule=self.aws("events").describe_rule(Name=LOW_STOCK)["State"])


def main():
    steps = ["inventory", "deploy", "report", "schedule", "versioning", "low-stock", "alarm", "tune",
             "cost", "retention", "cleanup", "verify"]
    parser = argparse.ArgumentParser(description="Week 4 checks for 24110008")
    parser.add_argument("steps", nargs="+", choices=steps)
    parser.add_argument("--memory", type=int, help="omit to use the template default")
    parser.add_argument("--timeout", type=int, help="omit to use the template default")
    parser.add_argument("--dashboard", choices=["true", "false"], help="omit to use the template default")
    parser.add_argument("--schedule", default="cron(0 0 * * ? *)")
    parser.add_argument("--skus", type=int, default=SKUS)
    args = parser.parse_args()
    week4 = Week4()
    for step in args.steps:
        getattr(week4, step.replace("-", "_"))(args)


if __name__ == "__main__":
    main()
