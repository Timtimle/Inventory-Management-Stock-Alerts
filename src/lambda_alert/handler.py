"""Scheduled low-stock check (EventBridge -> Lambda -> RDS -> SNS)."""
import json
import os
import ssl
import boto3
import pg8000.dbapi

LOW_STOCK_SQL = """
SELECT p.id, p.sku, p.name, i.quantity_on_hand, p.reorder_threshold
FROM products p JOIN inventory i ON p.id = i.product_id
WHERE i.quantity_on_hand <= p.reorder_threshold
  AND (i.last_alert_at IS NULL OR i.updated_at > i.last_alert_at)
ORDER BY p.id LIMIT 100 FOR UPDATE OF i SKIP LOCKED
"""

def check_stock(conn, sns, topic_arn, dry_run=False):
    cursor = conn.cursor()
    try:
        cursor.execute(LOW_STOCK_SQL)
        rows = cursor.fetchall()
        if dry_run:
            conn.rollback()
            return {"low_stock_count": len(rows), "alert_sent": False, "dry_run": True}
        if rows:
            lines = [
                f"{sku}: {name} | stock={quantity} | threshold={threshold}"
                for _, sku, name, quantity, threshold in rows
            ]
            sns.publish(
                TopicArn=topic_arn,
                Subject="Inventory low stock",
                Message="Low-stock products:\n" + "\n".join(lines),
            )
            for product_id, *_ in rows:
                cursor.execute(
                    "UPDATE inventory SET last_alert_at = NOW() WHERE product_id = %s",
                    (product_id,),
                )
        conn.commit()
        return {"low_stock_count": len(rows), "alert_sent": bool(rows), "dry_run": False}
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()

def lambda_handler(event, context):
    tls = ssl.create_default_context(cafile=os.environ["RDS_CA_BUNDLE"])
    conn = pg8000.dbapi.connect(
        host=os.environ["DB_HOST"],
        port=5432,
        database=os.environ.get("DB_NAME", "inventory"),
        user=os.environ.get("DB_USER", "invadmin"),
        password=os.environ["DB_PASSWORD"],
        ssl_context=tls,
        timeout=8,
    )
    try:
        result = check_stock(
            conn, boto3.client("sns"), os.environ["SNS_TOPIC_ARN"],
            dry_run=isinstance(event, dict) and event.get("dry_run") is True,
        )
        print(json.dumps(result))
        return result
    finally:
        conn.close()
