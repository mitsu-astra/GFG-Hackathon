import sqlite3
import csv
import re
from pathlib import Path


class DatabaseManager:
    """Manages an in-memory SQLite database loaded from CSV files."""

    def __init__(self):
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.conn.row_factory = sqlite3.Row

    # ------------------------------------------------------------------ #
    #  CSV Loading
    # ------------------------------------------------------------------ #
    def load_csv(self, file_path: str, table_name: str):
        """Load a CSV file into a SQLite table, inferring column types."""
        table_name = self._sanitize_name(table_name)

        with open(file_path, "r", encoding="utf-8-sig") as f:
            reader = csv.reader(f)
            raw_headers = next(reader)
            headers = [self._sanitize_name(h) for h in raw_headers]
            rows = list(reader)

        col_types = self._infer_types(headers, rows)

        cur = self.conn.cursor()
        cur.execute(f"DROP TABLE IF EXISTS [{table_name}]")
        col_defs = ", ".join(
            f"[{h}] {t}" for h, t in zip(headers, col_types)
        )
        cur.execute(f"CREATE TABLE [{table_name}] ({col_defs})")

        placeholders = ", ".join(["?"] * len(headers))
        for row in rows:
            cleaned = [v.strip() if isinstance(v, str) else v for v in row[: len(headers)]]
            while len(cleaned) < len(headers):
                cleaned.append(None)
            # Cast numeric strings
            casted = []
            for val, ctype in zip(cleaned, col_types):
                if val in (None, ""):
                    casted.append(None)
                elif ctype == "INTEGER":
                    try:
                        casted.append(int(val))
                    except (ValueError, TypeError):
                        casted.append(val)
                elif ctype == "REAL":
                    try:
                        casted.append(float(val))
                    except (ValueError, TypeError):
                        casted.append(val)
                else:
                    casted.append(val)
            cur.execute(f"INSERT INTO [{table_name}] VALUES ({placeholders})", casted)

        self.conn.commit()

    # ------------------------------------------------------------------ #
    #  Query Execution (read-only)
    # ------------------------------------------------------------------ #
    def execute_query(self, sql: str) -> list:
        """Execute a read-only SQL SELECT query. Returns list of dicts."""
        sql_stripped = sql.strip()
        # Remove trailing semicolons
        while sql_stripped.endswith(";"):
            sql_stripped = sql_stripped[:-1].strip()

        # Only allow SELECT
        if not sql_stripped.upper().startswith("SELECT"):
            raise ValueError("Only SELECT queries are allowed")

        # Block multiple statements
        if ";" in sql_stripped:
            raise ValueError("Multiple statements are not allowed")

        cur = self.conn.cursor()
        cur.execute(sql_stripped)
        columns = [desc[0] for desc in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]

    # ------------------------------------------------------------------ #
    #  Schema Introspection
    # ------------------------------------------------------------------ #
    def get_tables(self) -> list:
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        return [row[0] for row in cur.fetchall()]

    def get_schema(self) -> dict:
        schema = {}
        for table in self.get_tables():
            schema[table] = self.get_table_schema(table)
        return schema

    def get_table_schema(self, table_name: str) -> list:
        cur = self.conn.cursor()
        cur.execute(f"PRAGMA table_info([{table_name}])")
        return [{"name": row[1], "type": row[2]} for row in cur.fetchall()]

    def get_sample_data(self, limit: int = 5) -> dict:
        samples = {}
        for table in self.get_tables():
            cur = self.conn.cursor()
            cur.execute(f"SELECT * FROM [{table}] LIMIT {int(limit)}")
            columns = [desc[0] for desc in cur.description]
            samples[table] = [dict(zip(columns, row)) for row in cur.fetchall()]
        return samples

    # ------------------------------------------------------------------ #
    #  Helpers
    # ------------------------------------------------------------------ #
    @staticmethod
    def _sanitize_name(name: str) -> str:
        name = name.strip().replace(" ", "_").replace("-", "_").lower()
        name = re.sub(r"[^a-z0-9_]", "", name)
        if not name or not name[0].isalpha():
            name = "col_" + name
        return name

    @staticmethod
    def _infer_types(headers, rows, sample_size=200):
        col_types = []
        for i in range(len(headers)):
            is_int = True
            is_float = True
            for row in rows[:sample_size]:
                if i >= len(row):
                    continue
                val = row[i].strip()
                if not val:
                    continue
                try:
                    int(val)
                except ValueError:
                    is_int = False
                    try:
                        float(val)
                    except ValueError:
                        is_float = False
                        break
            if is_int and not is_float:
                col_types.append("INTEGER")
            elif is_float or (is_int and is_float):
                # if all values parse as int, treat as INTEGER
                col_types.append("INTEGER" if is_int else "REAL")
            else:
                col_types.append("TEXT")
        return col_types
