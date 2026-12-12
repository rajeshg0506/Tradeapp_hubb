"""
Safe idempotent database migrations for TradeApps Hub.
Preserves all existing records while adding new schema columns, indexes, and tables.
"""
from flask import current_app
from database.db_connection import db


APP_COLUMN_MIGRATIONS = [
    ("advantages", "ALTER TABLE applications ADD COLUMN advantages TEXT NULL AFTER features"),
    ("limitations", "ALTER TABLE applications ADD COLUMN limitations TEXT NULL AFTER advantages"),
    ("official_source_url", "ALTER TABLE applications ADD COLUMN official_source_url VARCHAR(500) NULL AFTER official_website"),
    ("fee_source_url", "ALTER TABLE applications ADD COLUMN fee_source_url VARCHAR(500) NULL AFTER official_source_url"),
    ("regulatory_source_url", "ALTER TABLE applications ADD COLUMN regulatory_source_url VARCHAR(500) NULL AFTER fee_source_url"),
    ("publisher", "ALTER TABLE applications ADD COLUMN publisher VARCHAR(150) NULL AFTER regulatory_source_url"),
    ("pricing_model", "ALTER TABLE applications ADD COLUMN pricing_model VARCHAR(60) NOT NULL DEFAULT 'Free' AFTER publisher"),
    ("region", "ALTER TABLE applications ADD COLUMN region VARCHAR(60) NOT NULL DEFAULT 'Global' AFTER pricing_model"),
    ("brokerage_charges", "ALTER TABLE applications ADD COLUMN brokerage_charges VARCHAR(255) NULL AFTER region"),
    ("account_opening_charges", "ALTER TABLE applications ADD COLUMN account_opening_charges VARCHAR(255) NULL AFTER brokerage_charges"),
    ("amc_charges", "ALTER TABLE applications ADD COLUMN amc_charges VARCHAR(255) NULL AFTER account_opening_charges"),
    ("supported_markets", "ALTER TABLE applications ADD COLUMN supported_markets VARCHAR(255) NULL AFTER amc_charges"),
    ("trading_segments", "ALTER TABLE applications ADD COLUMN trading_segments VARCHAR(255) NULL AFTER supported_markets"),
    ("charting_features", "ALTER TABLE applications ADD COLUMN charting_features VARCHAR(255) NULL AFTER trading_segments"),
    ("technical_indicators", "ALTER TABLE applications ADD COLUMN technical_indicators VARCHAR(255) NULL AFTER charting_features"),
    ("algo_support", "ALTER TABLE applications ADD COLUMN algo_support TINYINT(1) NOT NULL DEFAULT 0 AFTER technical_indicators"),
    ("api_available", "ALTER TABLE applications ADD COLUMN api_available TINYINT(1) NOT NULL DEFAULT 0 AFTER algo_support"),
    ("api_docs_url", "ALTER TABLE applications ADD COLUMN api_docs_url VARCHAR(500) NULL AFTER api_available"),
    ("is_broker", "ALTER TABLE applications ADD COLUMN is_broker TINYINT(1) NOT NULL DEFAULT 0 AFTER api_docs_url"),
    ("beginner_friendly", "ALTER TABLE applications ADD COLUMN beginner_friendly TINYINT(1) NOT NULL DEFAULT 0 AFTER is_broker"),
    ("open_source", "ALTER TABLE applications ADD COLUMN open_source TINYINT(1) NOT NULL DEFAULT 0 AFTER beginner_friendly"),
    ("customer_support", "ALTER TABLE applications ADD COLUMN customer_support VARCHAR(255) NULL AFTER open_source"),
    ("regulatory_info", "ALTER TABLE applications ADD COLUMN regulatory_info VARCHAR(500) NULL AFTER customer_support"),
    ("last_checked_at", "ALTER TABLE applications ADD COLUMN last_checked_at DATETIME NULL AFTER verification_status"),
    ("verification_expiry", "ALTER TABLE applications ADD COLUMN verification_expiry DATE NULL AFTER last_checked_at"),
    ("verification_notes", "ALTER TABLE applications ADD COLUMN verification_notes TEXT NULL AFTER verification_expiry"),
    ("view_count", "ALTER TABLE applications ADD COLUMN view_count INT NOT NULL DEFAULT 0 AFTER popularity_score"),
    ("click_count", "ALTER TABLE applications ADD COLUMN click_count INT NOT NULL DEFAULT 0 AFTER view_count"),
]

ADMIN_COLUMN_MIGRATIONS = [
    ("totp_secret", "ALTER TABLE admins ADD COLUMN totp_secret VARCHAR(64) NULL AFTER password_hash"),
    ("totp_enabled", "ALTER TABLE admins ADD COLUMN totp_enabled TINYINT(1) NOT NULL DEFAULT 0 AFTER totp_secret"),
    ("failed_login_attempts", "ALTER TABLE admins ADD COLUMN failed_login_attempts INT NOT NULL DEFAULT 0 AFTER totp_enabled"),
    ("locked_until", "ALTER TABLE admins ADD COLUMN locked_until DATETIME NULL AFTER failed_login_attempts"),
]

REVIEW_COLUMN_MIGRATIONS = [
    ("reviewer_email", "ALTER TABLE app_reviews ADD COLUMN reviewer_email VARCHAR(150) NOT NULL DEFAULT '' AFTER author_name"),
    ("email_verified", "ALTER TABLE app_reviews ADD COLUMN email_verified TINYINT(1) NOT NULL DEFAULT 0 AFTER reviewer_email"),
    ("verification_token", "ALTER TABLE app_reviews ADD COLUMN verification_token VARCHAR(128) NULL AFTER email_verified"),
    ("helpful_count", "ALTER TABLE app_reviews ADD COLUMN helpful_count INT NOT NULL DEFAULT 0 AFTER review_text"),
]


