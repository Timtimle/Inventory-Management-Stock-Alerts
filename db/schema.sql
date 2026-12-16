-- ==============================================================================
-- PostgreSQL Schema: Inventory Management System with Stock Alerts
-- Week 2 - Backend & Database (VPC Private Subnets RDS PostgreSQL)
-- ==============================================================================

CREATE TABLE IF NOT EXISTS products (
    id                SERIAL PRIMARY KEY,
    sku               VARCHAR(64) NOT NULL UNIQUE,
    name              VARCHAR(255) NOT NULL,
    unit              VARCHAR(50) NOT NULL DEFAULT 'pcs',
    reorder_threshold INTEGER NOT NULL DEFAULT 10 CHECK (reorder_threshold >= 0),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS inventory (
    product_id        INTEGER PRIMARY KEY REFERENCES products(id) ON DELETE CASCADE,
    quantity_on_hand  INTEGER NOT NULL DEFAULT 0 CHECK (quantity_on_hand >= 0),
    last_alert_at     TIMESTAMPTZ NULL,
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS stock_movements (
    id                SERIAL PRIMARY KEY,
    product_id        INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    movement_type     VARCHAR(16) NOT NULL CHECK (movement_type IN ('IN', 'OUT')),
    quantity          INTEGER NOT NULL CHECK (quantity > 0),
    note              TEXT,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_products_sku ON products(sku);
CREATE INDEX IF NOT EXISTS idx_stock_movements_product_created
    ON stock_movements(product_id, created_at DESC);
