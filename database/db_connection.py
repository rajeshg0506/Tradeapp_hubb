from contextlib import contextmanager
import os
from typing import Any, Optional

from flask import current_app
import mysql.connector
from mysql.connector import pooling


class DatabaseManager:
    """Thread-safe MySQL connection pool and parameterized query helper."""

    def __init__(self) -> None:
        self._pool: Optional[pooling.MySQLConnectionPool] = None
        self._config_key: Optional[tuple] = None

    def _get_pool(self) -> pooling.MySQLConnectionPool:
        cfg = current_app.config
        key = (
            cfg["MYSQL_HOST"],
            cfg["MYSQL_PORT"],
            cfg["MYSQL_USER"],
            cfg["MYSQL_DATABASE"],
        )
        if self._pool is None or self._config_key != key:
            self._pool = pooling.MySQLConnectionPool(
                pool_name="tradeapps_hub_pool",
                pool_size=cfg.get("MYSQL_POOL_SIZE", 5),
                pool_reset_session=True,
                host=cfg["MYSQL_HOST"],
                port=cfg["MYSQL_PORT"],
                user=cfg["MYSQL_USER"],
                password=cfg["MYSQL_PASSWORD"],
                database=cfg["MYSQL_DATABASE"],
                charset="utf8mb4",
                collation="utf8mb4_unicode_ci",
                autocommit=False,
            )
            self._config_key = key
        return self._pool

    @contextmanager
    def get_connection(self):
        """Yield a pooled MySQL connection and close (return) it cleanly."""
        conn = self._get_pool().get_connection()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self):
        """Context manager for atomic multi-statement transactions."""
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=True, buffered=True)
            try:
                yield conn, cursor
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()

    def fetch_all(self, query: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Execute a SELECT query and return all rows as dictionaries."""
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=True, buffered=True)
            try:
                cursor.execute(query, params)
                return cursor.fetchall()
            finally:
                cursor.close()

    def fetch_one(self, query: str, params: tuple = ()) -> Optional[dict[str, Any]]:
        """Execute a SELECT query and return a single row or None."""
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=True, buffered=True)
            try:
                cursor.execute(query, params)
                return cursor.fetchone()
            finally:
                cursor.close()

    def execute_query(self, query: str, params: tuple = ()) -> int:
        """Execute an INSERT/UPDATE/DELETE query and return affected row count."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params)
                conn.commit()
                return cursor.rowcount
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()

    def execute_insert(self, query: str, params: tuple = ()) -> int:
        """Execute an INSERT query and return the generated primary key."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.execute(query, params)
                conn.commit()
                return cursor.lastrowid
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()

    @staticmethod
    def ensure_schema(
        host: str,
        port: int,
        user: str,
        password: str,
        schema_path: Optional[str] = None,
    ) -> None:
        """Create the database and execute schema.sql using a raw server connection."""
        if schema_path is None:
            schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            charset="utf8mb4",
        )
        try:
            cursor = conn.cursor()
            for statement in [s.strip() for s in sql_script.split(";") if s.strip()]:
                cursor.execute(statement)
            conn.commit()
            cursor.close()
        finally:
            conn.close()


db = DatabaseManager()
