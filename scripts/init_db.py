"""
Initialize MySQL schema, run additive migrations safely, seed/backfill catalog, and create initial admin.
Usage:
    python scripts/init_db.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from database.db_connection import db
from database.migrations import run_migrations
from database.repository import create_admin_user, get_admin_by_username
from database.seed_data import APPLICATIONS_SEED, CATEGORIES_SEED
from utils.validators import slugify

FORBIDDEN_ADMIN_PASSWORDS = {
    "",
    "changemestrongpassword!123",
    "password",
    "admin",
    "admin123",
    "123456",
    "12345678",
    "qwerty",
}


def seed_database() -> None:
    app = create_app()
    with app.app_context():
        run_migrations()

        slug_to_cat_id: dict[str, int] = {}
        for cat in CATEGORIES_SEED:
            existing = db.fetch_one(
                "SELECT category_id FROM categories WHERE slug = %s",
                (cat["slug"],),
            )
            if existing:
                slug_to_cat_id[cat["slug"]] = existing["category_id"]
                db.execute_query(
                    "UPDATE categories SET category_icon = %s WHERE category_id = %s",
                    (cat["category_icon"], existing["category_id"]),
                )
            else:
                cid = db.execute_insert(
                    """
                    INSERT INTO categories (category_name, slug, category_description, category_icon)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (
                        cat["category_name"],
                        cat["slug"],
                        cat["category_description"],
                        cat["category_icon"],
                    ),
                )
                slug_to_cat_id[cat["slug"]] = cid

        # Demote legacy auto-seeded fake 'verified' rows that lack real admin verification
        db.execute_query(
            """
            UPDATE applications
            SET verification_status = 'pending',
                last_checked_at = NULL,
                verification_notes = 'Awaiting manual source & fee verification.'
            WHERE verification_notes = 'Official domain and store/download endpoints checked at seed time.'
            """
        )

        # Clear legacy fake 'Not verified' text strings so templates render muted 'Not yet verified'
        for col in ("brokerage_charges", "account_opening_charges", "amc_charges", "regulatory_info"):
            db.execute_query(
                f"UPDATE applications SET {col} = NULL WHERE {col} IN ('Not verified', 'Not verified (check official pricing page)', 'Independent verification required on official website')"
            )

        for item in APPLICATIONS_SEED:
            app_slug = slugify(item["app_name"])
            existing_app = db.fetch_one(
                "SELECT app_id FROM applications WHERE slug = %s",
                (app_slug,),
            )
            if existing_app:
                db.execute_query(
                    """
                    UPDATE applications
                    SET publisher = COALESCE(publisher, %s),
                        pricing_model = %s,
                        region = %s,
                        official_source_url = COALESCE(official_source_url, %s),
                        advantages = COALESCE(advantages, %s),
                        limitations = COALESCE(limitations, %s),
                        supported_markets = COALESCE(supported_markets, %s),
                        trading_segments = COALESCE(trading_segments, %s),
                        charting_features = COALESCE(charting_features, %s),
                        technical_indicators = COALESCE(technical_indicators, %s),
                        algo_support = %s,
                        api_available = %s,
                        api_docs_url = COALESCE(api_docs_url, %s),
                        is_broker = %s,
                        beginner_friendly = %s,
                        open_source = %s,
                        customer_support = COALESCE(customer_support, %s)
                    WHERE app_id = %s
                    """,
                    (
                        item.get("publisher"),
                        item.get("pricing_model", "Free"),
                        item.get("region", "Global"),
                        item.get("official_source_url"),
                        item.get("advantages"),
                        item.get("limitations"),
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
                        existing_app["app_id"],
                    ),
                )
                continue

            primary_cat_id = slug_to_cat_id[item["category_slug"]]
            with db.transaction() as (_conn, cursor):
                cursor.execute(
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
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s, %s
                    )
                    """,
                    (
                        item["app_name"],
                        app_slug,
                        primary_cat_id,
                        item["description"],
                        item["detailed_description"],
                        item["features"],
                        item.get("advantages"),
                        item.get("limitations"),
                        item["important_notice"],
                        item["logo"],
                        item["official_website"],
                        item.get("official_source_url"),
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
                        "pending",
                        None,
                        item.get("verification_notes"),
                        0,
                    ),
                )
                app_id = cursor.lastrowid

                for extra_slug in item.get("extra_categories", []):
                    extra_id = slug_to_cat_id.get(extra_slug)
                    if extra_id and extra_id != primary_cat_id:
                        cursor.execute(
                            "INSERT IGNORE INTO app_categories (app_id, category_id) VALUES (%s, %s)",
                            (app_id, extra_id),
                        )

                for platform, url in item["downloads"].items():
                    cursor.execute(
                        "INSERT INTO app_downloads (app_id, platform, download_url) VALUES (%s, %s, %s)",
                        (app_id, platform, url),
                    )

        admin_username = os.environ.get("ADMIN_USERNAME", "").strip()
        admin_email = os.environ.get("ADMIN_EMAIL", "").strip()
        admin_password = os.environ.get("ADMIN_PASSWORD", "").strip()

        if admin_username or admin_email or admin_password:
            if not (admin_username and admin_email and admin_password):
                raise ValueError("ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD must all be set together.")
            if admin_password.lower() in FORBIDDEN_ADMIN_PASSWORDS or len(admin_password) < 12:
                raise ValueError(
                    "Refusing to create admin: ADMIN_PASSWORD is a known placeholder or shorter than 12 characters."
                )
            if not get_admin_by_username(admin_username):
                create_admin_user(admin_username, admin_email, admin_password)
                print(f"Created initial admin account: {admin_username}")
        else:
            print(
                "Skipped admin creation: set ADMIN_USERNAME, ADMIN_EMAIL, and ADMIN_PASSWORD "
                "or run scripts/create_admin.py."
            )

        print("TradeApps Hub database migrated and seeded successfully.")


if __name__ == "__main__":
    seed_database()
