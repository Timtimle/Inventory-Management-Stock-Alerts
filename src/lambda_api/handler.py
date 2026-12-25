"""AWS Lambda API handler for Inventory Management System (Week 2)."""

import json
import os
import ssl
from datetime import datetime
from typing import Any

import pg8000.dbapi as dbapi


SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS products (
        id                SERIAL PRIMARY KEY,
        sku               VARCHAR(64) NOT NULL UNIQUE,
        name              VARCHAR(255) NOT NULL,
        unit              VARCHAR(50) NOT NULL DEFAULT 'pcs',
        reorder_threshold INTEGER NOT NULL DEFAULT 10 CHECK (reorder_threshold >= 0),
        created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS inventory (
        product_id        INTEGER PRIMARY KEY REFERENCES products(id) ON DELETE CASCADE,
        quantity_on_hand  INTEGER NOT NULL DEFAULT 0 CHECK (quantity_on_hand >= 0),
        last_alert_at     TIMESTAMPTZ NULL,
        updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS stock_movements (
        id                SERIAL PRIMARY KEY,
        product_id        INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
        movement_type     VARCHAR(16) NOT NULL CHECK (movement_type IN ('IN', 'OUT')),
        quantity          INTEGER NOT NULL CHECK (quantity > 0),
        note              TEXT,
        created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
    );
    """,
    "CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku);",
    """
    CREATE INDEX IF NOT EXISTS idx_stock_movements_product_created
        ON stock_movements(product_id, created_at DESC);
    """,
]


def _json_default(obj: Any) -> str:
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type",
        },
        "body": json.dumps(body, default=_json_default),
    }


def _get_connection():
    """Create a PostgreSQL connection using environment variables."""
    use_ssl = os.environ.get("DB_SSL", "true").lower() == "true"
    ssl_context = None
    ca_bundle = os.environ.get("RDS_CA_BUNDLE")
    if ca_bundle:
        ssl_context = ssl.create_default_context(cafile=ca_bundle)
    elif use_ssl:
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

    conn = dbapi.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "5432")),
        database=os.environ.get("DB_NAME", "inventory"),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        ssl_context=ssl_context,
        timeout=5,
    )
    conn.autocommit = False
    return conn


def _extract_request(event: dict[str, Any]) -> tuple[str, str, dict[str, str], dict[str, Any]]:
    """Normalize API Gateway HTTP API v2 and REST API v1 request payloads."""
    http_ctx = event.get("requestContext", {}).get("http", {})
    method = (http_ctx.get("method") or event.get("httpMethod") or "GET").upper()
    raw_path = http_ctx.get("path") or event.get("rawPath") or event.get("path") or "/"
    stage = event.get("requestContext", {}).get("stage")
    if stage and stage != "$default" and raw_path.startswith(f"/{stage}"):
        raw_path = raw_path[len(stage) + 1 :] or "/"
    query = event.get("queryStringParameters") or {}

    raw_body = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        import base64

        raw_body = base64.b64decode(raw_body).decode("utf-8")
    try:
        body = json.loads(raw_body) if raw_body else {}
    except json.JSONDecodeError:
        body = {}

    return method, raw_path.rstrip("/") or "/", query, body


def _rows_to_dicts(cursor) -> list[dict[str, Any]]:
    columns = [desc[0] for desc in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _handle_health() -> dict[str, Any]:
    conn = _get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT ssl, version FROM pg_stat_ssl WHERE pid = pg_backend_pid();")
        row = cur.fetchone() or (False, None)
        return _response(200, {
            "status": "ok", "db": "connected",
            "tls": {"active": bool(row[0]), "version": row[1],
                    "ca_verified": bool(os.environ.get("RDS_CA_BUNDLE"))},
        })
    finally:
        conn.close()


def _handle_init_db() -> dict[str, Any]:
    conn = _get_connection()
    try:
        cur = conn.cursor()
        for stmt in SCHEMA_STATEMENTS:
            cur.execute(stmt)
        conn.commit()
        return _response(200, {"message": "Database schema initialized successfully."})
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


REPORT_READER = "inv_report_reader"
_READER_PASSWORD_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789")


def _handle_create_report_reader(body: dict[str, Any]) -> dict[str, Any]:
    """Create or rotate the read-only login used by the week 3 report Lambda."""
    password = body.get("password") or ""
    # CREATE ROLE cannot take bind parameters, so only allow a strict alphabet.
    if not (16 <= len(password) <= 64) or not set(password) <= _READER_PASSWORD_CHARS:
        return _response(400, {"error": "password must be 16-64 letters or digits"})

    conn = _get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s;", (REPORT_READER,))
        verb = "ALTER" if cur.fetchone() else "CREATE"
        cur.execute(f"{verb} ROLE {REPORT_READER} WITH LOGIN PASSWORD '{password}';")
        cur.execute(f"GRANT CONNECT ON DATABASE {os.environ.get('DB_NAME', 'inventory')} TO {REPORT_READER};")
        cur.execute(f"GRANT USAGE ON SCHEMA public TO {REPORT_READER};")
        cur.execute(f"GRANT SELECT ON products, inventory TO {REPORT_READER};")
        conn.commit()
        return _response(200, {"role": REPORT_READER, "action": verb.lower(),
                               "grants": ["SELECT products", "SELECT inventory"]})
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _handle_list_products() -> dict[str, Any]:
    conn = _get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT p.id, p.sku, p.name, p.unit, p.reorder_threshold,
                   COALESCE(i.quantity_on_hand, 0) AS quantity_on_hand,
                   (COALESCE(i.quantity_on_hand, 0) <= p.reorder_threshold) AS low_stock,
                   p.created_at, p.updated_at
            FROM products p
            LEFT JOIN inventory i ON i.product_id = p.id
            ORDER BY p.id ASC;
            """
        )
        return _response(200, {"items": _rows_to_dicts(cur)})
    finally:
        conn.close()


def _handle_create_product(body: dict[str, Any]) -> dict[str, Any]:
    sku = (body.get("sku") or "").strip()
    name = (body.get("name") or "").strip()
    unit = (body.get("unit") or "pcs").strip()
    reorder_threshold = int(body.get("reorder_threshold", 10))
    initial_qty = int(body.get("initial_quantity", 0))

    if not sku or not name:
        return _response(400, {"error": "Fields 'sku' and 'name' are required."})
    if reorder_threshold < 0 or initial_qty < 0:
        return _response(400, {"error": "Threshold and initial_quantity must be >= 0."})

    conn = _get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO products (sku, name, unit, reorder_threshold)
            VALUES (%s, %s, %s, %s)
            RETURNING id, sku, name, unit, reorder_threshold, created_at;
            """,
            (sku, name, unit, reorder_threshold),
        )
        product = _rows_to_dicts(cur)[0]
        cur.execute(
            """
            INSERT INTO inventory (product_id, quantity_on_hand)
            VALUES (%s, %s)
            RETURNING quantity_on_hand;
            """,
            (product["id"], initial_qty),
        )
        product["quantity_on_hand"] = cur.fetchone()[0]
        if initial_qty > 0:
            cur.execute(
                """
                INSERT INTO stock_movements (product_id, movement_type, quantity, note)
                VALUES (%s, 'IN', %s, 'Initial stock');
                """,
                (product["id"], initial_qty),
            )
        conn.commit()
        return _response(201, {"product": product})
    except Exception as exc:
        conn.rollback()
        if "unique" in str(exc).lower():
            return _response(409, {"error": f"SKU '{sku}' already exists."})
        raise
    finally:
        conn.close()


def _handle_stock_movement(movement_type: str, body: dict[str, Any]) -> dict[str, Any]:
    product_id = body.get("product_id")
    quantity = int(body.get("quantity", 0))
    note = body.get("note") or ""

    if not product_id or quantity <= 0:
        return _response(400, {"error": "Valid 'product_id' and 'quantity > 0' are required."})

    conn = _get_connection()
    try:
        cur = conn.cursor()
        # Lock inventory row for safe concurrent stock updates
        cur.execute(
            "SELECT quantity_on_hand FROM inventory WHERE product_id = %s FOR UPDATE;",
            (int(product_id),),
        )
        row = cur.fetchone()
        if row is None:
            conn.rollback()
            return _response(404, {"error": f"Product {product_id} not found."})

        current_qty = row[0]
        if movement_type == "OUT" and current_qty < quantity:
            conn.rollback()
            return _response(
                400,
                {
                    "error": "INSUFFICIENT_STOCK",
                    "message": f"Requested {quantity}, but only {current_qty} available. Transaction rolled back.",
                    "quantity_on_hand": current_qty,
                },
            )

        new_qty = current_qty + quantity if movement_type == "IN" else current_qty - quantity
        cur.execute(
            """
            UPDATE inventory
            SET quantity_on_hand = %s, updated_at = NOW()
            WHERE product_id = %s;
            """,
            (new_qty, int(product_id)),
        )
        cur.execute(
            """
            INSERT INTO stock_movements (product_id, movement_type, quantity, note)
            VALUES (%s, %s, %s, %s)
            RETURNING id, product_id, movement_type, quantity, note, created_at;
            """,
            (int(product_id), movement_type, quantity, note),
        )
        movement = _rows_to_dicts(cur)[0]
        conn.commit()
        return _response(
            200,
            {
                "movement": movement,
                "quantity_on_hand": new_qty,
            },
        )
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _handle_inventory(query: dict[str, str]) -> dict[str, Any]:
    low_only = query.get("low_stock", "").lower() == "true"
    conn = _get_connection()
    try:
        cur = conn.cursor()
        sql = """
            SELECT p.id AS product_id, p.sku, p.name, p.unit,
                   i.quantity_on_hand, p.reorder_threshold,
                   (i.quantity_on_hand <= p.reorder_threshold) AS low_stock,
                   i.updated_at
            FROM inventory i
            JOIN products p ON p.id = i.product_id
        """
        if low_only:
            sql += " WHERE i.quantity_on_hand <= p.reorder_threshold"
        sql += " ORDER BY p.id ASC;"
        cur.execute(sql)
        return _response(200, {"items": _rows_to_dicts(cur)})
    finally:
        conn.close()


def _handle_movements(query: dict[str, str]) -> dict[str, Any]:
    product_id = query.get("product_id")
    conn = _get_connection()
    try:
        cur = conn.cursor()
        if product_id:
            cur.execute(
                """
                SELECT m.id, m.product_id, p.sku, m.movement_type, m.quantity, m.note, m.created_at
                FROM stock_movements m
                JOIN products p ON p.id = m.product_id
                WHERE m.product_id = %s
                ORDER BY m.created_at DESC
                LIMIT 100;
                """,
                (int(product_id),),
            )
        else:
            cur.execute(
                """
                SELECT m.id, m.product_id, p.sku, m.movement_type, m.quantity, m.note, m.created_at
                FROM stock_movements m
                JOIN products p ON p.id = m.product_id
                ORDER BY m.created_at DESC
                LIMIT 100;
                """
            )
        return _response(200, {"items": _rows_to_dicts(cur)})
    finally:
        conn.close()


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """Main Lambda entrypoint."""
    method, path, query, body = _extract_request(event)

    if method == "OPTIONS":
        return _response(200, {"status": "ok"})

    try:
        if method == "GET" and path == "/health":
            return _handle_health()
        if method == "POST" and path == "/admin/init-db":
            return _handle_init_db()
        if method == "POST" and path == "/admin/report-reader":
            return _handle_create_report_reader(body)
        if method == "GET" and path == "/products":
            return _handle_list_products()
        if method == "POST" and path == "/products":
            return _handle_create_product(body)
        if method == "POST" and path == "/stock/in":
            return _handle_stock_movement("IN", body)
        if method == "POST" and path == "/stock/out":
            return _handle_stock_movement("OUT", body)
        if method == "GET" and path == "/inventory":
            return _handle_inventory(query)
        if method == "GET" and path == "/movements":
            return _handle_movements(query)

        return _response(404, {"error": f"Route not found: {method} {path}"})
    except Exception as exc:
        return _response(500, {"error": str(exc)})
