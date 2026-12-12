from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
import math
from typing import Any, Optional
from werkzeug.security import check_password_hash, generate_password_hash

from database.db_connection import db
from utils.cache import app_cache
from utils.validators import ALLOWED_PLATFORMS, ALLOWED_VERIFICATION_STATUSES, slugify

VERIFICATION_FRESH_DAYS = 90
ADMIN_LOCKOUT_THRESHOLD = 5
ADMIN_LOCKOUT_MINUTES = 15


def _parse_dt(value: Any) -> Optional[datetime]:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
    if isinstance(value, str):
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(value[:19], fmt).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
    return None


def _compute_ranking_score(app: dict[str, Any]) -> float:
    """
    Anti-gaming ranking score built from verification freshness, feature completeness,
    recency, and a bounded logarithmic click component.
    """
    status = app.get("display_verification_status") or app.get("verification_status")
    status_weights = {
        "verified": 40.0,
        "needs_review": 15.0,
        "needs_reverification": 12.0,
        "pending": 10.0,
        "unverified": 5.0,
        "broken": -30.0,
    }
    score = status_weights.get(status, 0.0)

    completeness_fields = (
        "detailed_description",
        "features",
        "advantages",
        "limitations",
        "publisher",
        "supported_markets",
        "official_source_url",
        "fee_source_url",
        "regulatory_source_url",
    )
    filled = sum(1 for f in completeness_fields if app.get(f))
    if app.get("downloads"):
        filled += 1
    score += filled * 3.0  # up to +30

    now = datetime.now(timezone.utc)
    ref_dt = _parse_dt(app.get("last_checked_at")) or _parse_dt(app.get("created_at"))
    if ref_dt:
        age_days = max(0, (now - ref_dt).days)
        score += max(0.0, 15.0 - (age_days / 12.0))

    clicks = max(0, int(app.get("click_count") or 0))
    score += min(15.0, math.log10(1 + clicks) * 5.0)
    return round(score, 2)


# ---------------------------------------------------------------------------
# Category queries
# ---------------------------------------------------------------------------

def get_all_categories_with_counts(
    platform: str = "",
    search: str = "",
    pricing_model: str = "",
    region: str = "",
    api_available: bool = False,
    algo_support: bool = False,
    broker_type: str = "",
    verified_only: bool = False,
    beginner_friendly: bool = False,
    open_source: bool = False,
) -> list[dict[str, Any]]:
    """Return all categories ordered by ID with distinct application counts, optionally filtered."""
    cache_key = (
        f"cats:{platform}:{search.strip().lower()}:{pricing_model}:{region}:"
        f"{int(api_available)}:{int(algo_support)}:{broker_type}:{int(verified_only)}:"
        f"{int(beginner_friendly)}:{int(open_source)}"
    )
    cached = app_cache.get(cache_key)
    if cached is not None:
        return cached

    where_clauses, params = _build_app_where_clauses(
        search=search,
        platform=platform,
        pricing_model=pricing_model,
        region=region,
        api_available=api_available,
        algo_support=algo_support,
        broker_type=broker_type,
        verified_only=verified_only,
        beginner_friendly=beginner_friendly,
        open_source=open_source,
        category_alias="c_prim",
    )

    query = f"""
        SELECT
            c.category_id,
            c.category_name,
            c.slug,
            c.category_description,
            c.category_icon,
            c.created_at,
            COUNT(DISTINCT matching.app_id) AS app_count
        FROM categories c
        LEFT JOIN (
            SELECT combined.app_id, combined.category_id
            FROM (
                SELECT app_id, category_id FROM applications
                UNION
                SELECT app_id, category_id FROM app_categories
            ) AS combined
            INNER JOIN applications a ON a.app_id = combined.app_id
            INNER JOIN categories c_prim ON c_prim.category_id = a.category_id
            WHERE {' AND '.join(where_clauses)}
        ) AS matching ON matching.category_id = c.category_id
        GROUP BY
            c.category_id,
            c.category_name,
            c.slug,
            c.category_description,
            c.category_icon,
            c.created_at
        ORDER BY c.category_id ASC
    """
    rows = db.fetch_all(query, tuple(params))
    app_cache.set(cache_key, rows, ttl_seconds=45)
    return rows


def get_category_by_slug(slug: str) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        "SELECT category_id, category_name, slug, category_description, category_icon, created_at FROM categories WHERE slug = %s",
        (slug,),
    )


def get_category_by_id(category_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        "SELECT category_id, category_name, slug, category_description, category_icon, created_at FROM categories WHERE category_id = %s",
        (category_id,),
    )


def create_category(name: str, description: str, icon: str) -> int:
    slug = _ensure_unique_slug("categories", slugify(name))
    cid = db.execute_insert(
        "INSERT INTO categories (category_name, slug, category_description, category_icon) VALUES (%s, %s, %s, %s)",
        (name.strip(), slug, description.strip(), icon.strip()),
    )
    app_cache.invalidate_prefix("cats:")
    return cid


def update_category(category_id: int, name: str, description: str, icon: str) -> int:
    slug = _ensure_unique_slug("categories", slugify(name), exclude_id=category_id, id_col="category_id")
    res = db.execute_query(
        "UPDATE categories SET category_name = %s, slug = %s, category_description = %s, category_icon = %s WHERE category_id = %s",
        (name.strip(), slug, description.strip(), icon.strip(), category_id),
    )
    app_cache.invalidate_prefix("cats:")
    return res


def delete_category(category_id: int) -> int:
    res = db.execute_query("DELETE FROM categories WHERE category_id = %s", (category_id,))
    app_cache.invalidate_prefix("cats:")
    return res


# ---------------------------------------------------------------------------
# Application queries, typo-tolerant search & pagination
# ---------------------------------------------------------------------------

