from datetime import datetime, timedelta, timezone
import re
import time

import pytest

from app import create_app
from config import Config
from utils.totp import _totp_at, generate_totp_secret


def _extract_csrf(html_bytes: bytes) -> str:
    match = re.search(rb'name="csrf_token"\s+value="([^"]+)"', html_bytes)
    assert match, "CSRF token not found in form HTML"
    return match.group(1).decode("utf-8")


def test_public_pages_render_without_ad_placeholders(client):
    for path in [
        "/",
        "/categories",
        "/applications",
        "/finder",
        "/suggest-app",
        "/compare",
        "/favorites",
        "/about",
        "/contact",
        "/privacy-policy",
        "/terms",
        "/disclaimer",
    ]:
        resp = client.get(path)
        assert resp.status_code == 200, f"Expected 200 for {path}, got {resp.status_code}"
        assert b"Google AdSense Responsive Ad Container" not in resp.data
        assert "Content-Security-Policy" in resp.headers


def test_sri_hashes_present_on_cdn_assets(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b'integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"' in resp.data
    assert b'integrity="sha384-PPIZEGYM1v8zp5Py7UjFb79S58UeqCL9pYVnVPURKEqvioPROaVAJKKLzvH2rDnI"' in resp.data
    assert b'integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"' in resp.data


def test_production_refuses_default_secret_key():
    class BadProdConfig(Config):
        IS_PRODUCTION = True
        TESTING = False
        SECRET_KEY = "dev-only-change-in-production"

    with pytest.raises(RuntimeError):
        create_app(BadProdConfig)


def test_seed_apps_not_prematurely_verified_and_90_day_expiry(client, test_db):
    detail = client.get("/applications/zerodha-kite")
    assert detail.status_code == 200
    assert b"Verified Official Link" not in detail.data
    assert b"Not yet verified" in detail.data

    # Mark zerodha-kite verified with an expired > 90-day timestamp -> must show Needs re-verification
    old_date = (datetime.now(timezone.utc) - timedelta(days=120)).strftime("%Y-%m-%d %H:%M:%S")
    test_db.execute_query(
        "UPDATE applications SET verification_status = 'verified', last_checked_at = %s WHERE slug = %s",
        (old_date, "zerodha-kite"),
    )
    expired_resp = client.get("/applications/zerodha-kite")
    assert b"Verified Official Link" not in expired_resp.data
    assert b"Needs re-verification" in expired_resp.data

    # Mark zerodha-kite verified within 90 days -> must show Verified Official Link + Last verified date
    recent_dt = datetime.now(timezone.utc) - timedelta(days=5)
    test_db.execute_query(
        "UPDATE applications SET verification_status = 'verified', last_checked_at = %s WHERE slug = %s",
        (recent_dt.strftime("%Y-%m-%d %H:%M:%S"), "zerodha-kite"),
    )
    fresh_resp = client.get("/applications/zerodha-kite")
    assert b"Verified Official Link" in fresh_resp.data
    assert f"Last verified on {recent_dt.strftime('%Y-%m-%d')}".encode("utf-8") in fresh_resp.data


def test_seo_and_ads_endpoints(client):
    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    assert b"Disallow: /admin/" in robots.data

    ads = client.get("/ads.txt")
    assert ads.status_code == 200
    assert b"google.com" in ads.data

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert b"<urlset" in sitemap.data
    assert b"/applications/zerodha-kite" in sitemap.data


def test_404_custom_page(client):
    resp = client.get("/applications/non-existent-trading-app")
    assert resp.status_code == 404
    assert b"Page Not Found" in resp.data


def test_category_counts_and_cross_listed_apps(client):
    resp = client.get("/categories/forex-trading")
    assert resp.status_code == 200
    assert b"MetaTrader 4" in resp.data
    assert b"MetaTrader 5" in resp.data
    assert b"cTrader" in resp.data
    assert b"TradingView" in resp.data

    learn = client.get("/categories/trading-learning-and-books")
    assert learn.status_code == 200
    assert b"Zerodha Varsity" in learn.data
    assert b"OpenStax Principles of Finance" in learn.data
    assert b"SEBI Investor Education Portal" in learn.data


def test_app_details_shows_only_available_platforms(client):
    resp = client.get("/applications/chartink")
    assert resp.status_code == 200
    assert b"Open Official Web Platform" in resp.data
    assert b"Download for Windows" not in resp.data
    assert b"Download on App Store (iOS)" not in resp.data


def test_search_filter_and_sort_api(client):
    r1 = client.get("/api/applications/search?q=Zerodha")
    assert r1.status_code == 200
    d1 = r1.get_json()
    assert d1["count"] >= 1
    assert any(a["app_name"] == "Zerodha Kite" for a in d1["applications"])

    r2 = client.get("/api/applications/search?category=options-trading&platform=Android&sort=alphabetical")
    assert r2.status_code == 200
    d2 = r2.get_json()
    names = [a["app_name"] for a in d2["applications"]]
    assert names == sorted(names)
    assert "Definedge" in names and "Opstra" in names

    r_empty = client.get("/api/applications/search?q=NoSuchTradingAppXYZ999")
    assert r_empty.status_code == 200
    assert r_empty.get_json()["count"] == 0
    assert "No Trading Applications Found" in r_empty.get_json()["html"]


def test_category_counts_respect_selected_platform(client):
    r_android = client.get("/api/applications/search?platform=Android")
    assert r_android.status_code == 200
    cats_android = {c["slug"]: c["app_count"] for c in r_android.get_json()["categories"]}
    assert cats_android["stock-market-trading"] == 5

    r_macos = client.get("/api/applications/search?platform=macOS")
    assert r_macos.status_code == 200
    cats_macos = {c["slug"]: c["app_count"] for c in r_macos.get_json()["categories"]}
    assert cats_macos["stock-market-trading"] == 0

    ssr_android = client.get("/applications?category=stock-market-trading&platform=Android")
    assert ssr_android.status_code == 200
    assert b"Stock Market Trading (5)" in ssr_android.data


def test_get_does_not_mutate_db_and_click_gaming_cannot_move_ranking(client, test_db):
    kite = test_db.fetch_one("SELECT app_id, view_count, click_count FROM applications WHERE slug = %s", ("zerodha-kite",))
    # Repeated GET /applications/<slug> must never write to view_count
    for _ in range(5):
        r = client.get("/applications/zerodha-kite")
        assert r.status_code == 200
    kite_after_get = test_db.fetch_one("SELECT view_count, click_count FROM applications WHERE slug = %s", ("zerodha-kite",))
    assert kite_after_get["view_count"] == kite["view_count"]

    # Cross-origin / missing CSRF POST to /api/track-click must be rejected with 403
    forged = client.post(f"/api/track-click/{kite['app_id']}")
    assert forged.status_code == 403

    # Same-session /api/track-click dedupes within 30 minutes
    page = client.get("/applications/zerodha-kite")
    token = _extract_csrf(page.data)
    c1 = client.post(f"/api/track-click/{kite['app_id']}", headers={"X-CSRF-Token": token})
    c2 = client.post(f"/api/track-click/{kite['app_id']}", headers={"X-CSRF-Token": token})
    assert c1.status_code == 200 and c1.get_json()["counted"] is True
    assert c2.status_code == 200 and c2.get_json()["counted"] is False

    # Mark zerodha-kite as freshly verified; even if an unverified app gets clicks directly in DB,
    # verified + complete zerodha-kite must outrank it!
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    test_db.execute_query(
        "UPDATE applications SET verification_status = 'verified', last_checked_at = %s WHERE app_id = %s",
        (now_str, kite["app_id"]),
    )
    test_db.execute_query(
        "UPDATE applications SET click_count = 50000 WHERE slug = %s",
        ("5paisa",),
    )
    ranked = client.get("/api/applications/search?category=stock-market-trading&sort=popular").get_json()["applications"]
    ranked_names = [a["app_name"] for a in ranked]
    assert ranked_names.index("Zerodha Kite") < ranked_names.index("5paisa")


def test_contact_form_submission(client, test_db):
    page = client.get("/contact")
    token = _extract_csrf(page.data)
    resp = client.post(
        "/contact",
        data={
            "csrf_token": token,
            "name": "Ravi Kumar",
            "email": "ravi@example.com",
            "subject": "Add Interactive Brokers",
            "message": "Please consider adding Interactive Brokers official desktop and mobile links.",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Your message has been received" in resp.data
    row = test_db.fetch_one("SELECT * FROM contact_messages WHERE email = %s", ("ravi@example.com",))
    assert row is not None


def test_admin_auth_lockout_2fa_and_crud_flow(client, test_db):
    # Unauthenticated redirect
    unauth = client.get("/admin/", follow_redirects=False)
    assert unauth.status_code == 302
    assert "/admin/login" in unauth.headers["Location"]

    login_page = client.get("/admin/login")
    token = _extract_csrf(login_page.data)

    # 5 failed logins trigger 15-minute lockout (423)
    for idx in range(4):
        bad = client.post(
            "/admin/login",
            data={"csrf_token": token, "username": "testadmin", "password": "wrong"},
        )
        assert bad.status_code == 401
    fifth = client.post(
        "/admin/login",
        data={"csrf_token": token, "username": "testadmin", "password": "wrong"},
    )
    assert fifth.status_code == 423

    # Clear lockout for valid login + TOTP 2FA test
    test_db.execute_query("UPDATE admins SET failed_login_attempts = 0, locked_until = NULL WHERE username = %s", ("testadmin",))
    secret = generate_totp_secret()
    test_db.execute_query("UPDATE admins SET totp_secret = %s, totp_enabled = 1 WHERE username = %s", (secret, "testadmin"))

    step1 = client.post(
        "/admin/login",
        data={"csrf_token": token, "username": "testadmin", "password": "StrongPass!2026"},
        follow_redirects=False,
    )
    assert step1.status_code == 302
    assert "/admin/login/2fa" in step1.headers["Location"]

    page_2fa = client.get("/admin/login/2fa")
    tok_2fa = _extract_csrf(page_2fa.data)
    valid_code = _totp_at(secret, int(time.time() // 30))
    ok = client.post(
        "/admin/login/2fa",
        data={"csrf_token": tok_2fa, "totp_code": valid_code},
        follow_redirects=True,
    )
    assert ok.status_code == 200
    assert b"Dashboard Overview" in ok.data

    # Reject invalid URL & unconfirmed 'verified' status
    add_page = client.get("/admin/applications/add")
    add_token = _extract_csrf(add_page.data)
    cat = test_db.fetch_one("SELECT category_id FROM categories WHERE slug = %s", ("stock-market-trading",))
    bad_app = client.post(
        "/admin/applications/add",
        data={
            "csrf_token": add_token,
            "app_name": "Invalid Demo App",
            "category_id": str(cat["category_id"]),
            "description": "Testing invalid URL validation and unconfirmed verified status.",
            "official_website": "not-a-valid-url",
            "verification_status": "verified",
        },
    )
    assert bad_app.status_code == 400

    # Valid create
    good_app = client.post(
        "/admin/applications/add",
        data={
            "csrf_token": add_token,
            "app_name": "Interactive Brokers",
            "category_id": str(cat["category_id"]),
            "description": "Global multi-asset brokerage platform for stocks, options, futures, and forex.",
            "official_website": "https://www.interactivebrokers.com",
            "download_Web": "https://www.interactivebrokers.com",
            "verification_status": "pending",
            "featured": "on",
        },
        follow_redirects=True,
    )
    assert good_app.status_code == 200
    assert b"Interactive Brokers" in good_app.data

    created = test_db.fetch_one("SELECT app_id FROM applications WHERE app_name = %s", ("Interactive Brokers",))
    assert created is not None

    # Edit application
    edit_page = client.get(f"/admin/applications/{created['app_id']}/edit")
    edit_token = _extract_csrf(edit_page.data)
    edited = client.post(
        f"/admin/applications/{created['app_id']}/edit",
        data={
            "csrf_token": edit_token,
            "app_name": "Interactive Brokers TWS",
            "category_id": str(cat["category_id"]),
            "description": "Updated description for Trader Workstation and IBKR Mobile.",
            "official_website": "https://www.interactivebrokers.com",
            "download_Web": "https://www.interactivebrokers.com",
            "verification_status": "pending",
        },
        follow_redirects=True,
    )
    assert edited.status_code == 200
    assert b"Interactive Brokers TWS" in edited.data

    # Delete application
    apps_page = client.get("/admin/applications")
    del_token = _extract_csrf(apps_page.data)
    deleted = client.post(
        f"/admin/applications/{created['app_id']}/delete",
        data={"csrf_token": del_token},
        follow_redirects=True,
    )
    assert deleted.status_code == 200
    assert test_db.fetch_one("SELECT app_id FROM applications WHERE app_id = %s", (created["app_id"],)) is None


def test_admin_categories_crud_and_csrf(client, test_db):
    login_page = client.get("/admin/login")
    token = _extract_csrf(login_page.data)
    client.post(
        "/admin/login",
        data={"csrf_token": token, "username": "testadmin", "password": "StrongPass!2026"},
    )

    no_csrf = client.post("/admin/categories", data={"action": "create", "category_name": "Bonds"})
    assert no_csrf.status_code == 400

    cat_page = client.get("/admin/categories")
    cat_token = _extract_csrf(cat_page.data)
    res = client.post(
        "/admin/categories",
        data={
            "csrf_token": cat_token,
            "action": "create",
            "category_name": "Commodity Trading",
            "category_icon": "fa-solid fa-coins",
            "category_description": "Gold, silver, crude oil, and agricultural commodity trading apps.",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Commodity Trading" in res.data


def test_favorites_api_endpoint(client, test_db):
    row = test_db.fetch_one("SELECT app_id FROM applications WHERE slug = %s", ("zerodha-kite",))
    resp = client.get(f"/api/favorites?ids={row['app_id']}")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["count"] == 1
    assert "Zerodha Kite" in data["html"]


def test_compare_and_pricing_region_filters(client, test_db):
    r_free_in = client.get("/api/applications/search?pricing=Free&region=India")
    assert r_free_in.status_code == 200
    names = [a["app_name"] for a in r_free_in.get_json()["applications"]]
    assert "Zerodha Varsity" in names
    assert "SEBI Investor Education Portal" in names

    rows = test_db.fetch_all(
        "SELECT app_id FROM applications WHERE slug IN (%s, %s)",
        ("zerodha-kite", "groww"),
    )
    ids_param = ",".join(str(r["app_id"]) for r in rows)
    cmp_resp = client.get(f"/compare?ids={ids_param}")
    assert cmp_resp.status_code == 200
    assert b"Zerodha Kite" in cmp_resp.data
    assert b"Groww" in cmp_resp.data
    assert b"Not yet verified" in cmp_resp.data

    detail = client.get("/applications/zerodha-kite")
    assert detail.status_code == 200
    assert b"SoftwareApplication" in detail.data
    assert b"Zerodha Broking Ltd." in detail.data


def test_fuzzy_search_pagination_and_combinable_filters(client, test_db):
    fuzzy_resp = client.get("/api/applications/search?q=Zeroda")
    assert fuzzy_resp.status_code == 200
    fuzzy_names = [a["app_name"] for a in fuzzy_resp.get_json()["applications"]]
    assert "Zerodha Kite" in fuzzy_names

    # Mark Zerodha Kite freshly verified for verified=1 filter test
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    test_db.execute_query(
        "UPDATE applications SET verification_status = 'verified', last_checked_at = %s WHERE slug = %s",
        (now_str, "zerodha-kite"),
    )

    combo = client.get("/api/applications/search?api=1&algo=1&verified=1&broker=broker")
    assert combo.status_code == 200
    combo_data = combo.get_json()
    assert combo_data["count"] >= 1
    assert "Zerodha Kite" in [a["app_name"] for a in combo_data["applications"]]

    os_resp = client.get("/api/applications/search?open_source=1")
    os_names = [a["app_name"] for a in os_resp.get_json()["applications"]]
    assert "QuantConnect" in os_names
    assert "OpenStax Principles of Finance" in os_names

    p1 = client.get("/api/applications/search?page=1").get_json()
    p2 = client.get("/api/applications/search?page=2").get_json()
    assert p1["total_pages"] >= 4
    assert len(p1["applications"]) == 12
    assert p1["applications"][0]["app_id"] != p2["applications"][0]["app_id"]

    sug = client.get("/api/search/suggestions?q=Kite").get_json()
    assert any(s["app_name"] == "Zerodha Kite" for s in sug["suggestions"])


def test_four_app_comparison_and_finder(client, test_db):
    rows = test_db.fetch_all(
        "SELECT app_id FROM applications WHERE slug IN (%s, %s, %s, %s)",
        ("zerodha-kite", "groww", "tradingview", "metatrader-5"),
    )
    assert len(rows) == 4
    ids_param = ",".join(str(r["app_id"]) for r in rows)
    cmp_resp = client.get(f"/compare?ids={ids_param}")
    assert cmp_resp.status_code == 200
    assert b"Brokerage Charges" in cmp_resp.data
    assert b"Annual Maintenance (AMC)" in cmp_resp.data
    assert b"Algo Trading Support" in cmp_resp.data
    assert b"Not yet verified" in cmp_resp.data

    finder_resp = client.post(
        "/finder",
        data={
            "experience": "advanced",
            "category": "algorithmic-trading",
            "platform": "Web",
            "budget": "freemium",
            "api_need": "required",
            "market": "Global",
            "features": ["algo", "backtesting"],
        },
    )
    assert finder_resp.status_code == 200
    assert b"QuantConnect" in finder_resp.data
    assert b"Why It Matches" in finder_resp.data
    assert b"Important Limitations" in finder_resp.data


def test_reviews_email_verification_honeypot_helpful_and_aggregate_rating(client, test_db):
    detail = client.get("/applications/zerodha-kite")
    det_token = _extract_csrf(detail.data)
    old_ts = str(int(time.time()) - 10)

    # 1. Honeypot triggers rejection
    hp = client.post(
        "/applications/zerodha-kite/review",
        data={
            "csrf_token": det_token,
            "form_rendered_at": old_ts,
            "website_hp": "http://spam.example",
            "author_name": "Bot",
            "reviewer_email": "bot@example.com",
            "rating": "5",
            "title": "Spam",
            "review_text": "Spam review text over ten characters.",
        },
    )
    assert hp.status_code == 400

    # 2. Too-fast submission (< 3s) rejected
    too_fast = client.post(
        "/applications/zerodha-kite/review",
        data={
            "csrf_token": det_token,
            "form_rendered_at": str(int(time.time())),
            "author_name": "Fast User",
            "reviewer_email": "fast@example.com",
            "rating": "5",
            "title": "Too fast",
            "review_text": "Submitted instantly without waiting.",
        },
    )
    assert too_fast.status_code == 400

    # 3. Valid review submission -> unverified until magic link clicked
    ok_rev = client.post(
        "/applications/zerodha-kite/review",
        data={
            "csrf_token": det_token,
            "form_rendered_at": old_ts,
            "author_name": "Ananya",
            "reviewer_email": "ananya@example.com",
            "rating": "5",
            "title": "Clean charting",
            "review_text": "Fast web terminal with clear order depth and GTT orders.",
        },
        follow_redirects=True,
    )
    assert ok_rev.status_code == 200

    # Duplicate email for same app rejected with 409
    dup_rev = client.post(
        "/applications/zerodha-kite/review",
        data={
            "csrf_token": det_token,
            "form_rendered_at": old_ts,
            "author_name": "Ananya 2",
            "reviewer_email": "ananya@example.com",
            "rating": "4",
            "title": "Duplicate",
            "review_text": "Trying to submit a second review with the same email.",
        },
    )
    assert dup_rev.status_code == 409

    # Verify magic link
    rev_row = test_db.fetch_one("SELECT review_id, verification_token FROM app_reviews WHERE reviewer_email = %s", ("ananya@example.com",))
    assert rev_row["verification_token"]
    ver_resp = client.get(f"/reviews/verify/{rev_row['verification_token']}", follow_redirects=True)
    assert ver_resp.status_code == 200
    assert b"Email verified" in ver_resp.data

    # Admin login & approve
    login_page = client.get("/admin/login")
    login_token = _extract_csrf(login_page.data)
    client.post(
        "/admin/login",
        data={"csrf_token": login_token, "username": "testadmin", "password": "StrongPass!2026"},
    )
    rev_admin = client.get("/admin/reviews")
    rev_token = _extract_csrf(rev_admin.data)
    client.post(
        "/admin/reviews",
        data={"csrf_token": rev_token, "review_id": str(rev_row["review_id"]), "action": "approved"},
    )

    # Helpful vote works once per voter, and aggregateRating does NOT appear with < 5 reviews
    detail_one = client.get("/applications/zerodha-kite")
    assert b"Clean charting" in detail_one.data
    assert b"aggregateRating" not in detail_one.data

    vote_token = _extract_csrf(detail_one.data)
    v1 = client.post(f"/reviews/{rev_row['review_id']}/helpful", data={"csrf_token": vote_token}, follow_redirects=True)
    assert b"Helpful (1)" in v1.data
    v2 = client.post(f"/reviews/{rev_row['review_id']}/helpful", data={"csrf_token": vote_token}, follow_redirects=True)
    assert b"Helpful (1)" in v2.data

    # Seed 4 more verified + approved reviews -> total 5 -> aggregateRating appears in JSON-LD
    kite_row = test_db.fetch_one("SELECT app_id FROM applications WHERE slug = %s", ("zerodha-kite",))
    for idx in range(4):
        test_db.execute_insert(
            """
            INSERT INTO app_reviews (app_id, author_name, reviewer_email, email_verified, rating, title, review_text, status)
            VALUES (%s, %s, %s, 1, 4, %s, %s, 'approved')
            """,
            (kite_row["app_id"], f"User{idx}", f"user{idx}@example.com", f"Review {idx}", "Good trading experience overall."),
        )
    detail_five = client.get("/applications/zerodha-kite")
    assert b'"aggregateRating"' in detail_five.data


def test_reports_suggestions_ads_logs_and_verification_guard(client, test_db, monkeypatch):
    sug_page = client.get("/suggest-app")
    sug_token = _extract_csrf(sug_page.data)
    sug_post = client.post(
        "/suggest-app",
        data={
            "csrf_token": sug_token,
            "app_name": "Kite Web Terminal",
            "category_name": "Stock Market Trading",
            "official_website": "https://kite.zerodha.com",
            "platforms": ["Web"],
            "description": "Suggested trading platform entry for testing moderation queue.",
            "submitter_email": "trader@example.com",
        },
        follow_redirects=True,
    )
    assert sug_post.status_code == 200
    assert b"queued for editorial review" in sug_post.data

    detail = client.get("/applications/zerodha-kite")
    det_token = _extract_csrf(detail.data)
    rep_post = client.post(
        "/applications/zerodha-kite/report",
        data={
            "csrf_token": det_token,
            "issue_type": "Broken Link",
            "reported_url": "https://zerodha.com/old",
            "details": "Testing broken link report workflow on details page.",
        },
        follow_redirects=True,
    )
    assert rep_post.status_code == 200
    assert b"submitted for admin review" in rep_post.data

    login_page = client.get("/admin/login")
    login_token = _extract_csrf(login_page.data)
    client.post(
        "/admin/login",
        data={"csrf_token": login_token, "username": "testadmin", "password": "StrongPass!2026"},
    )

    pending_app = test_db.fetch_one("SELECT app_id FROM applications WHERE slug = %s", ("investingcom",))
    monkeypatch.setattr(
        "routes.admin_routes.check_live_url",
        lambda url: {"reachable": True, "status_code": 200, "final_url": url, "error": None},
    )
    apps_admin = client.get("/admin/applications")
    apps_token = _extract_csrf(apps_admin.data)
    client.post(
        f"/admin/applications/{pending_app['app_id']}/verify-and-update",
        data={"csrf_token": apps_token},
    )
    updated_pending = test_db.fetch_one("SELECT verification_status FROM applications WHERE app_id = %s", (pending_app["app_id"],))
    assert updated_pending["verification_status"] == "needs_review"

    for admin_path in ["/admin/reports", "/admin/suggestions", "/admin/ads", "/admin/logs", "/admin/security"]:
        r = client.get(admin_path)
        assert r.status_code == 200

    # SVG static sandbox CSP check
    svg_resp = client.get("/static/images/logos/zerodha-kite.svg")
    assert svg_resp.status_code == 200
    assert "sandbox" in svg_resp.headers.get("Content-Security-Policy", "")


def test_no_ai_symbols_in_templates_or_seed():
    import os
    forbidden = ("fa-robot", "fa-wand-magic-sparkles", "✨", "🤖")
    for root, _dirs, files in os.walk("templates"):
        for fname in files:
            with open(os.path.join(root, fname), "r", encoding="utf-8") as f:
                content = f.read()
            for sym in forbidden:
                assert sym not in content, f"Forbidden AI symbol {sym} found in {fname}"
    with open("database/seed_data.py", "r", encoding="utf-8") as f:
        seed_text = f.read()
    for sym in forbidden:
        assert sym not in seed_text, f"Forbidden AI symbol {sym} found in seed_data.py"
