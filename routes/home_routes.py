from datetime import datetime, timezone
from flask import Blueprint, Response, current_app, flash, redirect, render_template, request, url_for

from database.repository import (
    create_app_suggestion,
    get_all_categories_with_counts,
    get_applications,
    get_calendar_events,
    get_calendar_last_updated,
    get_popular_searches,
    get_sitemap_entries,
    save_contact_message,
)
from utils.security import rate_limit, require_csrf
from utils.validators import ALLOWED_PLATFORMS, is_valid_email, is_valid_http_url

home_bp = Blueprint("home", __name__)

_CALENDAR_LABELS = {
    "rbi_policy": "RBI Policy",
    "fo_expiry": "F&O Expiry",
    "market_holiday": "Market Holiday",
    "results": "Results",
    "other": "Market Event",
}


@home_bp.route("/")
def index():
    categories = get_all_categories_with_counts()
    featured_apps = get_applications(featured_only=True, sort="popular", limit=6)
    popular_apps = get_applications(sort="popular", limit=8)
    recent_apps = get_applications(sort="recent", limit=4)
    popular_searches = get_popular_searches(limit=6)
    upcoming_events = get_calendar_events(upcoming_only=True, limit=4)
    all_apps_count = len(get_applications(sort="alphabetical"))
    total_apps = sum(c["app_count"] for c in categories) if categories else 0
    return render_template(
        "index.html",
        categories=categories,
        featured_apps=featured_apps,
        popular_apps=popular_apps,
        recent_apps=recent_apps,
        popular_searches=popular_searches,
        upcoming_events=upcoming_events,
        event_type_labels=_CALENDAR_LABELS,
        total_apps_count=all_apps_count or total_apps,
        total_categories_count=len(categories),
    )


@home_bp.route("/about")
def about():
    return render_template("about.html")


@home_bp.route("/contact", methods=["GET", "POST"])
@rate_limit(max_requests=10, window_seconds=300, key_prefix="contact")
def contact():
    if request.method == "POST":
        require_csrf()
        name = (request.form.get("name") or "").strip()
        email = (request.form.get("email") or "").strip()
        subject = (request.form.get("subject") or "").strip()
        message = (request.form.get("message") or "").strip()

        errors = []
        if len(name) < 2 or len(name) > 120:
            errors.append("Please enter your name (2-120 characters).")
        if not is_valid_email(email):
            errors.append("Please provide a valid email address.")
        if len(subject) < 3 or len(subject) > 200:
            errors.append("Please enter a subject (3-200 characters).")
        if len(message) < 10 or len(message) > 3000:
            errors.append("Please enter a message of at least 10 characters.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "contact.html",
                form_data={"name": name, "email": email, "subject": subject, "message": message},
            )

        save_contact_message(name, email, subject, message)
        flash("Thank you for contacting TradeApps Hub. Your message has been received.", "success")
        return redirect(url_for("home.contact"))

    return render_template("contact.html", form_data={})


@home_bp.route("/suggest-app", methods=["GET", "POST"])
@rate_limit(max_requests=8, window_seconds=300, key_prefix="suggest_app")
def suggest_app():
    categories = get_all_categories_with_counts()
    if request.method == "POST":
        require_csrf()
        app_name = (request.form.get("app_name") or "").strip()
        category_name = (request.form.get("category_name") or "").strip()
        official_website = (request.form.get("official_website") or "").strip()
        platforms = ", ".join(request.form.getlist("platforms"))
        description = (request.form.get("description") or "").strip()
        submitter_email = (request.form.get("submitter_email") or "").strip()

        errors = []
        if len(app_name) < 2 or len(app_name) > 150:
            errors.append("Application name must be between 2 and 150 characters.")
        if not category_name:
            errors.append("Please select or enter a category.")
        if not is_valid_http_url(official_website):
            errors.append("Official website must be a valid HTTP or HTTPS URL.")
        if len(description) < 15 or len(description) > 2000:
            errors.append("Description must be at least 15 characters.")
        if submitter_email and not is_valid_email(submitter_email):
            errors.append("Please enter a valid email address or leave it blank.")

        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "suggest_app.html",
                categories=categories,
                platforms=ALLOWED_PLATFORMS,
                form_data={
                    "app_name": app_name,
                    "category_name": category_name,
                    "official_website": official_website,
                    "platforms": request.form.getlist("platforms"),
                    "description": description,
                    "submitter_email": submitter_email,
                },
            ), 400

        create_app_suggestion(
            app_name=app_name,
            category_name=category_name,
            official_website=official_website,
            platforms=platforms,
            description=description,
            submitter_email=submitter_email,
        )
        flash("Thank you! Your application suggestion has been queued for editorial review.", "success")
        return redirect(url_for("home.suggest_app"))

    return render_template(
        "suggest_app.html",
        categories=categories,
        platforms=ALLOWED_PLATFORMS,
        form_data={},
    )