def _build_app_where_clauses(
    search: str = "",
    category_slug: str = "",
    platform: str = "",
    pricing_model: str = "",
    region: str = "",
    api_available: bool = False,
    algo_support: bool = False,
    broker_type: str = "",
    verified_only: bool = False,
    beginner_friendly: bool = False,
    open_source: bool = False,
    featured_only: bool = False,
    category_alias: str = "c",
) -> tuple[list[str], list[Any]]:
    where_clauses = ["1=1"]
    params: list[Any] = []

    if search and search.strip():
        term = f"%{search.strip()}%"
        where_clauses.append(
            f"""(
                a.app_name LIKE %s
                OR a.description LIKE %s
                OR COALESCE(a.features, '') LIKE %s
                OR COALESCE(a.publisher, '') LIKE %s
                OR COALESCE(a.pricing_model, '') LIKE %s
                OR COALESCE(a.supported_markets, '') LIKE %s
                OR COALESCE(a.trading_segments, '') LIKE %s
                OR {category_alias}.category_name LIKE %s
                OR EXISTS (
                    SELECT 1 FROM app_downloads d_search
                    WHERE d_search.app_id = a.app_id AND d_search.platform LIKE %s
                )
            )"""
        )
        params.extend([term] * 9)

    if category_slug and category_slug.strip():
        where_clauses.append(
            f"""(
                {category_alias}.slug = %s
                OR EXISTS (
                    SELECT 1
                    FROM app_categories ac_f
                    INNER JOIN categories c_f ON c_f.category_id = ac_f.category_id
                    WHERE ac_f.app_id = a.app_id AND c_f.slug = %s
                )
            )"""
        )
        params.extend([category_slug.strip(), category_slug.strip()])

    if platform and platform.strip() in ALLOWED_PLATFORMS:
        where_clauses.append(
            """EXISTS (
                SELECT 1 FROM app_downloads d_plat
                WHERE d_plat.app_id = a.app_id AND d_plat.platform = %s
            )"""
        )
        params.append(platform.strip())

    if pricing_model and pricing_model.strip():
        if pricing_model.strip().lower() == "paid":
            where_clauses.append("a.pricing_model IN ('Subscription', 'Full-Service Broker')")
        else:
            where_clauses.append("a.pricing_model = %s")
            params.append(pricing_model.strip())

    if region and region.strip():
        where_clauses.append("a.region = %s")
        params.append(region.strip())

    if api_available:
        where_clauses.append("a.api_available = 1")
    if algo_support:
        where_clauses.append("a.algo_support = 1")
    if broker_type == "broker":
        where_clauses.append("a.is_broker = 1")
    elif broker_type == "non_broker":
        where_clauses.append("a.is_broker = 0")
    if verified_only:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=VERIFICATION_FRESH_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
        where_clauses.append("a.verification_status = 'verified' AND a.last_checked_at IS NOT NULL AND a.last_checked_at >= %s")
        params.append(cutoff)
    if beginner_friendly:
        where_clauses.append("a.beginner_friendly = 1")
    if open_source:
        where_clauses.append("a.open_source = 1")
    if featured_only:
        where_clauses.append("a.featured = 1")

    return where_clauses, params


