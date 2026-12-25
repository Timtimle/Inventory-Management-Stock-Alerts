"""PostgreSQL source for the week 3 inventory report (24110027).

Reuses the renderer and S3 contract in handler.py (24110008) and only replaces
load_inventory() with a read-only query against the private RDS instance.
"""
import os
import ssl

try:  # imported as src.lambda_report.rds_report in tests
    from . import handler as report
except ImportError:  # flat layout inside the Lambda package
    import handler as report

INVENTORY_SQL = """
SELECT p.sku, p.name, COALESCE(i.quantity_on_hand, 0), p.reorder_threshold
FROM products AS p
LEFT JOIN inventory AS i ON i.product_id = p.id
ORDER BY p.sku
"""

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r", "\n")


def spreadsheet_safe(value):
    """Stop text cells from being run as spreadsheet formulas when the CSV is opened."""
    text = str(value)
    return "'" + text if text.startswith(_FORMULA_PREFIXES) else text


def _non_negative_int(value, field, sku):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"Invalid {field} for SKU {sku!r}")
    return value


def connect():
    import pg8000.dbapi

    return pg8000.dbapi.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "5432")),
        database=os.environ.get("DB_NAME", "inventory"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        ssl_context=ssl.create_default_context(cafile=os.environ["RDS_CA_BUNDLE"]),
        timeout=8,
    )


def load_inventory_from_rds(conn):
    """Return (sku, name, quantity, threshold) rows inside a read-only transaction."""
    cursor = conn.cursor()
    try:
        cursor.execute("SET TRANSACTION READ ONLY")
        cursor.execute(INVENTORY_SQL)
        rows = []
        for sku, name, quantity, threshold in cursor.fetchall():
            rows.append((spreadsheet_safe(sku), spreadsheet_safe(name),
                         _non_negative_int(quantity, "quantity", sku),
                         _non_negative_int(threshold, "threshold", sku)))
        return rows
    finally:
        cursor.close()
        conn.rollback()


def _load_from_rds():
    conn = connect()
    try:
        return load_inventory_from_rds(conn)
    finally:
        conn.close()


def lambda_handler(event, context):
    event = event if isinstance(event, dict) else {}
    # handler.handler() checks force_error first and calls load_inventory() lazily,
    # keeping the renderer, S3 keys and controlled-error path identical to 24110008.
    original = report.load_inventory
    report.load_inventory = _load_from_rds
    try:
        return report.handler(event, context)
    finally:
        report.load_inventory = original