@home_bp.route("/privacy-policy")
def privacy():
    return render_template("privacy.html")


@home_bp.route("/terms")
def terms():
    return render_template("terms.html")


@home_bp.route("/disclaimer")
def disclaimer():
    return render_template("disclaimer.html")


@home_bp.route("/favorites")
def favorites():
    return render_template("favorites.html")


@home_bp.route("/robots.txt")
def robots_txt():
    site_url = current_app.config["SITE_URL"]
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: {site_url}/sitemap.xml",
    ]
    return Response("\n".join(lines) + "\n", mimetype="text/plain")


@home_bp.route("/ads.txt")
def ads_txt():
    pub_id = current_app.config.get("ADSENSE_PUBLISHER_ID", "ca-pub-XXXXXXXXXXXXXXXX")
    if pub_id.startswith("ca-"):
        pub_id = pub_id[3:]
    content = (
        "# Google AdSense ads.txt for TradeApps Hub\n"
        "# Replace pub-XXXXXXXXXXXXXXXX with your verified Google AdSense publisher ID\n"
        f"google.com, {pub_id}, DIRECT, f08c47fec0942fa0\n"
    )
    return Response(content, mimetype="text/plain")


@home_bp.route("/sitemap.xml")
def sitemap_xml():
    site_url = current_app.config["SITE_URL"]
    entries = get_sitemap_entries()
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cal_lastmod = get_calendar_last_updated() or today_str
    xml_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    static_paths = [
        ("/", today_str),
        ("/categories", today_str),
        ("/applications", today_str),
        ("/compare", today_str),
        ("/finder", today_str),
        ("/tools", today_str),
        ("/tools/sip-calculator", today_str),
        ("/tools/lumpsum-cagr-calculator", today_str),
        ("/tools/margin-calculator", today_str),
        ("/tools/position-size-calculator", today_str),
        ("/tools/risk-reward-calculator", today_str),
        ("/tools/pivot-point-calculator", today_str),
        ("/tools/capital-gains-tax-calculator", today_str),
        ("/calendar", cal_lastmod),
        ("/suggest-app", today_str),
        ("/favorites", today_str),
        ("/about", today_str),
        ("/contact", today_str),
        ("/privacy-policy", today_str),
        ("/terms", today_str),
        ("/disclaimer", today_str),
    ]
    for path, lastmod in static_paths:
        xml_parts.append(
            f"  <url><loc>{site_url}{path}</loc><lastmod>{lastmod}</lastmod><changefreq>weekly</changefreq></url>"
        )

    for cat in entries.get("categories", []):
        cat_lastmod = str(cat.get("created_at") or today_str)[:10]
        xml_parts.append(
            f"  <url><loc>{site_url}/categories/{cat['slug']}</loc><lastmod>{cat_lastmod}</lastmod><changefreq>weekly</changefreq></url>"
        )

    for app_item in entries.get("applications", []):
        app_lastmod = str(app_item.get("updated_at") or today_str)[:10]
        xml_parts.append(
            f"  <url><loc>{site_url}/applications/{app_item['slug']}</loc><lastmod>{app_lastmod}</lastmod><changefreq>weekly</changefreq></url>"
        )

    xml_parts.append("</urlset>")
    return Response("\n".join(xml_parts), mimetype="application/xml")
