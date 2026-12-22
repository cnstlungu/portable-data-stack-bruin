# E-commerce Bruin Pipeline

This Bruin pipeline (`load-ecommerce-data`, defined in [`pipeline.yml`](pipeline.yml)) ingests synthetic e-commerce data from PostgreSQL (`oltp`) into a local DuckDB data warehouse (`olap`) and builds modeled and analytics layers for Superset.

## Connections

Connection definitions are rendered at container startup from `bruin/bruin.yml.template` into `/bruin/.bruin.yml`:

- `oltp` (PostgreSQL): source OLTP database populated by `generator/generate.py`
- `olap` (DuckDB): target warehouse file at `$DUCKDB_FILE_PATH` (default `/shared/db/datamart.duckdb`)

## Pipeline Layers

### 1. Raw (`assets/raw/`)

`ingestr` assets that load source PostgreSQL tables into DuckDB using `incremental_strategy: replace`:

- `raw.customers` (`public.customers`)
- `raw.products` (`public.products`)
- `raw.orders` (`public.orders`)
- `raw.order_items` (`public.order_items`)

### 2. Modeled (`assets/modeled/`)

`duckdb.sql` star-schema tables built from the raw layer:

- `dim_customers` — customer dimension (`raw.customers`)
- `dim_products` — product catalog dimension (`raw.products`)
- `fct_order_items` — line-item fact table (`raw.order_items`)
- `fct_orders` — order-level fact table (`raw.orders`, `fct_order_items`)

### 3. Analytics (`assets/analytics/`)

`duckdb.sql` downstream reporting models in the `analytics` schema:

- `analytics.customer_lifetime_value` (table) — customer order counts, spend, and lifetime value (`fct_orders`, `dim_customers`)
- `analytics.product_performance` (table) — units sold, revenue, and weighted average price per product (`fct_order_items`, `dim_products`)
- `analytics.unsold_products` (view) — catalog products with no recorded sales (`dim_products`, `fct_order_items`)

## Running and Validating

The `bruin` Compose service runs the full pipeline automatically on `docker compose up --build` using `--workers 1` (DuckDB permits a single writer process at a time).

To validate or run assets manually in a one-off container:

```bash
# Validate pipeline structure and SQL/YAML definitions
docker compose run --rm --no-deps bruin bruin validate ./ecommerce/pipeline.yml

# Run a single asset (and optionally its downstreams)
docker compose run --rm bruin bruin run --workers 1 --downstream ./ecommerce/assets/modeled/fct_orders.sql
```
