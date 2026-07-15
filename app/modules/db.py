"""
Persistence for saved estimates (Section 14), backed by Streamlit's built-in
SQL connection (st.connection(..., type="sql")), which wraps SQLAlchemy.

This is deliberately database-agnostic: locally, .streamlit/secrets.toml
points it at a SQLite file in data/estimates.db. When deployed to Streamlit
Community Cloud, the same connection name is pointed at a hosted Postgres
database instead (configured in the app's Secrets settings, never in git) -
so estimates survive redeploys instead of living only in the container's
disposable local disk. No code here changes between the two; only the
connection URL does.

Each row stores the flat "summary" fields used for listing/reporting
(client, address, revenue, cost, margin, actual-vs-estimated) plus a
full_data JSON blob containing every section's raw answers and the full
pricing breakdown, so a saved estimate can be reopened and reviewed in
detail later.
"""
import json
import math
from datetime import datetime

import streamlit as st
from sqlalchemy import text


def get_connection():
    return st.connection("estimates_db", type="sql")


def _schema_sql(dialect_name: str) -> str:
    # SQLite and Postgres spell "auto-incrementing primary key" differently;
    # every other column type (TEXT/REAL) is compatible with both.
    id_column = "id INTEGER PRIMARY KEY AUTOINCREMENT" if dialect_name == "sqlite" else "id SERIAL PRIMARY KEY"
    return f"""
    CREATE TABLE IF NOT EXISTS estimates (
        {id_column},
        estimate_number TEXT UNIQUE NOT NULL,
        created_date TEXT NOT NULL,
        client_name TEXT,
        company_name TEXT,
        address TEXT,
        system_types TEXT,
        estimated_revenue REAL,
        estimated_cost REAL,
        estimated_gross_profit REAL,
        estimated_gross_margin REAL,
        minimum_price REAL,
        target_price REAL,
        premium_price REAL,
        final_approved_price REAL,
        actual_project_cost REAL,
        actual_labor_hours REAL,
        final_project_profit REAL,
        approval_status TEXT DEFAULT 'Draft',
        full_data TEXT NOT NULL
    );
    """


def init_db() -> None:
    conn = get_connection()
    with conn.session as session:
        session.execute(text(_schema_sql(conn.engine.dialect.name)))
        session.commit()


def _clean_value(value):
    """Converts pandas NaN (SQL NULL) to plain Python None."""
    if isinstance(value, float) and math.isnan(value):
        return None
    return value


def _clean_record(record: dict) -> dict:
    return {k: _clean_value(v) for k, v in record.items()}


def generate_estimate_number() -> str:
    """Sequential per-year number, e.g. EST-2026-0001."""
    year = datetime.now().year
    conn = get_connection()
    df = conn.query(
        "SELECT COUNT(*) AS n FROM estimates WHERE estimate_number LIKE :pattern",
        params={"pattern": f"EST-{year}-%"},
        ttl=0,
    )
    count = int(df["n"].iloc[0])
    return f"EST-{year}-{count + 1:04d}"


def save_estimate(summary: dict, full_data: dict) -> str:
    """
    summary: flat fields (client_name, company_name, address, system_types,
        estimated_revenue, estimated_cost, estimated_gross_profit,
        estimated_gross_margin, minimum_price, target_price, premium_price,
        approval_status)
    full_data: entire estimate dict (all section answers + pricing result),
        stored as JSON for later review.
    Returns the estimate_number assigned.
    """
    estimate_number = generate_estimate_number()
    conn = get_connection()
    with conn.session as session:
        session.execute(
            text(
                """
                INSERT INTO estimates (
                    estimate_number, created_date, client_name, company_name, address,
                    system_types, estimated_revenue, estimated_cost, estimated_gross_profit,
                    estimated_gross_margin, minimum_price, target_price, premium_price,
                    final_approved_price, actual_project_cost, actual_labor_hours,
                    final_project_profit, approval_status, full_data
                ) VALUES (
                    :estimate_number, :created_date, :client_name, :company_name, :address,
                    :system_types, :estimated_revenue, :estimated_cost, :estimated_gross_profit,
                    :estimated_gross_margin, :minimum_price, :target_price, :premium_price,
                    :final_approved_price, :actual_project_cost, :actual_labor_hours,
                    :final_project_profit, :approval_status, :full_data
                )
                """
            ),
            {
                "estimate_number": estimate_number,
                "created_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "client_name": summary.get("client_name"),
                "company_name": summary.get("company_name"),
                "address": summary.get("address"),
                "system_types": summary.get("system_types"),
                "estimated_revenue": summary.get("estimated_revenue"),
                "estimated_cost": summary.get("estimated_cost"),
                "estimated_gross_profit": summary.get("estimated_gross_profit"),
                "estimated_gross_margin": summary.get("estimated_gross_margin"),
                "minimum_price": summary.get("minimum_price"),
                "target_price": summary.get("target_price"),
                "premium_price": summary.get("premium_price"),
                "final_approved_price": None,
                "actual_project_cost": None,
                "actual_labor_hours": None,
                "final_project_profit": None,
                "approval_status": summary.get("approval_status", "Draft"),
                "full_data": json.dumps(full_data, default=str),
            },
        )
        session.commit()
    return estimate_number


def get_all_estimates() -> list:
    conn = get_connection()
    df = conn.query("SELECT * FROM estimates ORDER BY id DESC", ttl=0)
    return [_clean_record(row) for row in df.to_dict("records")]


def get_estimate(estimate_id: int) -> dict:
    conn = get_connection()
    df = conn.query("SELECT * FROM estimates WHERE id = :id", params={"id": estimate_id}, ttl=0)
    if df.empty:
        return None
    result = _clean_record(df.iloc[0].to_dict())
    result["full_data"] = json.loads(result["full_data"])
    return result


def update_actuals(
    estimate_id: int,
    final_approved_price=None,
    actual_project_cost=None,
    actual_labor_hours=None,
    approval_status=None,
) -> None:
    """Records real-world outcomes after project completion for estimate-vs-actual comparison."""
    existing = get_estimate(estimate_id)
    if existing is None:
        raise ValueError(f"No estimate found with id {estimate_id}")

    final_price = final_approved_price if final_approved_price is not None else existing["final_approved_price"]
    actual_cost = actual_project_cost if actual_project_cost is not None else existing["actual_project_cost"]
    actual_hours = actual_labor_hours if actual_labor_hours is not None else existing["actual_labor_hours"]
    status = approval_status if approval_status is not None else existing["approval_status"]

    final_profit = None
    if final_price is not None and actual_cost is not None:
        final_profit = round(final_price - actual_cost, 2)

    conn = get_connection()
    with conn.session as session:
        session.execute(
            text(
                """
                UPDATE estimates
                SET final_approved_price = :final_price, actual_project_cost = :actual_cost,
                    actual_labor_hours = :actual_hours, final_project_profit = :final_profit,
                    approval_status = :status
                WHERE id = :id
                """
            ),
            {
                "final_price": final_price,
                "actual_cost": actual_cost,
                "actual_hours": actual_hours,
                "final_profit": final_profit,
                "status": status,
                "id": estimate_id,
            },
        )
        session.commit()
