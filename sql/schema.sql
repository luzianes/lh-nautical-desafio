-- ==========================================================================
-- schema.sql
-- Gerado automaticamente por python/02_gerar_schema.py
-- Data de geracao : 2026-08-13 10:47:34
-- Origem          : data/lh_nautical_csv (24 arquivos)
-- Banco de destino : PostgreSQL
-- ==========================================================================

-- Origem: addresses.csv
CREATE TABLE IF NOT EXISTS "addresses" (
    "id" INTEGER NOT NULL,
    "customer_id" INTEGER NOT NULL,
    "address_type" TEXT NOT NULL,
    "postal_code" TEXT NOT NULL,
    "street" TEXT NOT NULL,
    "number" INTEGER NOT NULL,
    "complement" TEXT,
    "district" TEXT NOT NULL,
    "city" TEXT NOT NULL,
    "state" TEXT NOT NULL,
    "country" TEXT NOT NULL,
    "is_primary" BOOLEAN NOT NULL
);

-- Origem: attributes.csv
CREATE TABLE IF NOT EXISTS "attributes" (
    "id" INTEGER NOT NULL,
    "name" TEXT NOT NULL,
    "data_type" TEXT NOT NULL
);

-- Origem: brands.csv
CREATE TABLE IF NOT EXISTS "brands" (
    "id" INTEGER NOT NULL,
    "name" TEXT NOT NULL,
    "country" TEXT,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: categories.csv
CREATE TABLE IF NOT EXISTS "categories" (
    "id" INTEGER NOT NULL,
    "name" TEXT NOT NULL,
    "slug" TEXT NOT NULL,
    "parent_category_id" INTEGER,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: customers.csv
CREATE TABLE IF NOT EXISTS "customers" (
    "id" INTEGER NOT NULL,
    "person_type" TEXT NOT NULL,
    "legal_name" TEXT NOT NULL,
    "trade_name" TEXT,
    "tax_id" TEXT NOT NULL,
    "state_registration" TEXT,
    "email" TEXT,
    "phone" TEXT,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: employees.csv
CREATE TABLE IF NOT EXISTS "employees" (
    "id" INTEGER NOT NULL,
    "full_name" TEXT NOT NULL,
    "cpf" BIGINT NOT NULL,
    "email" TEXT NOT NULL,
    "role" TEXT NOT NULL,
    "primary_location_id" INTEGER NOT NULL,
    "hire_date" DATE NOT NULL,
    "termination_date" DATE,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: fiscal_invoices.csv
CREATE TABLE IF NOT EXISTS "fiscal_invoices" (
    "id" INTEGER NOT NULL,
    "order_id" INTEGER NOT NULL,
    "nfe_number" TEXT NOT NULL,
    "nfe_access_key" TEXT NOT NULL,
    "series" TEXT NOT NULL,
    "issued_at" TIMESTAMP NOT NULL,
    "status" TEXT NOT NULL,
    "total_amount" NUMERIC NOT NULL,
    "xml_storage_uri" TEXT NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: goods_receipt_items.csv
CREATE TABLE IF NOT EXISTS "goods_receipt_items" (
    "id" INTEGER NOT NULL,
    "goods_receipt_id" INTEGER NOT NULL,
    "purchase_order_item_id" INTEGER NOT NULL,
    "quantity_received" NUMERIC NOT NULL
);

-- Origem: goods_receipts.csv
CREATE TABLE IF NOT EXISTS "goods_receipts" (
    "id" INTEGER NOT NULL,
    "purchase_order_id" INTEGER NOT NULL,
    "received_by_employee_id" INTEGER NOT NULL,
    "received_at" TIMESTAMP NOT NULL,
    "notes" TEXT,
    "created_at" TIMESTAMP NOT NULL
);

-- Origem: locations.csv
CREATE TABLE IF NOT EXISTS "locations" (
    "id" INTEGER NOT NULL,
    "name" TEXT NOT NULL,
    "location_type" TEXT NOT NULL,
    "postal_code" TEXT NOT NULL,
    "street" TEXT NOT NULL,
    "number" INTEGER NOT NULL,
    "complement" TEXT,
    "district" TEXT NOT NULL,
    "city" TEXT NOT NULL,
    "state" TEXT NOT NULL,
    "country" TEXT NOT NULL,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: order_items.csv
CREATE TABLE IF NOT EXISTS "order_items" (
    "id" INTEGER NOT NULL,
    "order_id" INTEGER NOT NULL,
    "product_variant_id" INTEGER NOT NULL,
    "quantity" INTEGER NOT NULL,
    "unit_price" NUMERIC NOT NULL,
    "icms_rate" NUMERIC NOT NULL,
    "ipi_rate" NUMERIC NOT NULL,
    "line_total" NUMERIC NOT NULL
);

-- Origem: orders.csv
CREATE TABLE IF NOT EXISTS "orders" (
    "id" INTEGER NOT NULL,
    "order_number" TEXT NOT NULL,
    "channel" TEXT NOT NULL,
    "customer_id" INTEGER NOT NULL,
    "salesperson_id" INTEGER,
    "location_id" INTEGER NOT NULL,
    "status" TEXT NOT NULL,
    "subtotal" NUMERIC NOT NULL,
    "discount_amount" NUMERIC NOT NULL,
    "total" NUMERIC NOT NULL,
    "placed_at" TIMESTAMP NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: payments.csv
CREATE TABLE IF NOT EXISTS "payments" (
    "id" INTEGER NOT NULL,
    "order_id" INTEGER NOT NULL,
    "method" TEXT NOT NULL,
    "installments" INTEGER NOT NULL,
    "amount" NUMERIC NOT NULL,
    "status" TEXT NOT NULL,
    "paid_at" TIMESTAMP,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: product_suppliers.csv
CREATE TABLE IF NOT EXISTS "product_suppliers" (
    "product_variant_id" INTEGER NOT NULL,
    "supplier_id" INTEGER NOT NULL,
    "supplier_sku" TEXT,
    "last_quoted_cost" NUMERIC NOT NULL,
    "lead_time_days" INTEGER NOT NULL,
    "is_preferred" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: product_variants.csv
CREATE TABLE IF NOT EXISTS "product_variants" (
    "id" INTEGER NOT NULL,
    "product_id" INTEGER NOT NULL,
    "sku" TEXT NOT NULL,
    "barcode_ean" TEXT,
    "sale_price" NUMERIC NOT NULL,
    "cost_price" NUMERIC NOT NULL,
    "weight_kg" NUMERIC NOT NULL,
    "icms_rate" NUMERIC NOT NULL,
    "ipi_rate" NUMERIC NOT NULL,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: products.csv
CREATE TABLE IF NOT EXISTS "products" (
    "id" INTEGER NOT NULL,
    "name" TEXT NOT NULL,
    "description" TEXT,
    "brand_id" INTEGER NOT NULL,
    "category_id" INTEGER NOT NULL,
    "ncm_code" INTEGER NOT NULL,
    "unit_of_measure" TEXT NOT NULL,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: purchase_order_items.csv
CREATE TABLE IF NOT EXISTS "purchase_order_items" (
    "id" INTEGER NOT NULL,
    "purchase_order_id" INTEGER NOT NULL,
    "product_variant_id" INTEGER NOT NULL,
    "quantity_ordered" INTEGER NOT NULL,
    "unit_cost" NUMERIC NOT NULL,
    "line_total" NUMERIC NOT NULL
);

-- Origem: purchase_orders.csv
CREATE TABLE IF NOT EXISTS "purchase_orders" (
    "id" INTEGER NOT NULL,
    "po_number" TEXT NOT NULL,
    "supplier_id" INTEGER NOT NULL,
    "buyer_id" INTEGER NOT NULL,
    "destination_location_id" INTEGER NOT NULL,
    "status" TEXT NOT NULL,
    "currency" TEXT NOT NULL,
    "subtotal" NUMERIC NOT NULL,
    "total" NUMERIC NOT NULL,
    "placed_at" TIMESTAMP NOT NULL,
    "expected_delivery_at" DATE,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: return_items.csv
CREATE TABLE IF NOT EXISTS "return_items" (
    "id" INTEGER NOT NULL,
    "return_id" INTEGER NOT NULL,
    "order_item_id" INTEGER NOT NULL,
    "quantity" NUMERIC NOT NULL,
    "action" TEXT NOT NULL,
    "exchange_variant_id" INTEGER,
    "unit_refund_amount" NUMERIC NOT NULL
);

-- Origem: returns.csv
CREATE TABLE IF NOT EXISTS "returns" (
    "id" INTEGER NOT NULL,
    "return_number" TEXT NOT NULL,
    "order_id" INTEGER NOT NULL,
    "customer_id" INTEGER NOT NULL,
    "received_at_location_id" INTEGER NOT NULL,
    "status" TEXT NOT NULL,
    "reason" TEXT,
    "total_refund_amount" NUMERIC NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: stock_levels.csv
CREATE TABLE IF NOT EXISTS "stock_levels" (
    "product_variant_id" INTEGER NOT NULL,
    "location_id" INTEGER NOT NULL,
    "quantity_on_hand" NUMERIC NOT NULL,
    "reorder_point" TEXT,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: stock_movements.csv
CREATE TABLE IF NOT EXISTS "stock_movements" (
    "id" INTEGER NOT NULL,
    "product_variant_id" INTEGER NOT NULL,
    "location_id" INTEGER NOT NULL,
    "movement_type" TEXT NOT NULL,
    "quantity" NUMERIC NOT NULL,
    "reference_table" TEXT,
    "reference_id" INTEGER,
    "employee_id" INTEGER,
    "notes" TEXT,
    "occurred_at" TIMESTAMP NOT NULL,
    "created_at" TIMESTAMP NOT NULL
);

-- Origem: suppliers.csv
CREATE TABLE IF NOT EXISTS "suppliers" (
    "id" INTEGER NOT NULL,
    "legal_name" TEXT NOT NULL,
    "trade_name" TEXT,
    "country" TEXT NOT NULL,
    "tax_id" TEXT NOT NULL,
    "tax_id_type" TEXT NOT NULL,
    "email" TEXT NOT NULL,
    "phone" TEXT NOT NULL,
    "contact_name" TEXT NOT NULL,
    "is_active" BOOLEAN NOT NULL,
    "created_at" TIMESTAMP NOT NULL,
    "updated_at" TIMESTAMP NOT NULL
);

-- Origem: variant_attribute_values.csv
CREATE TABLE IF NOT EXISTS "variant_attribute_values" (
    "product_variant_id" INTEGER NOT NULL,
    "attribute_id" INTEGER NOT NULL,
    "value" TEXT NOT NULL
);
