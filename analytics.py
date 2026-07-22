"""
PhonePe Pulse — SQL Analytics Engine
Provides pre-built analytical queries executed against the SQLite database.
Each function returns a Pandas DataFrame for direct consumption by the dashboard.
"""

import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(__file__), "phonepe_pulse.db")


def _get_conn():
    return sqlite3.connect(DB_PATH)


# ──────────────────────────────────────────────────────────────────────────────
# QUERY 1 — Top 5 States by Total GMV for a given year
# ──────────────────────────────────────────────────────────────────────────────
def top_states_by_gmv(year: int | None = None) -> pd.DataFrame:
    """Return the top 5 states ranked by total Gross Merchandise Value.

    If *year* is None the query automatically picks the latest available year.
    Uses a CTE for clarity.
    """
    conn = _get_conn()

    query = """
    WITH target_year AS (
        SELECT COALESCE(:year, MAX(Year)) AS yr
        FROM aggregated_transactions
    ),
    state_gmv AS (
        SELECT
            State,
            SUM(Transaction_Amount)  AS Total_GMV,
            SUM(Transaction_Count)   AS Total_Volume
        FROM aggregated_transactions, target_year
        WHERE Year = target_year.yr
        GROUP BY State
    )
    SELECT
        State,
        Total_GMV,
        Total_Volume,
        ROUND(Total_GMV / NULLIF(Total_Volume, 0), 2) AS Avg_Txn_Value
    FROM state_gmv
    ORDER BY Total_GMV DESC
    LIMIT 5;
    """
    df = pd.read_sql_query(query, conn, params={"year": year})
    conn.close()
    return df


# ──────────────────────────────────────────────────────────────────────────────
# QUERY 2 — Year-over-Year Growth Rate per State
# ──────────────────────────────────────────────────────────────────────────────
def yoy_growth_rate() -> pd.DataFrame:
    """Calculate YoY growth rate of transaction volume for every state.

    Uses a self-join CTE to compare consecutive years.
    """
    conn = _get_conn()

    query = """
    WITH yearly AS (
        SELECT
            State,
            Year,
            SUM(Transaction_Count)  AS Total_Volume,
            SUM(Transaction_Amount) AS Total_GMV
        FROM aggregated_transactions
        GROUP BY State, Year
    )
    SELECT
        curr.State,
        curr.Year,
        curr.Total_Volume   AS Volume,
        prev.Total_Volume   AS Prev_Volume,
        CASE
            WHEN prev.Total_Volume IS NULL OR prev.Total_Volume = 0 THEN NULL
            ELSE ROUND(
                (CAST(curr.Total_Volume AS REAL) - prev.Total_Volume)
                / prev.Total_Volume * 100, 2
            )
        END AS YoY_Growth_Pct
    FROM yearly curr
    LEFT JOIN yearly prev
        ON curr.State = prev.State
        AND curr.Year = prev.Year + 1
    ORDER BY curr.State, curr.Year;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


# ──────────────────────────────────────────────────────────────────────────────
# QUERY 3 — Transaction Type Breakdown Across Quarters
# ──────────────────────────────────────────────────────────────────────────────
def transaction_type_breakdown(year: int | None = None) -> pd.DataFrame:
    """Breakdown of transaction types across quarters for a given year."""
    conn = _get_conn()

    query = """
    WITH target_year AS (
        SELECT COALESCE(:year, MAX(Year)) AS yr
        FROM aggregated_transactions
    )
    SELECT
        Transaction_Type,
        Quarter,
        SUM(Transaction_Count)  AS Total_Count,
        SUM(Transaction_Amount) AS Total_Amount
    FROM aggregated_transactions, target_year
    WHERE Year = target_year.yr
    GROUP BY Transaction_Type, Quarter
    ORDER BY Transaction_Type, Quarter;
    """
    df = pd.read_sql_query(query, conn, params={"year": year})
    conn.close()
    return df


# ──────────────────────────────────────────────────────────────────────────────
# HELPER — Generic filtered query (used by the Streamlit dashboard)
# ──────────────────────────────────────────────────────────────────────────────
def get_filtered_data(
    years: list[int] | None = None,
    quarters: list[int] | None = None,
    states: list[str] | None = None,
) -> pd.DataFrame:
    """Return aggregated_transactions rows matching the supplied filters."""
    conn = _get_conn()

    query = "SELECT * FROM aggregated_transactions WHERE 1=1"
    params: list = []

    if years:
        placeholders = ",".join("?" * len(years))
        query += f" AND Year IN ({placeholders})"
        params.extend(years)

    if quarters:
        placeholders = ",".join("?" * len(quarters))
        query += f" AND Quarter IN ({placeholders})"
        params.extend(quarters)

    if states:
        placeholders = ",".join("?" * len(states))
        query += f" AND State IN ({placeholders})"
        params.extend(states)

    df = pd.read_sql_query(query, conn, params=params)
    conn.close()
    return df


def get_unique_values(column: str) -> list:
    """Return sorted unique values for a given column."""
    conn = _get_conn()
    df = pd.read_sql_query(
        f"SELECT DISTINCT {column} FROM aggregated_transactions ORDER BY {column}",
        conn,
    )
    conn.close()
    return df[column].tolist()


if __name__ == "__main__":
    print("=" * 60)
    print("QUERY 1 -- Top 5 States by GMV (Latest Year)")
    print("=" * 60)
    print(top_states_by_gmv())

    print("\n" + "=" * 60)
    print("QUERY 2 -- YoY Growth Rate (sample)")
    print("=" * 60)
    yoy = yoy_growth_rate()
    print(yoy[yoy["State"] == "Karnataka"])

    print("\n" + "=" * 60)
    print("QUERY 3 -- Transaction Type Breakdown (Latest Year)")
    print("=" * 60)
    print(transaction_type_breakdown())

