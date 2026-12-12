from contextlib import contextmanager
import os
import re
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from config import TestConfig
from database import db_connection, repository
from database.seed_data import APPLICATIONS_SEED, CATEGORIES_SEED
from utils.cache import app_cache
from utils.security import reset_rate_limits
from utils.validators import slugify


class SQLiteTestAdapter:
    """
    Lightweight SQLite adapter translating MySQL parameterized queries (%s, FIELD, INSERT IGNORE)
    so full Flask + Repository integration tests execute deterministically without external state.
    """

    def __init__(self) -> None:
        self.conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()
        self._seed()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE admins (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                totp_secret TEXT,
                totp_enabled INTEGER NOT NULL DEFAULT 0,
                failed_login_attempts INTEGER NOT NULL DEFAULT 0,
                locked_until DATETIME,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE categories (
                category_id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_name TEXT NOT NULL UNIQUE,
                slug TEXT NOT NULL UNIQUE,
                category_description TEXT NOT NULL,
                category_icon TEXT NOT NULL DEFAULT 'fa-solid fa-chart-line',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE applications (
                app_id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_name TEXT NOT NULL,
                slug TEXT NOT NULL UNIQUE,
                category_id INTEGER NOT NULL REFERENCES categories(category_id) ON DELETE RESTRICT,
                description TEXT NOT NULL,
                detailed_description TEXT,
                features TEXT,
                advantages TEXT,
                limitations TEXT,
                important_notice TEXT,
                logo TEXT NOT NULL DEFAULT 'default-app.svg',
                official_website TEXT NOT NULL,
                official_source_url TEXT,
                fee_source_url TEXT,
                regulatory_source_url TEXT,
                publisher TEXT,
                pricing_model TEXT NOT NULL DEFAULT 'Free',
                region TEXT NOT NULL DEFAULT 'Global',
                brokerage_charges TEXT,
                account_opening_charges TEXT,
                amc_charges TEXT,
                supported_markets TEXT,
                trading_segments TEXT,
                charting_features TEXT,
                technical_indicators TEXT,
                algo_support INTEGER NOT NULL DEFAULT 0,
                api_available INTEGER NOT NULL DEFAULT 0,
                api_docs_url TEXT,
                is_broker INTEGER NOT NULL DEFAULT 0,
                beginner_friendly INTEGER NOT NULL DEFAULT 0,
                open_source INTEGER NOT NULL DEFAULT 0,
                customer_support TEXT,
                regulatory_info TEXT,
                featured INTEGER NOT NULL DEFAULT 0,
                verification_status TEXT NOT NULL DEFAULT 'pending',
                last_checked_at DATETIME,
                verification_expiry DATE,
                verification_notes TEXT,
                popularity_score INTEGER NOT NULL DEFAULT 0,
                view_count INTEGER NOT NULL DEFAULT 0,
                click_count INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE app_categories (
                app_id INTEGER NOT NULL REFERENCES applications(app_id) ON DELETE CASCADE,
                category_id INTEGER NOT NULL REFERENCES categories(category_id) ON DELETE CASCADE,
                PRIMARY KEY (app_id, category_id)
            );
            CREATE TABLE app_downloads (
                download_id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_id INTEGER NOT NULL REFERENCES applications(app_id) ON DELETE CASCADE,
                platform TEXT NOT NULL,
                download_url TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (app_id, platform)
            );
            CREATE TABLE contact_messages (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE broken_link_reports (
                report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_id INTEGER NOT NULL REFERENCES applications(app_id) ON DELETE CASCADE,
                reported_url TEXT,
                issue_type TEXT NOT NULL DEFAULT 'Broken Link',
                details TEXT NOT NULL,
                reporter_email TEXT,
                status TEXT NOT NULL DEFAULT 'open',
                admin_note TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE app_suggestions (
                suggestion_id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_name TEXT NOT NULL,
                category_name TEXT NOT NULL,
                official_website TEXT NOT NULL,
                platforms TEXT,
                description TEXT NOT NULL,
                submitter_email TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                admin_note TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE app_reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_id INTEGER NOT NULL REFERENCES applications(app_id) ON DELETE CASCADE,
                author_name TEXT NOT NULL,
                reviewer_email TEXT NOT NULL,
                email_verified INTEGER NOT NULL DEFAULT 0,
                verification_token TEXT,
                rating INTEGER NOT NULL,
                title TEXT NOT NULL,
                review_text TEXT NOT NULL,
                helpful_count INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (app_id, reviewer_email)
            );
            CREATE TABLE review_helpful_votes (
                vote_id INTEGER PRIMARY KEY AUTOINCREMENT,
                review_id INTEGER NOT NULL REFERENCES app_reviews(review_id) ON DELETE CASCADE,
                voter_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (review_id, voter_hash)
            );
            CREATE TABLE ad_placements (
                placement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                slot_key TEXT NOT NULL UNIQUE,
                label TEXT NOT NULL,
                ad_slot_id TEXT NOT NULL DEFAULT '',
                enabled INTEGER NOT NULL DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE admin_activity_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER,
                admin_username TEXT NOT NULL,
                action TEXT NOT NULL,
                target_type TEXT,
                target_id INTEGER,
                details TEXT,
                ip_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE search_queries (
                query_id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_text TEXT NOT NULL UNIQUE,
                search_count INTEGER NOT NULL DEFAULT 1,
                last_searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE margin_rules (
                rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                exchange TEXT NOT NULL,
                segment TEXT NOT NULL,
                margin_pct REAL,
                max_leverage REAL,
                source_url TEXT,
                effective_date DATE,
                notes TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (exchange, segment)
            );
            CREATE TABLE tax_rules (
                rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                tax_type TEXT NOT NULL,
                asset_class TEXT NOT NULL,
                holding_period_months INTEGER NOT NULL DEFAULT 12,
                rate_pct REAL,
                annual_exemption REAL,
                effective_from DATE,
                source_url TEXT,
                notes TEXT,
                is_active INTEGER NOT NULL DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (tax_type, asset_class)
            );
            CREATE TABLE calendar_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL DEFAULT 'other',
                title TEXT NOT NULL,
                event_date DATE NOT NULL,
                exchange TEXT,
                description TEXT,
                source_url TEXT,
                status TEXT NOT NULL DEFAULT 'scheduled',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (title, event_date)
            );
            """
        )

    def _seed(self) -> None:
        slug_to_id = {}
        for cat in CATEGORIES_SEED:
            cur = self.conn.execute(
                "INSERT INTO categories (category_name, slug, category_description, category_icon) VALUES (?, ?, ?, ?)",
                (cat["category_name"], cat["slug"], cat["category_description"], cat["category_icon"]),
            )
            slug_to_id[cat["slug"]] = cur.lastrowid

        for item in APPLICATIONS_SEED:
            primary_id = slug_to_id[item["category_slug"]]
            cur = self.conn.execute(
                """
                INSERT INTO applications (
                    app_name, slug, category_id, description, detailed_description,
                    features, advantages, limitations, important_notice, logo,
                    official_website, official_source_url, fee_source_url, regulatory_source_url,
                    publisher, pricing_model, region,
                    brokerage_charges, account_opening_charges, amc_charges,
                    supported_markets, trading_segments, charting_features, technical_indicators,
                    algo_support, api_available, api_docs_url, is_broker,
                    beginner_friendly, open_source, customer_support, regulatory_info,
                    featured, verification_status, last_checked_at, verification_notes, popularity_score
                ) VALUES (
                    ?, ?, ?, ?, ?,
                    ?, ?, ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?, ?, ?,
                    ?, ?, ?, ?, ?
                )
                """,
                (
                    item["app_name"],
                    slugify(item["app_name"]),
                    primary_id,
                    item["description"],
                    item["detailed_description"],
                    item["features"],
                    item.get("advantages"),
                    item.get("limitations"),
                    item["important_notice"],
                    item["logo"],
                    item["official_website"],
                    item.get("official_source_url") or item["official_website"],
                    item.get("fee_source_url"),
                    item.get("regulatory_source_url"),
                    item.get("publisher"),
                    item.get("pricing_model", "Free"),
                    item.get("region", "Global"),
                    item.get("brokerage_charges"),
                    item.get("account_opening_charges"),
                    item.get("amc_charges"),
                    item.get("supported_markets"),
                    item.get("trading_segments"),
                    item.get("charting_features"),
                    item.get("technical_indicators"),
                    1 if item.get("algo_support") else 0,
                    1 if item.get("api_available") else 0,
                    item.get("api_docs_url"),
                    1 if item.get("is_broker") else 0,
                    1 if item.get("beginner_friendly") else 0,
                    1 if item.get("open_source") else 0,
                    item.get("customer_support"),
                    item.get("regulatory_info"),
                    1 if item["featured"] else 0,
                    item["verification_status"],
                    item.get("last_checked_at"),
                    item.get("verification_notes"),
                    0,
                ),
            )
            app_id = cur.lastrowid
            for extra_slug in item.get("extra_categories", []):
                eid = slug_to_id.get(extra_slug)
                if eid and eid != primary_id:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO app_categories (app_id, category_id) VALUES (?, ?)",
                        (app_id, eid),
                    )
            for plat, url in item["downloads"].items():
                self.conn.execute(
                    "INSERT INTO app_downloads (app_id, platform, download_url) VALUES (?, ?, ?)",
                    (app_id, plat, url),
                )

        for key, label in [
            ("hero", "Hero Leaderboard Placement"),
            ("infeed", "Homepage & Directory In-Feed Placement"),
            ("details", "Application Details Placement"),
            ("footer", "Footer Banner Placement"),
        ]:
            self.conn.execute(
                "INSERT INTO ad_placements (slot_key, label, ad_slot_id, enabled) VALUES (?, ?, '', 1)",
                (key, label),
            )

        for ex, seg, notes in [
            ("NSE", "Equity Delivery", "Not yet configured in Admin"),
            ("NSE", "Equity Intraday", "Not yet configured in Admin"),
        ]:
            self.conn.execute(
                "INSERT INTO margin_rules (exchange, segment, margin_pct, max_leverage, notes, is_active) VALUES (?, ?, NULL, NULL, ?, 1)",
                (ex, seg, notes),
            )

        for tt, ac, months in [
            ("STCG", "Listed Equity / Equity-Oriented Mutual Funds (STT Paid)", 12),
            ("LTCG", "Listed Equity / Equity-Oriented Mutual Funds (STT Paid)", 12),
        ]:
            self.conn.execute(
                "INSERT INTO tax_rules (tax_type, asset_class, holding_period_months, rate_pct, annual_exemption, is_active) VALUES (?, ?, ?, NULL, NULL, 1)",
                (tt, ac, months),
            )
        self.conn.commit()

    @staticmethod
    def _translate_sql(query: str) -> str:
        sql = query.replace("%s", "?")
        sql = sql.replace("INSERT IGNORE INTO", "INSERT OR IGNORE INTO")
        sql = sql.replace("NOW()", "CURRENT_TIMESTAMP")
        sql = re.sub(
            r"ON DUPLICATE KEY UPDATE\s+search_count\s*=\s*search_count\s*\+\s*1,\s*last_searched_at\s*=\s*CURRENT_TIMESTAMP",
            "ON CONFLICT(query_text) DO UPDATE SET search_count = search_count + 1, last_searched_at = CURRENT_TIMESTAMP",
            sql,
        )
        sql = re.sub(
            r"ORDER BY FIELD\(platform,\s*'Android',\s*'iOS',\s*'Windows',\s*'macOS',\s*'Web'\)",
            "ORDER BY CASE platform WHEN 'Android' THEN 1 WHEN 'iOS' THEN 2 WHEN 'Windows' THEN 3 WHEN 'macOS' THEN 4 ELSE 5 END",
            sql,
        )
        return sql

    class _CursorProxy:
        def __init__(self, conn: sqlite3.Connection, translate_fn):
            self._conn = conn
            self._translate = translate_fn
            self._cur = None
            self.lastrowid = None
            self.rowcount = 0

        def execute(self, query: str, params: tuple = ()):
            self._cur = self._conn.execute(self._translate(query), params)
            self.lastrowid = self._cur.lastrowid
            self.rowcount = self._cur.rowcount
            return self._cur

        def fetchall(self):
            return [dict(r) for r in self._cur.fetchall()] if self._cur else []

        def fetchone(self):
            row = self._cur.fetchone() if self._cur else None
            return dict(row) if row else None

        def close(self):
            if self._cur:
                self._cur.close()

    @contextmanager
    def transaction(self):
        cur = self._CursorProxy(self.conn, self._translate_sql)
        try:
            yield self.conn, cur
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise
        finally:
            cur.close()

    def fetch_all(self, query: str, params: tuple = ()):
        cur = self.conn.execute(self._translate_sql(query), params)
        rows = [dict(r) for r in cur.fetchall()]
        cur.close()
        return rows

    def fetch_one(self, query: str, params: tuple = ()):
        cur = self.conn.execute(self._translate_sql(query), params)
        row = cur.fetchone()
        cur.close()
        return dict(row) if row else None

    def execute_query(self, query: str, params: tuple = ()) -> int:
        cur = self.conn.execute(self._translate_sql(query), params)
        self.conn.commit()
        count = cur.rowcount
        cur.close()
        return count

    def execute_insert(self, query: str, params: tuple = ()) -> int:
        cur = self.conn.execute(self._translate_sql(query), params)
        self.conn.commit()
        lid = cur.lastrowid
        cur.close()
        return lid


@pytest.fixture()
def test_db(monkeypatch):
    app_cache.clear()
    reset_rate_limits()
    adapter = SQLiteTestAdapter()
    monkeypatch.setattr(db_connection, "db", adapter)
    monkeypatch.setattr(repository, "db", adapter)
    repository.create_admin_user("testadmin", "admin@example.com", "StrongPass!2026")
    return adapter


@pytest.fixture()
def app(test_db):
    flask_app = create_app(TestConfig)
    return flask_app


@pytest.fixture()
def client(app):
    return app.test_client()