def _get_existing_columns(db_name: str, table_name: str) -> set[str]:
    return {
        r["COLUMN_NAME"]
        for r in db.fetch_all(
            """
            SELECT COLUMN_NAME
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            """,
            (db_name, table_name),
        )
    }


def run_migrations() -> None:
    """Apply additive schema migrations safely on an existing MySQL database."""
    db_name = current_app.config["MYSQL_DATABASE"]

    db.ensure_schema(
        host=current_app.config["MYSQL_HOST"],
        port=current_app.config["MYSQL_PORT"],
        user=current_app.config["MYSQL_USER"],
        password=current_app.config["MYSQL_PASSWORD"],
    )

    for table_name, migrations in (
        ("applications", APP_COLUMN_MIGRATIONS),
        ("admins", ADMIN_COLUMN_MIGRATIONS),
        ("app_reviews", REVIEW_COLUMN_MIGRATIONS),
    ):
        existing_cols = _get_existing_columns(db_name, table_name)
        for col_name, alter_sql in migrations:
            if col_name not in existing_cols:
                db.execute_query(alter_sql)

    # Expand verification_status ENUM safely
    ver_col = db.fetch_one(
        """
        SELECT COLUMN_TYPE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'applications' AND COLUMN_NAME = 'verification_status'
        """,
        (db_name,),
    )
    if ver_col and "needs_review" not in (ver_col.get("COLUMN_TYPE") or ""):
        db.execute_query(
            """
            ALTER TABLE applications
            MODIFY COLUMN verification_status
            ENUM('verified', 'pending', 'needs_review', 'broken', 'unverified')
            NOT NULL DEFAULT 'pending'
            """
        )

    # Ensure unique review-per-email index exists when migrating existing app_reviews
    rev_idx = db.fetch_one(
        """
        SELECT INDEX_NAME
        FROM INFORMATION_SCHEMA.STATISTICS
        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'app_reviews' AND INDEX_NAME = 'uq_review_app_email'
        """,
        (db_name,),
    )
    if not rev_idx:
        # Backfill legacy blank emails uniquely before adding unique key if any rows exist
        db.execute_query(
            "UPDATE app_reviews SET reviewer_email = CONCAT('legacy-', review_id, '@invalid.local') WHERE reviewer_email = ''"
        )
        db.execute_query("ALTER TABLE app_reviews ADD UNIQUE KEY uq_review_app_email (app_id, reviewer_email)")

    # Seed default ad placement configurations if absent
    default_ads = [
        ("hero", "Hero Leaderboard Placement", current_app.config.get("ADSENSE_SLOT_HERO", ""), 1),
        ("infeed", "Homepage & Directory In-Feed Placement", current_app.config.get("ADSENSE_SLOT_INFEED", ""), 1),
        ("details", "Application Details Placement", current_app.config.get("ADSENSE_SLOT_DETAILS", ""), 1),
        ("footer", "Footer Banner Placement", current_app.config.get("ADSENSE_SLOT_FOOTER", ""), 1),
    ]
    for slot_key, label, slot_id, enabled in default_ads:
        existing = db.fetch_one("SELECT placement_id FROM ad_placements WHERE slot_key = %s", (slot_key,))
        if not existing:
            db.execute_insert(
                "INSERT INTO ad_placements (slot_key, label, ad_slot_id, enabled) VALUES (%s, %s, %s, %s)",
                (slot_key, label, slot_id or "", enabled),
            )

    # Seed empty/configurable Margin & Tax rule slots (never invent rates or percentages)
    default_margin_slots = [
        ("NSE", "Equity Delivery", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
        ("NSE", "Equity Intraday", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
        ("NSE", "Equity Futures", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
        ("NSE", "Options Selling", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
        ("BSE", "Equity Delivery", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
        ("MCX", "Commodity Futures", None, None, "Not yet configured in Admin — enter margin % manually or update in Admin."),
    ]
    for exchange, segment, margin_pct, max_lev, notes in default_margin_slots:
        existing_m = db.fetch_one(
            "SELECT rule_id FROM margin_rules WHERE exchange = %s AND segment = %s",
            (exchange, segment),
        )
        if not existing_m:
            db.execute_insert(
                """
                INSERT INTO margin_rules (exchange, segment, margin_pct, max_leverage, notes, is_active)
                VALUES (%s, %s, %s, %s, %s, 1)
                """,
                (exchange, segment, margin_pct, max_lev, notes),
            )

    default_tax_slots = [
        ("STCG", "Listed Equity / Equity-Oriented Mutual Funds (STT Paid)", 12, None, None,
         "Rate not yet configured — verify official Income Tax Act STCG rate and configure in Admin."),
        ("LTCG", "Listed Equity / Equity-Oriented Mutual Funds (STT Paid)", 12, None, None,
         "Rate not yet configured — verify official Income Tax Act LTCG rate & exemption and configure in Admin."),
    ]
    for tax_type, asset_class, months, rate_pct, exemption, notes in default_tax_slots:
        existing_t = db.fetch_one(
            "SELECT rule_id FROM tax_rules WHERE tax_type = %s AND asset_class = %s",
            (tax_type, asset_class),
        )
        if not existing_t:
            db.execute_insert(
                """
                INSERT INTO tax_rules (tax_type, asset_class, holding_period_months, rate_pct, annual_exemption, notes, is_active)
                VALUES (%s, %s, %s, %s, %s, %s, 1)
                """,
                (tax_type, asset_class, months, rate_pct, exemption, notes),
            )