def _attach_platforms_and_downloads(apps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Attach sorted platform list, downloads, extra categories, verification freshness, and ranking score."""
    if not apps:
        return apps

    app_ids = [app["app_id"] for app in apps]
    placeholders = ", ".join(["%s"] * len(app_ids))

    downloads_query = f"""
        SELECT download_id, app_id, platform, download_url, updated_at
        FROM app_downloads
        WHERE app_id IN ({placeholders})
        ORDER BY FIELD(platform, 'Android', 'iOS', 'Windows', 'macOS', 'Web')
    """
    downloads_rows = db.fetch_all(downloads_query, tuple(app_ids))

    downloads_by_app: dict[int, list[dict[str, Any]]] = {aid: [] for aid in app_ids}
    for row in downloads_rows:
        downloads_by_app[row["app_id"]].append(row)

    cats_query = f"""
        SELECT ac.app_id, c.category_id, c.category_name, c.slug
        FROM app_categories ac
        INNER JOIN categories c ON c.category_id = ac.category_id
        WHERE ac.app_id IN ({placeholders})
        ORDER BY c.category_name ASC
    """
    extra_cats_rows = db.fetch_all(cats_query, tuple(app_ids))
    extra_cats_by_app: dict[int, list[dict[str, Any]]] = {aid: [] for aid in app_ids}
    for row in extra_cats_rows:
        extra_cats_by_app[row["app_id"]].append(row)

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=VERIFICATION_FRESH_DAYS)

    for app in apps:
        aid = app["app_id"]
        app_downloads = downloads_by_app.get(aid, [])
        app["downloads"] = app_downloads
        app["platforms"] = [d["platform"] for d in app_downloads]
        app["primary_download_url"] = app_downloads[0]["download_url"] if app_downloads else app["official_website"]
        app["extra_categories"] = extra_cats_by_app.get(aid, [])

        checked_dt = _parse_dt(app.get("last_checked_at"))
        is_fresh = (
            app.get("verification_status") == "verified"
            and checked_dt is not None
            and checked_dt >= cutoff
        )
        app["is_verified_fresh"] = is_fresh
        app["last_verified_date"] = checked_dt.strftime("%Y-%m-%d") if checked_dt else None
        if app.get("verification_status") == "verified" and not is_fresh:
            app["display_verification_status"] = "needs_reverification"
        else:
            app["display_verification_status"] = app.get("verification_status") or "pending"

        app["ranking_score"] = _compute_ranking_score(app)
    return apps


_APP_SELECT_FIELDS = """
    a.app_id,
    a.app_name,
    a.slug,
    a.category_id,
    c.category_name,
    c.slug AS category_slug,
    c.category_icon,
    a.description,
    a.detailed_description,
    a.features,
    a.advantages,
    a.limitations,
    a.important_notice,
    a.logo,
    a.official_website,
    a.official_source_url,
    a.fee_source_url,
    a.regulatory_source_url,
    a.publisher,
    a.pricing_model,
    a.region,
    a.brokerage_charges,
    a.account_opening_charges,
    a.amc_charges,
    a.supported_markets,
    a.trading_segments,
    a.charting_features,
    a.technical_indicators,
    a.algo_support,
    a.api_available,
    a.api_docs_url,
    a.is_broker,
    a.beginner_friendly,
    a.open_source,
    a.customer_support,
    a.regulatory_info,
    a.featured,
    a.verification_status,
    a.last_checked_at,
    a.verification_expiry,
    a.verification_notes,
    a.popularity_score,
    a.view_count,
    a.click_count,
    a.created_at,
    a.updated_at
"""


def _fuzzy_score(query: str, app: dict[str, Any]) -> float:
    q = query.strip().lower()
    if not q:
        return 0.0
    name = (app.get("app_name") or "").lower()
    category = (app.get("category_name") or "").lower()
    publisher = (app.get("publisher") or "").lower()
    best = SequenceMatcher(None, q, name).ratio()
    for token in (name.split() + category.split() + publisher.split()):
        best = max(best, SequenceMatcher(None, q, token).ratio())
    return best


def get_applications(
    search: str = "",
    category_slug: str = "",
    platform: str = "",
    pricing_model: str = "",
    region: str = "",
    api_available: bool = False,
    algo_support: bool = False,
    broker_type: str = "",
    verified_only: bool = False,
    beginner_friendly: bool = False,
    open_source: bool = False,
    sort: str = "popular",
    featured_only: bool = False,
    limit: Optional[int] = None,
    fuzzy: bool = True,
) -> list[dict[str, Any]]:
    """Filter, search (with typo tolerance), and sort applications safely."""
    where_clauses, params = _build_app_where_clauses(
        search=search,
        category_slug=category_slug,
        platform=platform,
        pricing_model=pricing_model,
        region=region,
        api_available=api_available,
        algo_support=algo_support,
        broker_type=broker_type,
        verified_only=verified_only,
        beginner_friendly=beginner_friendly,
        open_source=open_source,
        featured_only=featured_only,
        category_alias="c",
    )

    order_map = {
        "alphabetical": "a.app_name ASC",
        "recent": "a.created_at DESC, a.app_id DESC",
        "popular": "a.featured DESC, a.app_name ASC",
    }
    order_sql = order_map.get(sort, order_map["popular"])

    query = f"""
        SELECT {_APP_SELECT_FIELDS}
        FROM applications a
        INNER JOIN categories c ON c.category_id = a.category_id
        WHERE {' AND '.join(where_clauses)}
        ORDER BY {order_sql}
    """
    rows = db.fetch_all(query, tuple(params))

    q_clean = (search or "").strip().lower()
    if q_clean in ("api", "rest api", "websocket") and not api_available:
        api_rows = get_applications(
            category_slug=category_slug,
            platform=platform,
            pricing_model=pricing_model,
            region=region,
            api_available=True,
            algo_support=algo_support,
            broker_type=broker_type,
            verified_only=verified_only,
            beginner_friendly=beginner_friendly,
            open_source=open_source,
            sort=sort,
            featured_only=featured_only,
            fuzzy=False,
        )
        seen_ids = {r["app_id"] for r in rows}
        for ar in api_rows:
            if ar["app_id"] not in seen_ids:
                rows.append(ar)
                seen_ids.add(ar["app_id"])

    if fuzzy and q_clean and len(q_clean) >= 3 and len(rows) == 0:
        candidates = get_applications(
            search="",
            category_slug=category_slug,
            platform=platform,
            pricing_model=pricing_model,
            region=region,
            api_available=api_available,
            algo_support=algo_support,
            broker_type=broker_type,
            verified_only=verified_only,
            beginner_friendly=beginner_friendly,
            open_source=open_source,
            sort=sort,
            featured_only=featured_only,
            fuzzy=False,
        )
        scored = [(_fuzzy_score(q_clean, item), item) for item in candidates]
        matched = [item for sc, item in sorted(scored, key=lambda x: x[0], reverse=True) if sc >= 0.62]
        if limit is not None and int(limit) > 0:
            matched = matched[: int(limit)]
        return matched

    enriched = _attach_platforms_and_downloads(rows)
    if sort == "popular":
        enriched.sort(
            key=lambda a: (a["ranking_score"], 1 if a.get("featured") else 0, a["app_name"]),
            reverse=True,
        )
        # Keep tie alphabetical ascending
        enriched.sort(
            key=lambda a: (-a["ranking_score"], -(1 if a.get("featured") else 0), a["app_name"].lower()),
        )

    if limit is not None and int(limit) > 0:
        enriched = enriched[: int(limit)]
    return enriched


def paginate_items(items: list[dict[str, Any]], page: int = 1, per_page: int = 12) -> dict[str, Any]:
    """Slice a result set cleanly with bounded page numbers."""
    total = len(items)
    per_page = max(1, min(48, int(per_page)))
    total_pages = max(1, (total + per_page - 1) // per_page)
    page = max(1, min(total_pages, int(page)))
    start = (page - 1) * per_page
    return {
        "items": items[start : start + per_page],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def get_application_by_slug(slug: str) -> Optional[dict[str, Any]]:
    row = db.fetch_one(
        f"""
        SELECT {_APP_SELECT_FIELDS}
        FROM applications a
        INNER JOIN categories c ON c.category_id = a.category_id
        WHERE a.slug = %s
        """,
        (slug,),
    )
    if not row:
        return None
    return _attach_platforms_and_downloads([row])[0]


def get_application_by_id(app_id: int) -> Optional[dict[str, Any]]:
    row = db.fetch_one(
        f"""
        SELECT {_APP_SELECT_FIELDS}
        FROM applications a
        INNER JOIN categories c ON c.category_id = a.category_id
        WHERE a.app_id = %s
        """,
        (app_id,),
    )
    if not row:
        return None
    return _attach_platforms_and_downloads([row])[0]


def get_related_applications(app_id: int, category_id: int, limit: int = 4) -> list[dict[str, Any]]:
    rows = db.fetch_all(
        f"""
        SELECT {_APP_SELECT_FIELDS}
        FROM applications a
        INNER JOIN categories c ON c.category_id = a.category_id
        WHERE a.app_id != %s
          AND (
              a.category_id = %s
              OR EXISTS (
                  SELECT 1 FROM app_categories ac
                  WHERE ac.app_id = a.app_id AND ac.category_id = %s
              )
          )
        ORDER BY a.featured DESC, a.app_name ASC
        LIMIT %s
        """,
        (app_id, category_id, category_id, limit),
    )
    return _attach_platforms_and_downloads(rows)


def increment_app_view(app_id: int) -> None:
    db.execute_query(
        "UPDATE applications SET view_count = view_count + 1 WHERE app_id = %s",
        (app_id,),
    )


def increment_app_click(app_id: int) -> None:
    db.execute_query(
        "UPDATE applications SET click_count = click_count + 1 WHERE app_id = %s",
        (app_id,),
    )


def get_applications_by_ids(app_ids: list[int]) -> list[dict[str, Any]]:
    if not app_ids:
        return []
    clean_ids = [int(i) for i in app_ids if str(i).isdigit()]
    if not clean_ids:
        return []
    placeholders = ", ".join(["%s"] * len(clean_ids))
    rows = db.fetch_all(
        f"""
        SELECT {_APP_SELECT_FIELDS}
        FROM applications a
        INNER JOIN categories c ON c.category_id = a.category_id
        WHERE a.app_id IN ({placeholders})
        ORDER BY a.app_name ASC
        """,
        tuple(clean_ids),
    )
    apps = _attach_platforms_and_downloads(rows)
    order_map = {aid: idx for idx, aid in enumerate(clean_ids)}
    apps.sort(key=lambda a: order_map.get(a["app_id"], 999))
    return apps


def create_application(
    app_name: str,
    category_id: int,
    description: str,
    detailed_description: str,
    features: str,
    important_notice: str,
    logo: str,
    official_website: str,
    featured: bool,
    verification_status: str,
    downloads: dict[str, str],
    extra_category_ids: Optional[list[int]] = None,
    publisher: str = "",
    pricing_model: str = "Free",
    region: str = "Global",
    advantages: str = "",
    limitations: str = "",
    official_source_url: str = "",
    fee_source_url: str = "",
    regulatory_source_url: str = "",
    brokerage_charges: str = "",
    account_opening_charges: str = "",
    amc_charges: str = "",
    supported_markets: str = "",
    trading_segments: str = "",
    charting_features: str = "",
    technical_indicators: str = "",
    algo_support: bool = False,
    api_available: bool = False,
    api_docs_url: str = "",
    is_broker: bool = False,
    beginner_friendly: bool = False,
    open_source: bool = False,
    customer_support: str = "",
    regulatory_info: str = "",
    verification_expiry: str = "",
    verification_notes: str = "",
    last_checked_at: Optional[str] = None,
) -> int:
    slug = _ensure_unique_slug("applications", slugify(app_name))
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
                featured, verification_status, last_checked_at, verification_expiry, verification_notes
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
                app_name.strip(),
                slug,
                category_id,
                description.strip(),
                detailed_description.strip() or None,
                features.strip() or None,
                advantages.strip() or None,
                limitations.strip() or None,
                important_notice.strip() or None,
                logo,
                official_website.strip(),
                official_source_url.strip() or official_website.strip(),
                fee_source_url.strip() or None,
                regulatory_source_url.strip() or None,
                publisher.strip() or None,
                (pricing_model or "Free").strip(),
                (region or "Global").strip(),
                brokerage_charges.strip() or None,
                account_opening_charges.strip() or None,
                amc_charges.strip() or None,
                supported_markets.strip() or None,
                trading_segments.strip() or None,
                charting_features.strip() or None,
                technical_indicators.strip() or None,
                1 if algo_support else 0,
                1 if api_available else 0,
                api_docs_url.strip() or None,
                1 if is_broker else 0,
                1 if beginner_friendly else 0,
                1 if open_source else 0,
                customer_support.strip() or None,
                regulatory_info.strip() or None,
                1 if featured else 0,
                verification_status,
                last_checked_at,
                verification_expiry.strip() or None,
                verification_notes.strip() or None,
            ),
        )
        app_id = cursor.lastrowid

        for platform, url in downloads.items():
            if platform in ALLOWED_PLATFORMS and url and url.strip():
                cursor.execute(
                    "INSERT INTO app_downloads (app_id, platform, download_url) VALUES (%s, %s, %s)",
                    (app_id, platform, url.strip()),
                )

        if extra_category_ids:
            for cid in set(extra_category_ids):
                if int(cid) != int(category_id):
                    cursor.execute(
                        "INSERT IGNORE INTO app_categories (app_id, category_id) VALUES (%s, %s)",
                        (app_id, int(cid)),
                    )
    app_cache.invalidate_prefix("cats:")
    return app_id


def update_application(
    app_id: int,
    app_name: str,
    category_id: int,
    description: str,
    detailed_description: str,
    features: str,
    important_notice: str,
    logo: str,
    official_website: str,
    featured: bool,
    verification_status: str,
    downloads: dict[str, str],
    extra_category_ids: Optional[list[int]] = None,
    publisher: str = "",
    pricing_model: str = "Free",
    region: str = "Global",
    advantages: str = "",
    limitations: str = "",
    official_source_url: str = "",
    fee_source_url: str = "",
    regulatory_source_url: str = "",
    brokerage_charges: str = "",
    account_opening_charges: str = "",
    amc_charges: str = "",
    supported_markets: str = "",
    trading_segments: str = "",
    charting_features: str = "",
    technical_indicators: str = "",
    algo_support: bool = False,
    api_available: bool = False,
    api_docs_url: str = "",
    is_broker: bool = False,
    beginner_friendly: bool = False,
    open_source: bool = False,
    customer_support: str = "",
    regulatory_info: str = "",
    verification_expiry: str = "",
    verification_notes: str = "",
    last_checked_at: Optional[str] = None,
) -> None:
    slug = _ensure_unique_slug("applications", slugify(app_name), exclude_id=app_id, id_col="app_id")
    with db.transaction() as (_conn, cursor):
        cursor.execute(
            """
            UPDATE applications
            SET app_name = %s,
                slug = %s,
                category_id = %s,
                description = %s,
                detailed_description = %s,
                features = %s,
                advantages = %s,
                limitations = %s,
                important_notice = %s,
                logo = %s,
                official_website = %s,
                official_source_url = %s,
                fee_source_url = %s,
                regulatory_source_url = %s,
                publisher = %s,
                pricing_model = %s,
                region = %s,
                brokerage_charges = %s,
                account_opening_charges = %s,
                amc_charges = %s,
                supported_markets = %s,
                trading_segments = %s,
                charting_features = %s,
                technical_indicators = %s,
                algo_support = %s,
                api_available = %s,
                api_docs_url = %s,
                is_broker = %s,
                beginner_friendly = %s,
                open_source = %s,
                customer_support = %s,
                regulatory_info = %s,
                featured = %s,
                verification_status = %s,
                last_checked_at = COALESCE(%s, last_checked_at),
                verification_expiry = %s,
                verification_notes = %s
            WHERE app_id = %s
            """,
            (
                app_name.strip(),
                slug,
                category_id,
                description.strip(),
                detailed_description.strip() or None,
                features.strip() or None,
                advantages.strip() or None,
                limitations.strip() or None,
                important_notice.strip() or None,
                logo,
                official_website.strip(),
                official_source_url.strip() or official_website.strip(),
                fee_source_url.strip() or None,
                regulatory_source_url.strip() or None,
                publisher.strip() or None,
                (pricing_model or "Free").strip(),
                (region or "Global").strip(),
                brokerage_charges.strip() or None,
                account_opening_charges.strip() or None,
                amc_charges.strip() or None,
                supported_markets.strip() or None,
                trading_segments.strip() or None,
                charting_features.strip() or None,
                technical_indicators.strip() or None,
                1 if algo_support else 0,
                1 if api_available else 0,
                api_docs_url.strip() or None,
                1 if is_broker else 0,
                1 if beginner_friendly else 0,
                1 if open_source else 0,
                customer_support.strip() or None,
                regulatory_info.strip() or None,
                1 if featured else 0,
                verification_status,
                last_checked_at,
                verification_expiry.strip() or None,
                verification_notes.strip() or None,
                app_id,
            ),
        )

        cursor.execute("DELETE FROM app_downloads WHERE app_id = %s", (app_id,))
        for platform, url in downloads.items():
            if platform in ALLOWED_PLATFORMS and url and url.strip():
                cursor.execute(
                    "INSERT INTO app_downloads (app_id, platform, download_url) VALUES (%s, %s, %s)",
                    (app_id, platform, url.strip()),
                )

        cursor.execute("DELETE FROM app_categories WHERE app_id = %s", (app_id,))
        if extra_category_ids:
            for cid in set(extra_category_ids):
                if int(cid) != int(category_id):
                    cursor.execute(
                        "INSERT IGNORE INTO app_categories (app_id, category_id) VALUES (%s, %s)",
                        (app_id, int(cid)),
                    )
    app_cache.invalidate_prefix("cats:")


def delete_application(app_id: int) -> int:
    res = db.execute_query("DELETE FROM applications WHERE app_id = %s", (app_id,))
    app_cache.invalidate_prefix("cats:")
    return res


def set_application_featured(app_id: int, featured: bool) -> int:
    return db.execute_query(
        "UPDATE applications SET featured = %s WHERE app_id = %s",
        (1 if featured else 0, app_id),
    )


def update_application_verification(
    app_id: int,
    status: str,
    last_checked_at: Optional[str] = None,
    verification_notes: Optional[str] = None,
    verification_expiry: Optional[str] = None,
) -> int:
    if status not in ALLOWED_VERIFICATION_STATUSES:
        status = "pending"
    return db.execute_query(
        """
        UPDATE applications
        SET verification_status = %s,
            last_checked_at = COALESCE(%s, last_checked_at),
            verification_notes = COALESCE(%s, verification_notes),
            verification_expiry = COALESCE(%s, verification_expiry)
        WHERE app_id = %s
        """,
        (status, last_checked_at, verification_notes, verification_expiry, app_id),
    )


# ---------------------------------------------------------------------------
# Search Analytics, Suggestions, Reports, Reviews, Ad Placements, Logs
# ---------------------------------------------------------------------------

def record_search_query(query_text: str) -> None:
    cleaned = (query_text or "").strip()[:120]
    if len(cleaned) < 2:
        return
    db.execute_query(
        """
        INSERT INTO search_queries (query_text, search_count, last_searched_at)
        VALUES (%s, 1, NOW())
        ON DUPLICATE KEY UPDATE search_count = search_count + 1, last_searched_at = NOW()
        """,
        (cleaned.lower(),),
    )


def get_popular_searches(limit: int = 8) -> list[dict[str, Any]]:
    return db.fetch_all(
        "SELECT query_text, search_count FROM search_queries ORDER BY search_count DESC, last_searched_at DESC LIMIT %s",
        (limit,),
    )


def create_broken_link_report(
    app_id: int,
    reported_url: str,
    issue_type: str,
    details: str,
    reporter_email: str = "",
) -> int:
    return db.execute_insert(
        """
        INSERT INTO broken_link_reports (app_id, reported_url, issue_type, details, reporter_email)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (app_id, reported_url.strip() or None, issue_type.strip(), details.strip(), reporter_email.strip() or None),
    )


