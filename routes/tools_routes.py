from datetime import datetime, timezone
import json
from flask import Blueprint, Response, abort, current_app, jsonify, render_template, request, url_for

from database.repository import (
    ALLOWED_EVENT_STATUSES,
    ALLOWED_EVENT_TYPES,
    get_calendar_event_by_id,
    get_calendar_events,
    get_calendar_last_updated,
    get_margin_rules,
    get_tax_rules,
)
from utils.ics_export import build_calendar_event_ics
from utils.market_data import get_market_strip_payload

tools_bp = Blueprint("tools", __name__)

CALCULATOR_CATALOG = [
    {
        "slug": "sip-calculator",
        "endpoint": "tools.sip_calculator",
        "title": "SIP Calculator",
        "icon": "fa-solid fa-seedling",
        "badge": "Mutual Funds & Equity",
        "summary": "Estimate monthly SIP corpus growth, total invested capital, and wealth gain over time with a yearly chart.",
    },
    {
        "slug": "lumpsum-cagr-calculator",
        "endpoint": "tools.lumpsum_cagr_calculator",
        "title": "Lumpsum & CAGR Calculator",
        "icon": "fa-solid fa-chart-line",
        "badge": "Compounding & Returns",
        "summary": "Project future value of a one-time investment or compute Compound Annual Growth Rate (CAGR) between two values.",
    },
    {
        "slug": "margin-calculator",
        "endpoint": "tools.margin_calculator",
        "title": "Margin Calculator",
        "icon": "fa-solid fa-scale-balanced",
        "badge": "Brokerage & Leverage",
        "summary": "Calculate estimated order value and required margin by exchange and segment using admin-configured margin rules.",
    },
    {
        "slug": "position-size-calculator",
        "endpoint": "tools.position_size_calculator",
        "title": "Position Size Calculator",
        "icon": "fa-solid fa-crosshairs",
        "badge": "Risk Management",
        "summary": "Determine unit quantity and capital allocation from account capital, risk percentage, entry, and stop-loss price.",
    },
    {
        "slug": "risk-reward-calculator",
        "endpoint": "tools.risk_reward_calculator",
        "title": "Risk-Reward Calculator",
        "icon": "fa-solid fa-shield-halved",
        "badge": "Trade Planning",
        "summary": "Measure risk-to-reward ratio, break-even win rate, and expectancy for long or short trade setups.",
    },
    {
        "slug": "pivot-point-calculator",
        "endpoint": "tools.pivot_point_calculator",
        "title": "Pivot Point Calculator",
        "icon": "fa-solid fa-layer-group",
        "badge": "Technical Levels",
        "summary": "Compute Classic, Fibonacci, and Camarilla support and resistance pivot levels from High, Low, and Close prices.",
    },
    {
        "slug": "capital-gains-tax-calculator",
        "endpoint": "tools.capital_gains_tax_calculator",
        "title": "Equity Capital Gains Tax Estimator",
        "icon": "fa-solid fa-file-invoice-dollar",
        "badge": "STCG & LTCG",
        "summary": "Estimate short-term vs long-term equity capital gains tax using dated, admin-configurable tax rate rules.",
    },
]

EVENT_TYPE_LABELS = {
    "rbi_policy": "RBI Policy",
    "fo_expiry": "F&O Expiry",
    "market_holiday": "Market Holiday",
    "results": "Corporate Results",
    "other": "Market Event",
}


def _web_app_json_ld(name: str, description: str, page_url: str) -> str:
    payload = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": name,
        "description": description,
        "url": page_url,
        "applicationCategory": "FinanceApplication",
        "operatingSystem": "Web Browser",
        "offers": {
            "@type": "Offer",
            "price": "0",
            "priceCurrency": "INR",
        },
        "publisher": {
            "@type": "Organization",
            "name": current_app.config["SITE_NAME"],
            "url": current_app.config["SITE_URL"],
        },
    }
    return json.dumps(payload, ensure_ascii=False)


def _today_label() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


@tools_bp.route("/api/market-strip")
def api_market_strip():
    payload = get_market_strip_payload()
    return jsonify(payload)


