"""Check that the pipeline modelled every order and built the analytics layer.

Meant to be piped into a container that has duckdb and the warehouse mounted:

    docker compose exec -T -e EXPECTED_ORDERS=<n> superset python - < this

fct_orders holds one row per order in the OLTP database, so the count the
caller reads out of Postgres is the number to expect here. Deriving it that way
rather than hardcoding the generator's defaults keeps the check honest if those
defaults change.

Also verifies that the analytics layer objects (customer_lifetime_value,
product_performance tables, and the unsold_products view) exist and are
queryable.
"""

import os
import sys
import time

import duckdb

WAREHOUSE = os.environ.get("WAREHOUSE_PATH", "/app/superset_home/db/datamart.duckdb")
TIMEOUT = int(os.environ.get("CHECK_TIMEOUT_SECONDS", "900"))

ANALYTICS_TABLES = (
    ("analytics", "customer_lifetime_value"),
    ("analytics", "product_performance"),
)
ANALYTICS_VIEWS = (
    ("analytics", "unsold_products"),
)

want = int(os.environ["EXPECTED_ORDERS"])
if want <= 0:
    sys.exit("::error::the generator loaded no orders; nothing to model")


def inspect_warehouse():
    """Inspect fct_orders and the analytics layer, or return None if not ready.

    A writer still holding the file, or an object bruin has not created yet,
    is a "not yet" rather than a failure.
    """
    try:
        con = duckdb.connect(WAREHOUSE, read_only=True)
    except Exception:
        return None
    try:
        found = con.execute(
            "select schema_name from duckdb_tables() where table_name = 'fct_orders'"
        ).fetchall()
        if not found:
            return None
        fct_orders = con.execute(
            f'select count(*) from "{found[0][0]}".fct_orders'
        ).fetchone()[0]

        analytics = {}
        missing = []
        for schema, name in ANALYTICS_TABLES:
            exists = con.execute(
                "select 1 from duckdb_tables() where schema_name = ? and table_name = ?",
                [schema, name],
            ).fetchone()
            if not exists:
                missing.append(f"{schema}.{name}")
                continue
            analytics[f"{schema}.{name}"] = con.execute(
                f'select count(*) from "{schema}"."{name}"'
            ).fetchone()[0]

        for schema, name in ANALYTICS_VIEWS:
            exists = con.execute(
                "select 1 from duckdb_views() where schema_name = ? and view_name = ?",
                [schema, name],
            ).fetchone()
            if not exists:
                missing.append(f"{schema}.{name}")
                continue
            analytics[f"{schema}.{name}"] = con.execute(
                f'select count(*) from "{schema}"."{name}"'
            ).fetchone()[0]

        return {"fct_orders": fct_orders, "analytics": analytics, "missing": missing}
    except Exception:
        return None
    finally:
        con.close()


print(f"expecting {want:,} rows in fct_orders and a populated analytics layer", flush=True)

state = None
deadline = time.time() + TIMEOUT
while time.time() < deadline:
    state = inspect_warehouse()
    if state is None:
        print("  warehouse: not built yet", flush=True)
    else:
        print(
            f"  fct_orders: {state['fct_orders']}, analytics: {state['analytics']}"
            + (f", missing: {state['missing']}" if state["missing"] else ""),
            flush=True,
        )
        analytics_ready = (
            not state["missing"]
            and all(state["analytics"][f"{s}.{n}"] > 0 for s, n in ANALYTICS_TABLES)
            and all(state["analytics"][f"{s}.{n}"] >= 0 for s, n in ANALYTICS_VIEWS)
        )
        if state["fct_orders"] == want and analytics_ready:
            print(
                f"fct_orders holds {state['fct_orders']:,} rows, one per order, "
                f"and analytics layer is verified: {state['analytics']}"
            )
            sys.exit(0)
    time.sleep(10)

print(f"::error::warehouse check failed after {TIMEOUT}s (expected {want} orders): {state}")
sys.exit(1)
