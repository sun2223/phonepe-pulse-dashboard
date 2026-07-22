"""
PhonePe Pulse — ETL Pipeline
Recursively parses the nested JSON directory structure from the cloned
PhonePe Pulse repository, extracts transaction metrics, cleans/transforms
them into a Pandas DataFrame, and loads the result into a SQLite database.
"""

import os
import json
import sqlite3
import pandas as pd

# ──────────────────────────────────────────────────────────────────────────────
# CONFIGURATION
# ──────────────────────────────────────────────────────────────────────────────
DATA_ROOT = os.path.join(
    os.path.dirname(__file__),
    "phonepe_pulse_data",
    "data",
    "aggregated",
    "transaction",
    "country",
    "india",
    "state",
)
DB_PATH = os.path.join(os.path.dirname(__file__), "phonepe_pulse.db")
TABLE_NAME = "aggregated_transactions"


# ──────────────────────────────────────────────────────────────────────────────
# EXTRACT — Recursively walk state → year → quarter JSON files
# ──────────────────────────────────────────────────────────────────────────────
def extract_transaction_data(data_root: str) -> list[dict]:
    """Walk the directory tree and parse every JSON file into flat records."""
    records: list[dict] = []

    for state_dir in sorted(os.listdir(data_root)):
        state_path = os.path.join(data_root, state_dir)
        if not os.path.isdir(state_path):
            continue

        # Convert slug → Title Case  (e.g. "andhra-pradesh" → "Andhra Pradesh")
        state_name = state_dir.replace("-", " ").title()
        # Fix "&" casing  (e.g. "Andaman & Nicobar Islands")
        state_name = state_name.replace(" And ", " & ").replace("&", "&")

        for year_dir in sorted(os.listdir(state_path)):
            year_path = os.path.join(state_path, year_dir)
            if not os.path.isdir(year_path):
                continue

            for quarter_file in sorted(os.listdir(year_path)):
                if not quarter_file.endswith(".json"):
                    continue

                quarter = int(quarter_file.replace(".json", ""))
                file_path = os.path.join(year_path, quarter_file)

                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                except (json.JSONDecodeError, UnicodeDecodeError):
                    print(f"  [WARN] Skipping malformed file: {file_path}")
                    continue

                if not data.get("success"):
                    continue

                transaction_data = data.get("data", {}).get("transactionData", [])
                for txn in transaction_data:
                    txn_name = txn.get("name", "Unknown")
                    for instrument in txn.get("paymentInstruments", []):
                        records.append(
                            {
                                "State": state_name,
                                "Year": int(year_dir),
                                "Quarter": quarter,
                                "Transaction_Type": txn_name,
                                "Transaction_Count": instrument.get("count", 0),
                                "Transaction_Amount": instrument.get("amount", 0.0),
                            }
                        )

    return records


# ──────────────────────────────────────────────────────────────────────────────
# TRANSFORM — Build & clean DataFrame
# ──────────────────────────────────────────────────────────────────────────────
def transform(records: list[dict]) -> pd.DataFrame:
    """Convert raw records into a clean, typed Pandas DataFrame."""
    df = pd.DataFrame(records)

    # Ensure correct types
    df["Year"] = df["Year"].astype(int)
    df["Quarter"] = df["Quarter"].astype(int)
    df["Transaction_Count"] = pd.to_numeric(df["Transaction_Count"], errors="coerce").fillna(0).astype(int)
    df["Transaction_Amount"] = pd.to_numeric(df["Transaction_Amount"], errors="coerce").fillna(0.0)

    # Drop exact duplicates (safety net)
    df.drop_duplicates(inplace=True)

    # Sort for consistent ordering
    df.sort_values(["State", "Year", "Quarter", "Transaction_Type"], inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


# ──────────────────────────────────────────────────────────────────────────────
# LOAD — Persist into SQLite
# ──────────────────────────────────────────────────────────────────────────────
def load_to_sqlite(df: pd.DataFrame, db_path: str, table_name: str) -> None:
    """Write the DataFrame into a SQLite table (replace if exists)."""
    conn = sqlite3.connect(db_path)
    df.to_sql(table_name, conn, if_exists="replace", index=False)

    # Verify row count
    cursor = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = cursor.fetchone()[0]
    print(f"  [OK] Loaded {count:,} rows into '{table_name}' table.")
    conn.close()


# ──────────────────────────────────────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────────────────────────────────────
def run_etl() -> pd.DataFrame:
    """Execute the full Extract → Transform → Load pipeline."""
    print("[1/3] EXTRACT -- Parsing JSON files ...")
    records = extract_transaction_data(DATA_ROOT)
    print(f"   Found {len(records):,} raw records across all states.")

    print("[2/3] TRANSFORM -- Building DataFrame ...")
    df = transform(records)
    print(f"   DataFrame shape: {df.shape}")
    print(df.head())

    print("[3/3] LOAD -- Writing to SQLite ...")
    load_to_sqlite(df, DB_PATH, TABLE_NAME)

    return df


if __name__ == "__main__":
    run_etl()