@tools_bp.route("/tools")
def tools_index():
    return render_template(
        "tools/index.html",
        calculators=CALCULATOR_CATALOG,
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/sip-calculator")
def sip_calculator():
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.sip_calculator')}"
    desc = "Free SIP calculator to estimate invested amount, compounded future value, and yearly growth chart. Estimate only."
    return render_template(
        "tools/sip_calculator.html",
        tool_json_ld=_web_app_json_ld("SIP Calculator — TradeApps Hub", desc, page_url),
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/lumpsum-cagr-calculator")
def lumpsum_cagr_calculator():
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.lumpsum_cagr_calculator')}"
    desc = "Free Lumpsum and CAGR calculator for compounding projections and annualized return measurement. Estimate only."
    return render_template(
        "tools/lumpsum_cagr_calculator.html",
        tool_json_ld=_web_app_json_ld("Lumpsum & CAGR Calculator — TradeApps Hub", desc, page_url),
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/margin-calculator")
def margin_calculator():
    rules = get_margin_rules(active_only=True)
    latest = max((str(r["updated_at"])[:10] for r in rules if r.get("updated_at")), default=_today_label())
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.margin_calculator')}"
    desc = "Trading margin and leverage calculator with exchange and segment rules configurable in the directory."
    return render_template(
        "tools/margin_calculator.html",
        margin_rules=rules,
        tool_json_ld=_web_app_json_ld("Margin Calculator — TradeApps Hub", desc, page_url),
        last_updated=latest,
    )


@tools_bp.route("/tools/position-size-calculator")
def position_size_calculator():
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.position_size_calculator')}"
    desc = "Position sizing calculator based on account capital, risk percentage, entry price, and stop-loss level."
    return render_template(
        "tools/position_size_calculator.html",
        tool_json_ld=_web_app_json_ld("Position Size Calculator — TradeApps Hub", desc, page_url),
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/risk-reward-calculator")
def risk_reward_calculator():
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.risk_reward_calculator')}"
    desc = "Risk-reward ratio and break-even win rate calculator for long and short setups. Estimate only."
    return render_template(
        "tools/risk_reward_calculator.html",
        tool_json_ld=_web_app_json_ld("Risk-Reward Calculator — TradeApps Hub", desc, page_url),
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/pivot-point-calculator")
def pivot_point_calculator():
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.pivot_point_calculator')}"
    desc = "Calculate Classic, Fibonacci, and Camarilla support and resistance pivot levels from High, Low, and Close."
    return render_template(
        "tools/pivot_point_calculator.html",
        tool_json_ld=_web_app_json_ld("Pivot Point Calculator — TradeApps Hub", desc, page_url),
        last_updated=_today_label(),
    )


@tools_bp.route("/tools/capital-gains-tax-calculator")
def capital_gains_tax_calculator():
    rules = get_tax_rules(active_only=True)
    rules_by_type = {r["tax_type"]: r for r in rules}
    latest = max((str(r["updated_at"])[:10] for r in rules if r.get("updated_at")), default=_today_label())
    page_url = f"{current_app.config['SITE_URL']}{url_for('tools.capital_gains_tax_calculator')}"
    desc = "Equity capital gains tax estimator for short-term and long-term holding periods using dated admin-configurable rates."
    return render_template(
        "tools/capital_gains_tax_calculator.html",
        tax_rules=rules,
        stcg_rule=rules_by_type.get("STCG"),
        ltcg_rule=rules_by_type.get("LTCG"),
        tool_json_ld=_web_app_json_ld("Equity Capital Gains Tax Estimator — TradeApps Hub", desc, page_url),
        last_updated=latest,
    )


@tools_bp.route("/calendar")
def market_calendar():
    event_type = (request.args.get("type") or "").strip()
    month = (request.args.get("month") or "").strip()
    status = (request.args.get("status") or "").strip()

    events = get_calendar_events(
        event_type=event_type if event_type in ALLOWED_EVENT_TYPES else "",
        month=month,
        status=status if status in ALLOWED_EVENT_STATUSES else "",
    )
    last_updated = get_calendar_last_updated() or _today_label()

    return render_template(
        "calendar.html",
        events=events,
        event_types=ALLOWED_EVENT_TYPES,
        event_statuses=ALLOWED_EVENT_STATUSES,
        event_type_labels=EVENT_TYPE_LABELS,
        selected_type=event_type,
        selected_month=month,
        selected_status=status,
        last_updated=last_updated,
    )


@tools_bp.route("/calendar/<int:event_id>/event.ics")
def download_event_ics(event_id: int):
    event = get_calendar_event_by_id(event_id)
    if not event:
        abort(404)
    ics_text = build_calendar_event_ics(event, current_app.config["SITE_URL"])
    return Response(
        ics_text,
        mimetype="text/calendar; charset=utf-8",
        headers={
            "Content-Disposition": f'attachment; filename="tradeapps-event-{event_id}.ics"',
        },
    )