def get_broken_link_reports(status: str = "") -> list[dict[str, Any]]:
    where = "WHERE r.status = %s" if status else ""
    params = (status,) if status else ()
    return db.fetch_all(
        f"""
        SELECT r.*, a.app_name, a.slug AS app_slug
        FROM broken_link_reports r
        INNER JOIN applications a ON a.app_id = r.app_id
        {where}
        ORDER BY r.created_at DESC
        """,
        params,
    )


def update_broken_link_report_status(report_id: int, status: str, admin_note: str = "") -> int:
    return db.execute_query(
        "UPDATE broken_link_reports SET status = %s, admin_note = %s WHERE report_id = %s",
        (status, admin_note.strip() or None, report_id),
    )


def create_app_suggestion(
    app_name: str,
    category_name: str,
    official_website: str,
    platforms: str,
    description: str,
    submitter_email: str = "",
) -> int:
    return db.execute_insert(
        """
        INSERT INTO app_suggestions (app_name, category_name, official_website, platforms, description, submitter_email)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            app_name.strip(),
            category_name.strip(),
            official_website.strip(),
            platforms.strip() or None,
            description.strip(),
            submitter_email.strip() or None,
        ),
    )


def get_app_suggestions(status: str = "") -> list[dict[str, Any]]:
    where = "WHERE status = %s" if status else ""
    params = (status,) if status else ()
    return db.fetch_all(f"SELECT * FROM app_suggestions {where} ORDER BY created_at DESC", params)


def get_app_suggestion_by_id(suggestion_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one("SELECT * FROM app_suggestions WHERE suggestion_id = %s", (suggestion_id,))


def update_app_suggestion_status(suggestion_id: int, status: str, admin_note: str = "") -> int:
    return db.execute_query(
        "UPDATE app_suggestions SET status = %s, admin_note = %s WHERE suggestion_id = %s",
        (status, admin_note.strip() or None, suggestion_id),
    )


def has_existing_review_for_email(app_id: int, reviewer_email: str) -> bool:
    row = db.fetch_one(
        "SELECT review_id FROM app_reviews WHERE app_id = %s AND reviewer_email = %s",
        (app_id, reviewer_email.strip().lower()),
    )
    return row is not None


def create_app_review(
    app_id: int,
    author_name: str,
    reviewer_email: str,
    rating: int,
    title: str,
    review_text: str,
    verification_token: str,
) -> int:
    rating = max(1, min(5, int(rating)))
    return db.execute_insert(
        """
        INSERT INTO app_reviews (
            app_id, author_name, reviewer_email, email_verified, verification_token,
            rating, title, review_text, status
        ) VALUES (%s, %s, %s, 0, %s, %s, %s, %s, 'pending')
        """,
        (
            app_id,
            author_name.strip(),
            reviewer_email.strip().lower(),
            verification_token,
            rating,
            title.strip(),
            review_text.strip(),
        ),
    )


def verify_review_by_token(token: str) -> Optional[dict[str, Any]]:
    if not token:
        return None
    row = db.fetch_one(
        """
        SELECT r.review_id, r.app_id, a.slug AS app_slug, a.app_name
        FROM app_reviews r
        INNER JOIN applications a ON a.app_id = r.app_id
        WHERE r.verification_token = %s
        """,
        (token.strip(),),
    )
    if not row:
        return None
    db.execute_query(
        "UPDATE app_reviews SET email_verified = 1, verification_token = NULL WHERE review_id = %s",
        (row["review_id"],),
    )
    return row


def get_approved_reviews_for_app(app_id: int) -> list[dict[str, Any]]:
    return db.fetch_all(
        """
        SELECT review_id, app_id, author_name, rating, title, review_text, helpful_count, created_at
        FROM app_reviews
        WHERE app_id = %s AND status = 'approved' AND email_verified = 1
        ORDER BY helpful_count DESC, created_at DESC
        """,
        (app_id,),
    )


def get_review_rating_breakdown(reviews: list[dict[str, Any]]) -> dict[str, Any]:
    counts = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    total = len(reviews)
    for r in reviews:
        val = int(r.get("rating") or 0)
        if val in counts:
            counts[val] += 1
    avg = round(sum(k * v for k, v in counts.items()) / total, 1) if total else 0.0
    percentages = {k: round((v / total) * 100) if total else 0 for k, v in counts.items()}
    return {"total": total, "average": avg, "counts": counts, "percentages": percentages}


def add_review_helpful_vote(review_id: int, voter_hash: str) -> tuple[bool, Optional[str]]:
    """Record one helpful vote per voter_hash per review. Returns (added, app_slug)."""
    row = db.fetch_one(
        """
        SELECT r.review_id, a.slug AS app_slug
        FROM app_reviews r
        INNER JOIN applications a ON a.app_id = r.app_id
        WHERE r.review_id = %s AND r.status = 'approved' AND r.email_verified = 1
        """,
        (review_id,),
    )
    if not row:
        return False, None

    existing = db.fetch_one(
        "SELECT vote_id FROM review_helpful_votes WHERE review_id = %s AND voter_hash = %s",
        (review_id, voter_hash),
    )
    if existing:
        return False, row["app_slug"]

    with db.transaction() as (_conn, cursor):
        cursor.execute(
            "INSERT INTO review_helpful_votes (review_id, voter_hash) VALUES (%s, %s)",
            (review_id, voter_hash),
        )
        cursor.execute(
            "UPDATE app_reviews SET helpful_count = helpful_count + 1 WHERE review_id = %s",
            (review_id,),
        )
    return True, row["app_slug"]


def get_all_reviews(status: str = "") -> list[dict[str, Any]]:
    where = "WHERE r.status = %s" if status else ""
    params = (status,) if status else ()
    return db.fetch_all(
        f"""
        SELECT r.*, a.app_name, a.slug AS app_slug
        FROM app_reviews r
        INNER JOIN applications a ON a.app_id = r.app_id
        {where}
        ORDER BY r.created_at DESC
        """,
        params,
    )


def update_review_status(review_id: int, status: str) -> int:
    return db.execute_query("UPDATE app_reviews SET status = %s WHERE review_id = %s", (status, review_id))


def delete_review(review_id: int) -> int:
    return db.execute_query("DELETE FROM app_reviews WHERE review_id = %s", (review_id,))


def get_ad_placements() -> dict[str, dict[str, Any]]:
    cached = app_cache.get("ads:all")
    if cached is not None:
        return cached
    rows = db.fetch_all("SELECT placement_id, slot_key, label, ad_slot_id, enabled, updated_at FROM ad_placements ORDER BY placement_id ASC")
    mapping = {r["slot_key"]: r for r in rows}
    app_cache.set("ads:all", mapping, ttl_seconds=60)
    return mapping


def update_ad_placement(slot_key: str, ad_slot_id: str, enabled: bool) -> int:
    res = db.execute_query(
        "UPDATE ad_placements SET ad_slot_id = %s, enabled = %s WHERE slot_key = %s",
        (ad_slot_id.strip(), 1 if enabled else 0, slot_key),
    )
    app_cache.invalidate_prefix("ads:")
    return res


def log_admin_action(
    admin_id: Optional[int],
    admin_username: str,
    action: str,
    target_type: str = "",
    target_id: Optional[int] = None,
    details: str = "",
    ip_address: str = "",
) -> None:
    db.execute_insert(
        """
        INSERT INTO admin_activity_logs (admin_id, admin_username, action, target_type, target_id, details, ip_address)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            admin_id,
            admin_username,
            action,
            target_type or None,
            target_id,
            details[:500] if details else None,
            ip_address[:64] if ip_address else None,
        ),
    )


