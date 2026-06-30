"""
db.py
SQLite storage layer for parsed & categorized transactions.
"""

import sqlite3
import pandas as pd

DB_PATH = "finance_tracker.db"


def get_connection(db_path: str = DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            description TEXT,
            type TEXT,
            amount REAL,
            category TEXT,
            UNIQUE(date, description, amount)
        )
    """)
    conn.commit()
    return conn


def save_transactions(df: pd.DataFrame, conn=None):
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    df_to_save = df.copy()
    df_to_save["date"] = df_to_save["date"].astype(str)
    inserted = 0
    for _, row in df_to_save.iterrows():
        try:
            conn.execute(
                "INSERT OR IGNORE INTO transactions (date, description, type, amount, category) "
                "VALUES (?, ?, ?, ?, ?)",
                (row["date"], row["description"], row["type"], row["amount"], row["category"]),
            )
            inserted += conn.total_changes
        except sqlite3.Error:
            pass
    conn.commit()
    if own_conn:
        conn.close()
    return inserted


def load_transactions(conn=None) -> pd.DataFrame:
    own_conn = conn is None
    if own_conn:
        conn = get_connection()
    df = pd.read_sql("SELECT * FROM transactions ORDER BY date", conn)
    if own_conn:
        conn.close()
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


if __name__ == "__main__":
    from pdf_parser import parse_statement
    from categorizer import categorize_dataframe

    df = parse_statement("sample_statement.pdf")
    df = categorize_dataframe(df)
    conn = get_connection()
    save_transactions(df, conn)
    loaded = load_transactions(conn)
    print(f"Loaded {len(loaded)} transactions from DB")
    print(loaded.head())
