from datetime import datetime
import json
import os
import sqlite3
from typing import Any, List, Optional
import uuid

try:
    from app.models import (
        CategoryRecord,
        TransactionCreate,
        TransactionRecord,
        TransactionType,
    )
except ModuleNotFoundError:
    from models import (
        CategoryRecord,
        TransactionCreate,
        TransactionRecord,
        TransactionType,
    )


class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            base_dir = (
                os.environ.get("FLET_APP_STORAGE_DATA")
                or os.environ.get("HOME")
                or os.path.expanduser("~")
            )
            data_dir = os.path.join(base_dir, ".budget_manager")
            try:
                os.makedirs(data_dir, exist_ok=True)
                test_file = os.path.join(data_dir, ".write_test")
                with open(test_file, "w") as f:
                    f.write("1")
                os.remove(test_file)
            except Exception:
                data_dir = os.path.abspath(os.path.dirname(__file__))
            self.db_path = os.path.join(data_dir, "budget_manager.db")
        else:
            self.db_path = db_path
        self._init_tables()
        self._run_migrations()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_tables(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id TEXT PRIMARY KEY,
                    name TEXT UNIQUE NOT NULL,
                    is_default INTEGER NOT NULL DEFAULT 0,
                    is_active INTEGER NOT NULL DEFAULT 1,
                    updated_at TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS transactions (
                    id TEXT PRIMARY KEY,
                    amount REAL NOT NULL,
                    type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    sub_category TEXT,
                    sub_detail TEXT,
                    custom_reason TEXT,
                    counterparty TEXT,
                    location TEXT,
                    payment_mode TEXT NOT NULL DEFAULT 'UPI',
                    date TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    is_settled INTEGER NOT NULL DEFAULT 0,
                    is_synced INTEGER NOT NULL DEFAULT 0
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT PRIMARY KEY,
                    cap_amount REAL NOT NULL DEFAULT 10000.0,
                    updated_at TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS preferences (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            conn.commit()

    def _run_migrations(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("PRAGMA table_info(transactions)")
            existing_cols = [row["name"] for row in cursor.fetchall()]
            if "sub_category" not in existing_cols:
                cursor.execute("ALTER TABLE transactions ADD COLUMN sub_category TEXT")
            if "sub_detail" not in existing_cols:
                cursor.execute("ALTER TABLE transactions ADD COLUMN sub_detail TEXT")
            if "is_settled" not in existing_cols:
                cursor.execute(
                    "ALTER TABLE transactions ADD COLUMN is_settled INTEGER NOT NULL DEFAULT 0"
                )
            conn.commit()

    def get_preference(self, key: str, default: str = "") -> str:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT value FROM preferences WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row["value"] if row else default

    def set_preference(self, key: str, value: str) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO preferences (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
                (key, value),
            )
            conn.commit()

    def add_transaction(self, tx: TransactionCreate) -> str:
        now_str = datetime.utcnow().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO transactions (
                    id, amount, type, category, sub_category, sub_detail, custom_reason,
                    counterparty, location, payment_mode, date, created_at, is_settled, is_synced
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
            """,
                (
                    tx.id,
                    tx.amount,
                    tx.type.value,
                    tx.category,
                    tx.sub_category,
                    tx.sub_detail,
                    tx.custom_reason.strip() if tx.custom_reason else None,
                    tx.counterparty.strip() if tx.counterparty else None,
                    tx.location.strip() if tx.location else None,
                    tx.payment_mode.value,
                    tx.date,
                    now_str,
                    1 if tx.is_settled else 0,
                ),
            )
            conn.commit()
            return tx.id

    def delete_transaction(self, tx_id: str) -> bool:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_all_transactions(self) -> None:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transactions")
            conn.commit()

    def get_ledger_records(
        self, selected_date: Optional[str] = None, search_query: Optional[str] = None
    ) -> List[TransactionRecord]:
        query = """
            SELECT 
                id, amount, type, category, sub_category, sub_detail, custom_reason,
                counterparty, location, payment_mode, date, created_at, is_settled, is_synced,
                SUM(CASE 
                    WHEN type = 'INCOME' THEN amount 
                    WHEN type = 'EXPENSE' THEN -amount 
                    WHEN type = 'LENT' THEN -amount 
                    WHEN type = 'BORROWED' THEN amount 
                    ELSE 0 END)
                    OVER (ORDER BY date ASC, created_at ASC) AS running_balance
            FROM transactions
        """
        conditions = []
        params: list = []
        if selected_date:
            conditions.append("date = ?")
            params.append(selected_date)
        if search_query and search_query.strip():
            wildcard = f"%{search_query.strip()}%"
            conditions.append(
                "(category LIKE ? OR sub_category LIKE ? OR custom_reason LIKE ? OR counterparty LIKE ? OR location LIKE ?)"
            )
            params.extend([wildcard, wildcard, wildcard, wildcard, wildcard])

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY date DESC, created_at DESC"

        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [
                TransactionRecord(
                    id=row["id"],
                    amount=row["amount"],
                    type=TransactionType(row["type"]),
                    category=row["category"],
                    sub_category=row["sub_category"],
                    sub_detail=row["sub_detail"],
                    custom_reason=row["custom_reason"],
                    counterparty=row["counterparty"],
                    location=row["location"],
                    payment_mode=row["payment_mode"],
                    date=row["date"],
                    created_at=row["created_at"],
                    is_settled=bool(row["is_settled"]),
                    is_synced=bool(row["is_synced"]),
                    running_balance=(
                        row["running_balance"]
                        if row["running_balance"] is not None
                        else 0.0
                    ),
                )
                for row in rows
            ]

    def get_current_balance(self) -> float:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT SUM(CASE 
                    WHEN type = 'INCOME' THEN amount 
                    WHEN type = 'EXPENSE' THEN -amount 
                    WHEN type = 'LENT' THEN -amount 
                    WHEN type = 'BORROWED' THEN amount 
                    ELSE 0 END) AS total_balance
                FROM transactions
            """)
            row = cursor.fetchone()
            if row and row["total_balance"] is not None:
                return float(row["total_balance"])
            return 0.0

    def get_budget_cap(self, month_str: str) -> float:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT cap_amount FROM budgets WHERE month = ?", (month_str,)
            )
            row = cursor.fetchone()
            if row:
                return float(row["cap_amount"])
            return 10000.0

    def set_budget_cap(self, month_str: str, cap: float) -> None:
        now_str = datetime.utcnow().isoformat()
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO budgets (month, cap_amount, updated_at) VALUES (?, ?, ?)
                ON CONFLICT(month) DO UPDATE SET cap_amount = excluded.cap_amount, updated_at = excluded.updated_at
            """,
                (month_str, cap, now_str),
            )
            conn.commit()

    def export_backup_json(self) -> str:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transactions")
            tx_rows = [dict(r) for r in cursor.fetchall()]
            cursor.execute("SELECT * FROM budgets")
            budget_rows = [dict(r) for r in cursor.fetchall()]
            cursor.execute("SELECT * FROM preferences")
            pref_rows = [dict(r) for r in cursor.fetchall()]
            payload = {
                "schema_version": 2,
                "exported_at": datetime.utcnow().isoformat(),
                "transactions": tx_rows,
                "budgets": budget_rows,
                "preferences": pref_rows,
            }
            return json.dumps(payload, indent=2)

    def restore_backup_json(self, json_data: str) -> bool:
        try:
            payload = json.loads(json_data)
            with self._get_connection() as conn:
                cursor = conn.cursor()
                for t in payload.get("transactions", []):
                    cursor.execute(
                        """
                        INSERT INTO transactions (
                            id, amount, type, category, sub_category, sub_detail, custom_reason,
                            counterparty, location, payment_mode, date, created_at, is_settled, is_synced
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                        ON CONFLICT(id) DO UPDATE SET
                            amount=excluded.amount, type=excluded.type, category=excluded.category,
                            sub_category=excluded.sub_category, sub_detail=excluded.sub_detail,
                            custom_reason=excluded.custom_reason, counterparty=excluded.counterparty,
                            location=excluded.location, payment_mode=excluded.payment_mode,
                            date=excluded.date, is_settled=excluded.is_settled
                    """,
                        (
                            t["id"],
                            t["amount"],
                            t["type"],
                            t["category"],
                            t.get("sub_category"),
                            t.get("sub_detail"),
                            t.get("custom_reason"),
                            t.get("counterparty"),
                            t.get("location"),
                            t.get("payment_mode", "UPI"),
                            t["date"],
                            t.get("created_at", datetime.utcnow().isoformat()),
                            t.get("is_settled", 0),
                        ),
                    )
                for b in payload.get("budgets", []):
                    cursor.execute(
                        """
                        INSERT INTO budgets (month, cap_amount, updated_at) VALUES (?, ?, ?)
                        ON CONFLICT(month) DO UPDATE SET cap_amount=excluded.cap_amount, updated_at=excluded.updated_at
                    """,
                        (
                            b["month"],
                            b["cap_amount"],
                            b.get("updated_at", datetime.utcnow().isoformat()),
                        ),
                    )
                for p in payload.get("preferences", []):
                    cursor.execute(
                        """
                        INSERT INTO preferences (key, value) VALUES (?, ?)
                        ON CONFLICT(key) DO UPDATE SET value=excluded.value
                    """,
                        (p["key"], p["value"]),
                    )
                conn.commit()
                return True
        except Exception:
            return False

    def get_unsynced_transactions(self) -> List[dict]:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transactions WHERE is_synced = 0")
            return [dict(row) for row in cursor.fetchall()]

    def mark_transactions_synced(self, tx_ids: List[str]) -> None:
        if not tx_ids:
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            placeholders = ",".join(["?"] * len(tx_ids))
            cursor.execute(
                f"UPDATE transactions SET is_synced = 1 WHERE id IN ({placeholders})",
                tx_ids,
            )
            conn.commit()

    def merge_remote_transactions(self, remote_records: Any) -> None:
        if not remote_records or not isinstance(remote_records, list):
            return
        with self._get_connection() as conn:
            cursor = conn.cursor()
            for r in remote_records:
                cursor.execute(
                    """
                    INSERT INTO transactions (
                        id, amount, type, category, sub_category, sub_detail, custom_reason,
                        counterparty, location, payment_mode, date, created_at, is_settled, is_synced
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                    ON CONFLICT(id) DO UPDATE SET
                        amount = excluded.amount,
                        type = excluded.type,
                        category = excluded.category,
                        sub_category = excluded.sub_category,
                        sub_detail = excluded.sub_detail,
                        custom_reason = excluded.custom_reason,
                        counterparty = excluded.counterparty,
                        location = excluded.location,
                        payment_mode = excluded.payment_mode,
                        date = excluded.date,
                        is_settled = excluded.is_settled,
                        is_synced = 1
                """,
                    (
                        r["id"],
                        float(r["amount"]),
                        r["type"],
                        r["category"],
                        r.get("sub_category"),
                        r.get("sub_detail"),
                        r.get("custom_reason"),
                        r.get("counterparty"),
                        r.get("location"),
                        r.get("payment_mode", "UPI"),
                        r["date"],
                        r.get("created_at", datetime.utcnow().isoformat()),
                        1 if r.get("is_settled") else 0,
                    ),
                )
            conn.commit()