def get_admin_activity_logs(limit: int = 50) -> list[dict[str, Any]]:
    return db.fetch_all(
        "SELECT * FROM admin_activity_logs ORDER BY created_at DESC LIMIT %s",
        (limit,),
    )


# ---------------------------------------------------------------------------
# Admin Auth, Lockout & TOTP 2FA queries
# ---------------------------------------------------------------------------

def get_admin_by_username(username: str) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        """
        SELECT admin_id, username, email, password_hash, totp_secret, totp_enabled,
               failed_login_attempts, locked_until, created_at
        FROM admins
        WHERE username = %s
        """,
        (username.strip(),),
    )


def get_admin_by_id(admin_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        """
        SELECT admin_id, username, email, totp_secret, totp_enabled,
               failed_login_attempts, locked_until, created_at
        FROM admins
        WHERE admin_id = %s
        """,
        (admin_id,),
    )


def is_admin_locked(admin: dict[str, Any]) -> bool:
    locked_dt = _parse_dt(admin.get("locked_until"))
    if locked_dt is None:
        return False
    return locked_dt > datetime.now(timezone.utc)


def record_admin_login_failure(admin_id: int) -> tuple[int, bool]:
    """Increment failed login counter and lock account for 15 minutes after 5 failures."""
    admin = get_admin_by_id(admin_id)
    if not admin:
        return 0, False
    attempts = int(admin.get("failed_login_attempts") or 0) + 1
    locked = attempts >= ADMIN_LOCKOUT_THRESHOLD
    locked_until = (
        (datetime.now(timezone.utc) + timedelta(minutes=ADMIN_LOCKOUT_MINUTES)).strftime("%Y-%m-%d %H:%M:%S")
        if locked
        else None
    )
    db.execute_query(
        "UPDATE admins SET failed_login_attempts = %s, locked_until = %s WHERE admin_id = %s",
        (attempts, locked_until, admin_id),
    )
    return attempts, locked


