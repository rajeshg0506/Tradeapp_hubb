import io
import re

from utils.cache import app_cache
from utils.market_data import MARKET_STRIP_CACHE_KEY, MarketDataProvider


def _extract_csrf(html_bytes: bytes) -> str:
    match = re.search(rb'name="csrf_token"\s+value="([^"]+)"', html_bytes)
    assert match, "CSRF token not found"
    return match.group(1).decode("utf-8")


def _login_admin(client):
    login_page = client.get("/admin/login")
    csrf = _extract_csrf(login_page.data)
    resp = client.post(
        "/admin/login",
        data={"csrf_token": csrf, "username": "testadmin", "password": "StrongPass!2026"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert b"Dashboard Overview" in resp.data


def test_phase_a_pages_seo_disclaimers_and_sitemap(client):
    calc_paths = [
        "/tools/sip-calculator",
        "/tools/lumpsum-cagr-calculator",
        "/tools/margin-calculator",
        "/tools/position-size-calculator",
        "/tools/risk-reward-calculator",
        "/tools/pivot-point-calculator",
        "/tools/capital-gains-tax-calculator",
    ]
    all_paths = ["/tools", "/calendar"] + calc_paths
    seen_titles = set()

    for path in all_paths:
        resp = client.get(path)
        assert resp.status_code == 200, f"Expected 200 for {path}"
        html = resp.data.decode("utf-8")
        title_match = re.search(r"<title>(.*?)</title>", html)
        assert title_match, f"Missing <title> on {path}"
        seen_titles.add(title_match.group(1))
        assert '<meta name="description"' in html
        assert '<link rel="canonical"' in html
        assert "not investment" in html.lower()
        assert "last updated:" in html.lower()
        assert "guaranteed returns" not in html.lower()
        if path in calc_paths:
            assert '"@type": "WebApplication"' in html
            assert "Estimate Only" in html or "Estimate only" in html

    assert len(seen_titles) == len(all_paths)

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    xml = sitemap.data.decode("utf-8")
    assert "<lastmod>" in xml
    for path in all_paths:
        assert path in xml


def test_market_strip_hidden_on_missing_keys_and_provider_failure(app, client):
    # Disabled by default -> silent empty strip
    resp = client.get("/api/market-strip")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["available"] is False
    assert data["items"] == []

    # Provider raises an exception -> page rendering & endpoint must not fail
    class FailingProvider(MarketDataProvider):
        def fetch_quotes(self, timeout: float = 4.0):
            raise RuntimeError("Upstream market API unreachable")

    app_cache.clear()
    app.extensions["market_data_provider"] = FailingProvider()
    fail_resp = client.get("/api/market-strip")
    assert fail_resp.status_code == 200
    assert fail_resp.get_json()["available"] is False
    assert client.get("/").status_code == 200


def test_market_strip_returns_delayed_label_and_caches(app, client):
    calls = {"count": 0}

    class WorkingProvider(MarketDataProvider):
        def fetch_quotes(self, timeout: float = 4.0):
            calls["count"] += 1
            return [
                {"symbol": "NIFTY", "label": "NIFTY 50", "price": 24100.5, "currency": "INR", "change_pct": 0.45},
                {"symbol": "BTC", "label": "Bitcoin", "price": 92000.0, "currency": "USD", "change_pct": -0.30},
            ]

    app_cache.clear()
    app.extensions["market_data_provider"] = WorkingProvider()

    first = client.get("/api/market-strip")
    assert first.status_code == 200
    p1 = first.get_json()
    assert p1["available"] is True
    assert len(p1["items"]) == 2
    assert p1["delayed_label"].startswith("Delayed · Last updated")
    assert calls["count"] == 1

    # Second call within TTL must hit server-side cache
    second = client.get("/api/market-strip")
    assert second.status_code == 200
    assert second.get_json()["items"][0]["symbol"] == "NIFTY"
    assert calls["count"] == 1
    app_cache.invalidate_prefix(MARKET_STRIP_CACHE_KEY)


def test_unconfigured_margin_and_tax_show_not_yet_available_then_admin_updates(client):
    margin_page = client.get("/tools/margin-calculator")
    assert b"Not yet available" in margin_page.data
    tax_page = client.get("/tools/capital-gains-tax-calculator")
    assert b"Not yet available" in tax_page.data

    _login_admin(client)
    cfg_page = client.get("/admin/calculators")
    assert cfg_page.status_code == 200
    csrf = _extract_csrf(cfg_page.data)

    # Admin updates NSE Equity Intraday margin rule
    m_resp = client.post(
        "/admin/calculators",
        data={
            "csrf_token": csrf,
            "action": "save_margin",
            "exchange": "NSE",
            "segment": "Equity Intraday",
            "margin_pct": "20",
            "max_leverage": "5",
            "effective_date": "2026-04-01",
            "source_url": "https://www.nseindia.com/products-services/equity-market-margin",
            "is_active": "on",
        },
        follow_redirects=True,
    )
    assert m_resp.status_code == 200
    assert b"20.0%" in m_resp.data

    # Admin updates STCG tax rule via form
    t_resp = client.post(
        "/admin/calculators",
        data={
            "csrf_token": csrf,
            "action": "save_tax",
            "tax_type": "STCG",
            "asset_class": "Listed Equity / Equity-Oriented Mutual Funds (STT Paid)",
            "holding_period_months": "12",
            "rate_pct": "20",
            "annual_exemption": "0",
            "effective_from": "2024-07-23",
            "source_url": "https://www.incometax.gov.in",
            "is_active": "on",
        },
        follow_redirects=True,
    )
    assert t_resp.status_code == 200
    assert b"20.0%" in t_resp.data

    updated_margin = client.get("/tools/margin-calculator")
    assert b"20.0%" in updated_margin.data
    updated_tax = client.get("/tools/capital-gains-tax-calculator")
    assert b"20.0%" in updated_tax.data
    assert b"2024-07-23" in updated_tax.data


def test_calendar_admin_crud_csv_import_filtering_and_ics(client):
    _login_admin(client)
    cal_admin = client.get("/admin/calendar")
    assert cal_admin.status_code == 200
    csrf = _extract_csrf(cal_admin.data)

    # Create future event via form
    create_resp = client.post(
        "/admin/calendar",
        data={
            "csrf_token": csrf,
            "action": "create",
            "event_type": "rbi_policy",
            "title": "RBI Bi-Monthly MPC Review",
            "event_date": "2028-02-07",
            "exchange": "RBI",
            "status": "scheduled",
            "source_url": "https://www.rbi.org.in",
            "description": "Policy statement schedule",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert b"RBI Bi-Monthly MPC Review" in create_resp.data

    # Import CSV event
    csv_bytes = (
        b"event_type,title,event_date,exchange,status,source_url,description\n"
        b"market_holiday,Exchange Annual Holiday Test,2028-03-15,NSE,scheduled,https://www.nseindia.com,Trading holiday\n"
    )
    imp_resp = client.post(
        "/admin/calendar",
        data={
            "csrf_token": csrf,
            "action": "import_csv",
            "csv_file": (io.BytesIO(csv_bytes), "events.csv"),
        },
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert imp_resp.status_code == 200
    assert b"1 inserted" in imp_resp.data

    # Homepage widget shows upcoming event
    home = client.get("/")
    assert home.status_code == 200
    assert b"RBI Bi-Monthly MPC Review" in home.data

    # Filter calendar by type and month
    filtered = client.get("/calendar?type=rbi_policy&month=2028-02")
    assert filtered.status_code == 200
    assert b"RBI Bi-Monthly MPC Review" in filtered.data
    assert b"Exchange Annual Holiday Test" not in filtered.data

    # Download .ics for first event
    match = re.search(rb'/calendar/(\d+)/event\.ics', filtered.data)
    assert match
    ics_resp = client.get(f"/calendar/{match.group(1).decode('utf-8')}/event.ics")
    assert ics_resp.status_code == 200
    assert "text/calendar" in ics_resp.mimetype
    assert b"BEGIN:VCALENDAR" in ics_resp.data
    assert b"RBI Bi-Monthly MPC Review" in ics_resp.data