def reset_admin_login_failures(admin_id: int) -> None:
    db.execute_query(
        "UPDATE admins SET failed_login_attempts = 0, locked_until = NULL WHERE admin_id = %s",
        (admin_id,),
    )


def update_admin_totp(admin_id: int, totp_secret: Optional[str], enabled: bool) -> None:
    db.execute_query(
        "UPDATE admins SET totp_secret = %s, totp_enabled = %s WHERE admin_id = %s",
        (totp_secret, 1 if enabled else 0, admin_id),
    )


def verify_admin_credentials(username: str, password: str) -> Optional[dict[str, Any]]:
    admin = get_admin_by_username(username)
    if not admin:
        return None
    if check_password_hash(admin["password_hash"], password):
        return admin
    return None


def create_admin_user(username: str, email: str, password: str) -> int:
    pw_hash = generate_password_hash(password)
    return db.execute_insert(
        "INSERT INTO admins (username, email, password_hash) VALUES (%s, %s, %s)",
        (username.strip(), email.strip(), pw_hash),
    )


def get_dashboard_stats() -> dict[str, Any]:
    cutoff = (datetime.now(timezone.utc) - timedelta(days=VERIFICATION_FRESH_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
    return db.fetch_one(
        """
        SELECT
            (SELECT COUNT(*) FROM applications) AS total_apps,
            (SELECT COUNT(*) FROM categories) AS total_categories,
            (SELECT COUNT(*) FROM applications WHERE featured = 1) AS featured_apps,
            (SELECT COUNT(*) FROM applications WHERE verification_status = 'verified' AND last_checked_at IS NOT NULL AND last_checked_at >= %s) AS verified_apps,
            (SELECT COUNT(*) FROM applications WHERE verification_status IN ('pending', 'needs_review', 'broken') OR (verification_status = 'verified' AND (last_checked_at IS NULL OR last_checked_at < %s))) AS attention_apps,
            (SELECT COALESCE(SUM(view_count), 0) FROM applications) AS total_views,
            (SELECT COALESCE(SUM(click_count), 0) FROM applications) AS total_clicks,
            (SELECT COUNT(*) FROM broken_link_reports WHERE status = 'open') AS open_reports,
            (SELECT COUNT(*) FROM app_suggestions WHERE status = 'pending') AS pending_suggestions,
            (SELECT COUNT(*) FROM app_reviews WHERE status = 'pending' AND email_verified = 1) AS pending_reviews,
            (SELECT COUNT(*) FROM app_downloads) AS total_downloads
        """,
        (cutoff, cutoff),
    ) or {}


def save_contact_message(name: str, email: str, subject: str, message: str) -> int:
    return db.execute_insert(
        "INSERT INTO contact_messages (name, email, subject, message) VALUES (%s, %s, %s, %s)",
        (name.strip(), email.strip(), subject.strip(), message.strip()),
    )


def get_recent_contact_messages(limit: int = 10) -> list[dict[str, Any]]:
    return db.fetch_all(
        "SELECT message_id, name, email, subject, message, created_at FROM contact_messages ORDER BY created_at DESC LIMIT %s",
        (limit,),
    )


def get_sitemap_entries() -> dict[str, list[dict[str, Any]]]:
    categories = db.fetch_all("SELECT slug, created_at FROM categories ORDER BY category_name ASC")
    applications = db.fetch_all("SELECT slug, updated_at FROM applications ORDER BY app_name ASC")
    return {"categories": categories, "applications": applications}


def _ensure_unique_slug(
    table: str,
    base_slug: str,
    exclude_id: Optional[int] = None,
    id_col: str = "app_id",
) -> str:
    candidate = base_slug
    counter = 2
    while True:
        if exclude_id is not None:
            existing = db.fetch_one(
                f"SELECT slug FROM {table} WHERE slug = %s AND {id_col} != %s",
                (candidate, exclude_id),
            )
        else:
            existing = db.fetch_one(f"SELECT slug FROM {table} WHERE slug = %s", (candidate,))
        if not existing:
            return candidate
        candidate = f"{base_slug}-{counter}"
        counter += 1


# ---------------------------------------------------------------------------
# Phase A: Margin Rules, Capital Gains Tax Rules, and Economic/Market Calendar
# ---------------------------------------------------------------------------

ALLOWED_EVENT_TYPES = ("rbi_policy", "fo_expiry", "market_holiday", "results", "other")
ALLOWED_EVENT_STATUSES = ("scheduled", "tentative", "completed", "cancelled")


def get_margin_rules(active_only: bool = True) -> list[dict[str, Any]]:
    where = "WHERE is_active = 1" if active_only else ""
    return db.fetch_all(
        f"""
        SELECT rule_id, exchange, segment, margin_pct, max_leverage,
               source_url, effective_date, notes, is_active, updated_at
        FROM margin_rules
        {where}
        ORDER BY exchange ASC, segment ASC
        """
    )


def get_margin_rule_by_id(rule_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        """
        SELECT rule_id, exchange, segment, margin_pct, max_leverage,
               source_url, effective_date, notes, is_active, updated_at
        FROM margin_rules
        WHERE rule_id = %s
        """,
        (rule_id,),
    )


def upsert_margin_rule(
    exchange: str,
    segment: str,
    margin_pct: Optional[float],
    max_leverage: Optional[float],
    source_url: str = "",
    effective_date: str = "",
    notes: str = "",
    is_active: bool = True,
    rule_id: Optional[int] = None,
) -> int:
    clean_exchange = exchange.strip().upper()[:40]
    clean_segment = segment.strip()[:80]
    eff = effective_date.strip() or None
    src = source_url.strip() or None
    note_val = notes.strip() or None
    active_int = 1 if is_active else 0

    with db.transaction() as (_conn, cursor):
        if rule_id:
            cursor.execute(
                """
                UPDATE margin_rules
                SET exchange = %s, segment = %s, margin_pct = %s, max_leverage = %s,
                    source_url = %s, effective_date = %s, notes = %s, is_active = %s
                WHERE rule_id = %s
                """,
                (clean_exchange, clean_segment, margin_pct, max_leverage, src, eff, note_val, active_int, rule_id),
            )
            return rule_id

        cursor.execute(
            "SELECT rule_id FROM margin_rules WHERE exchange = %s AND segment = %s",
            (clean_exchange, clean_segment),
        )
        existing = cursor.fetchone()
        if existing:
            eid = int(existing["rule_id"])
            cursor.execute(
                """
                UPDATE margin_rules
                SET margin_pct = %s, max_leverage = %s, source_url = %s,
                    effective_date = %s, notes = %s, is_active = %s
                WHERE rule_id = %s
                """,
                (margin_pct, max_leverage, src, eff, note_val, active_int, eid),
            )
            return eid

        cursor.execute(
            """
            INSERT INTO margin_rules
                (exchange, segment, margin_pct, max_leverage, source_url, effective_date, notes, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (clean_exchange, clean_segment, margin_pct, max_leverage, src, eff, note_val, active_int),
        )
        return int(cursor.lastrowid)


def delete_margin_rule(rule_id: int) -> int:
    return db.execute_query("DELETE FROM margin_rules WHERE rule_id = %s", (rule_id,))


def get_tax_rules(active_only: bool = True) -> list[dict[str, Any]]:
    where = "WHERE is_active = 1" if active_only else ""
    return db.fetch_all(
        f"""
        SELECT rule_id, tax_type, asset_class, holding_period_months, rate_pct,
               annual_exemption, effective_from, source_url, notes, is_active, updated_at
        FROM tax_rules
        {where}
        ORDER BY tax_type ASC, asset_class ASC
        """
    )


def get_tax_rule_by_id(rule_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        """
        SELECT rule_id, tax_type, asset_class, holding_period_months, rate_pct,
               annual_exemption, effective_from, source_url, notes, is_active, updated_at
        FROM tax_rules
        WHERE rule_id = %s
        """,
        (rule_id,),
    )


def upsert_tax_rule(
    tax_type: str,
    asset_class: str,
    holding_period_months: int,
    rate_pct: Optional[float],
    annual_exemption: Optional[float],
    effective_from: str = "",
    source_url: str = "",
    notes: str = "",
    is_active: bool = True,
    rule_id: Optional[int] = None,
) -> int:
    clean_type = "LTCG" if str(tax_type).strip().upper() == "LTCG" else "STCG"
    clean_asset = asset_class.strip()[:150]
    eff = effective_from.strip() or None
    src = source_url.strip() or None
    note_val = notes.strip() or None
    active_int = 1 if is_active else 0

    with db.transaction() as (_conn, cursor):
        if rule_id:
            cursor.execute(
                """
                UPDATE tax_rules
                SET tax_type = %s, asset_class = %s, holding_period_months = %s,
                    rate_pct = %s, annual_exemption = %s, effective_from = %s,
                    source_url = %s, notes = %s, is_active = %s
                WHERE rule_id = %s
                """,
                (
                    clean_type,
                    clean_asset,
                    holding_period_months,
                    rate_pct,
                    annual_exemption,
                    eff,
                    src,
                    note_val,
                    active_int,
                    rule_id,
                ),
            )
            return rule_id

        cursor.execute(
            "SELECT rule_id FROM tax_rules WHERE tax_type = %s AND asset_class = %s",
            (clean_type, clean_asset),
        )
        existing = cursor.fetchone()
        if existing:
            eid = int(existing["rule_id"])
            cursor.execute(
                """
                UPDATE tax_rules
                SET holding_period_months = %s, rate_pct = %s, annual_exemption = %s,
                    effective_from = %s, source_url = %s, notes = %s, is_active = %s
                WHERE rule_id = %s
                """,
                (holding_period_months, rate_pct, annual_exemption, eff, src, note_val, active_int, eid),
            )
            return eid

        cursor.execute(
            """
            INSERT INTO tax_rules
                (tax_type, asset_class, holding_period_months, rate_pct, annual_exemption,
                 effective_from, source_url, notes, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                clean_type,
                clean_asset,
                holding_period_months,
                rate_pct,
                annual_exemption,
                eff,
                src,
                note_val,
                active_int,
            ),
        )
        return int(cursor.lastrowid)


def delete_tax_rule(rule_id: int) -> int:
    return db.execute_query("DELETE FROM tax_rules WHERE rule_id = %s", (rule_id,))


def get_calendar_events(
    event_type: str = "",
    month: str = "",
    status: str = "",
    upcoming_only: bool = False,
    limit: Optional[int] = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []

    if event_type and event_type in ALLOWED_EVENT_TYPES:
        clauses.append("event_type = %s")
        params.append(event_type)

    if status and status in ALLOWED_EVENT_STATUSES:
        clauses.append("status = %s")
        params.append(status)

    if month and len(month) == 7 and month[4] == "-":
        year_str, mon_str = month.split("-", 1)
        if year_str.isdigit() and mon_str.isdigit() and 1 <= int(mon_str) <= 12:
            y, m = int(year_str), int(mon_str)
            import calendar as _cal

            last_day = _cal.monthrange(y, m)[1]
            clauses.append("event_date >= %s AND event_date <= %s")
            params.append(f"{y:04d}-{m:02d}-01")
            params.append(f"{y:04d}-{m:02d}-{last_day:02d}")

    if upcoming_only:
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        clauses.append("event_date >= %s")
        params.append(today_str)
        clauses.append("status IN ('scheduled', 'tentative')")

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    limit_sql = "LIMIT %s" if limit is not None else ""
    if limit is not None:
        params.append(int(limit))

    return db.fetch_all(
        f"""
        SELECT event_id, event_type, title, event_date, exchange, description,
               source_url, status, created_at, updated_at
        FROM calendar_events
        {where_sql}
        ORDER BY event_date ASC, event_id ASC
        {limit_sql}
        """,
        tuple(params),
    )


def get_calendar_event_by_id(event_id: int) -> Optional[dict[str, Any]]:
    return db.fetch_one(
        """
        SELECT event_id, event_type, title, event_date, exchange, description,
               source_url, status, created_at, updated_at
        FROM calendar_events
        WHERE event_id = %s
        """,
        (event_id,),
    )


def get_calendar_last_updated() -> Optional[str]:
    row = db.fetch_one("SELECT MAX(updated_at) AS last_updated FROM calendar_events")
    if row and row.get("last_updated"):
        return str(row["last_updated"])[:10]
    return None


def create_calendar_event(
    event_type: str,
    title: str,
    event_date: str,
    exchange: str = "",
    description: str = "",
    source_url: str = "",
    status: str = "scheduled",
) -> int:
    clean_type = event_type if event_type in ALLOWED_EVENT_TYPES else "other"
    clean_status = status if status in ALLOWED_EVENT_STATUSES else "scheduled"
    return db.execute_insert(
        """
        INSERT INTO calendar_events
            (event_type, title, event_date, exchange, description, source_url, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            clean_type,
            title.strip()[:200],
            event_date.strip(),
            exchange.strip()[:60] or None,
            description.strip() or None,
            source_url.strip() or None,
            clean_status,
        ),
    )


def update_calendar_event(
    event_id: int,
    event_type: str,
    title: str,
    event_date: str,
    exchange: str = "",
    description: str = "",
    source_url: str = "",
    status: str = "scheduled",
) -> None:
    clean_type = event_type if event_type in ALLOWED_EVENT_TYPES else "other"
    clean_status = status if status in ALLOWED_EVENT_STATUSES else "scheduled"
    db.execute_query(
        """
        UPDATE calendar_events
        SET event_type = %s, title = %s, event_date = %s, exchange = %s,
            description = %s, source_url = %s, status = %s
        WHERE event_id = %s
        """,
        (
            clean_type,
            title.strip()[:200],
            event_date.strip(),
            exchange.strip()[:60] or None,
            description.strip() or None,
            source_url.strip() or None,
            clean_status,
            event_id,
        ),
    )


def delete_calendar_event(event_id: int) -> int:
    return db.execute_query("DELETE FROM calendar_events WHERE event_id = %s", (event_id,))


def upsert_calendar_event(
    event_type: str,
    title: str,
    event_date: str,
    exchange: str = "",
    description: str = "",
    source_url: str = "",
    status: str = "scheduled",
) -> str:
    clean_type = event_type if event_type in ALLOWED_EVENT_TYPES else "other"
    clean_status = status if status in ALLOWED_EVENT_STATUSES else "scheduled"
    clean_title = title.strip()[:200]
    clean_date = event_date.strip()
    with db.transaction() as (_conn, cursor):
        cursor.execute(
            "SELECT event_id FROM calendar_events WHERE title = %s AND event_date = %s",
            (clean_title, clean_date),
        )
        existing = cursor.fetchone()
        if existing:
            cursor.execute(
                """
                UPDATE calendar_events
                SET event_type = %s, exchange = %s, description = %s, source_url = %s, status = %s
                WHERE event_id = %s
                """,
                (
                    clean_type,
                    exchange.strip()[:60] or None,
                    description.strip() or None,
                    source_url.strip() or None,
                    clean_status,
                    int(existing["event_id"]),
                ),
            )
            return "updated"
        cursor.execute(
            """
            INSERT INTO calendar_events
                (event_type, title, event_date, exchange, description, source_url, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                clean_type,
                clean_title,
                clean_date,
                exchange.strip()[:60] or None,
                description.strip() or None,
                source_url.strip() or None,
                clean_status,
            ),
        )
        return "inserted"
