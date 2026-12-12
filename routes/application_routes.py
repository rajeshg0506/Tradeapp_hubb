from email.message import EmailMessage
import hashlib
import secrets
import smtplib
import time

from flask import Blueprint, abort, current_app, flash, jsonify, redirect, render_template, request, session, url_for

from database.repository import (
    add_review_helpful_vote,
    create_app_review,
    create_broken_link_report,
    get_all_categories_with_counts,
    get_application_by_id,
    get_application_by_slug,
    get_applications,
    get_applications_by_ids,
    get_approved_reviews_for_app,
    get_popular_searches,
    get_related_applications,
    get_review_rating_breakdown,
    has_existing_review_for_email,
    increment_app_click,
    increment_app_view,
    paginate_items,
    record_search_query,
    verify_review_by_token,
)
from utils.finder import recommend_applications
from utils.security import (
    get_client_ip,
    rate_limit,
    require_csrf,
    require_csrf_or_same_origin,
    should_count_engagement,
)
from utils.validators import (
    ALLOWED_PLATFORMS,
    ALLOWED_PRICING_MODELS,
    ALLOWED_REGIONS,
    is_valid_email,
    is_valid_http_url,
)

application_bp = Blueprint("application", __name__)


def _send_review_verification_email(to_email: str, app_name: str, verify_url: str) -> bool:
    """Send magic verification link via SMTP if configured; log safely otherwise."""
    host = current_app.config.get("SMTP_HOST")
    if not host:
        current_app.logger.info("Review verification link generated for %s (%s): %s", to_email, app_name, verify_url)
        return False

    msg = EmailMessage()
    msg["Subject"] = f"Verify your TradeApps Hub review for {app_name}"
    msg["From"] = current_app.config.get("SMTP_FROM", "no-reply@tradeappshub.example")
    msg["To"] = to_email
    msg.set_content(
        f"Hello,\n\nClick the link below to verify your email address for your review of {app_name}:\n\n{verify_url}\n\n"
        "If you did not submit this review, you can ignore this message."
    )
    try:
        with smtplib.SMTP(host, int(current_app.config.get("SMTP_PORT", 587)), timeout=10) as server:
            server.starttls()
            user = current_app.config.get("SMTP_USER")
            pw = current_app.config.get("SMTP_PASSWORD")
            if user and pw:
                server.login(user, pw)
            server.send_message(msg)
        return True
    except Exception as exc:
        current_app.logger.warning("Failed to send review verification email via SMTP: %s", exc)
        return False


def _parse_filter_args(args):
    return {
        "search": (args.get("q") or "").strip(),
        "category_slug": (args.get("category") or "").strip(),
        "platform": (args.get("platform") or "").strip(),
        "pricing_model": (args.get("pricing") or "").strip(),
        "region": (args.get("region") or "").strip(),
        "api_available": args.get("api") == "1",
        "algo_support": args.get("algo") == "1",
        "broker_type": (args.get("broker") or "").strip(),
        "verified_only": args.get("verified") == "1",
        "beginner_friendly": args.get("beginner") == "1",
        "open_source": args.get("open_source") == "1",
        "sort": (args.get("sort") or "popular").strip(),
    }


@application_bp.route("/applications")
def applications_list():
    filters = _parse_filter_args(request.args)
    if filters["search"]:
        try:
            record_search_query(filters["search"])
        except Exception:
            pass

    page_raw = (request.args.get("page") or "1").strip()
    page = int(page_raw) if page_raw.isdigit() else 1

    all_apps = get_applications(**filters)
    paged = paginate_items(all_apps, page=page, per_page=12)

    categories = get_all_categories_with_counts(
        platform=filters["platform"],
        search=filters["search"],
        pricing_model=filters["pricing_model"],
        region=filters["region"],
        api_available=filters["api_available"],
        algo_support=filters["algo_support"],
        broker_type=filters["broker_type"],
        verified_only=filters["verified_only"],
        beginner_friendly=filters["beginner_friendly"],
        open_source=filters["open_source"],
    )

    active_category = None
    if filters["category_slug"]:
        active_category = next((c for c in categories if c["slug"] == filters["category_slug"]), None)

    return render_template(
        "applications.html",
        applications=paged["items"],
        pagination=paged,
        active_category=active_category,
        categories=categories,
        popular_searches=get_popular_searches(limit=6),
        selected_category=filters["category_slug"],
        selected_platform=filters["platform"],
        selected_pricing=filters["pricing_model"],
        selected_region=filters["region"],
        selected_broker=filters["broker_type"],
        selected_api=filters["api_available"],
        selected_algo=filters["algo_support"],
        selected_verified=filters["verified_only"],
        selected_beginner=filters["beginner_friendly"],
        selected_open_source=filters["open_source"],
        selected_sort=filters["sort"],
        search_query=filters["search"],
        platforms=ALLOWED_PLATFORMS,
        pricing_models=ALLOWED_PRICING_MODELS,
        regions=ALLOWED_REGIONS,
        page_title=active_category["category_name"] if active_category else "All Trading Applications",
        page_description="Browse, filter, and download official trading applications across stocks, forex, crypto, options, and analytics.",
    )


@application_bp.route("/applications/<slug>")
def application_detail(slug: str):
    """Read-only details page (never mutates database on GET)."""
    app_item = get_application_by_slug(slug)
    if not app_item:
        abort(404)

    related_apps = get_related_applications(app_item["app_id"], app_item["category_id"], limit=4)
    reviews = get_approved_reviews_for_app(app_item["app_id"])
    rating_breakdown = get_review_rating_breakdown(reviews)

    features_list = [line.strip() for line in (app_item.get("features") or "").splitlines() if line.strip()]
    advantages_list = [line.strip() for line in (app_item.get("advantages") or "").splitlines() if line.strip()]
    limitations_list = [line.strip() for line in (app_item.get("limitations") or "").splitlines() if line.strip()]

    return render_template(
        "app_details.html",
        app=app_item,
        features_list=features_list,
        advantages_list=advantages_list,
        limitations_list=limitations_list,
        reviews=reviews,
        rating_breakdown=rating_breakdown,
        show_aggregate_rating=len(reviews) >= 5,
        form_rendered_at=int(time.time()),
        related_apps=related_apps,
    )


@application_bp.route("/applications/<slug>/report", methods=["POST"])
@rate_limit(max_requests=8, window_seconds=300, key_prefix="report_issue")
def report_app_issue(slug: str):
    require_csrf()
    app_item = get_application_by_slug(slug)
    if not app_item:
        abort(404)

    issue_type = (request.form.get("issue_type") or "Broken Link").strip()[:80]
    reported_url = (request.form.get("reported_url") or "").strip()
    details = (request.form.get("details") or "").strip()
    reporter_email = (request.form.get("reporter_email") or "").strip()

    if len(details) < 10:
        flash("Please provide at least 10 characters describing the issue.", "danger")
        return redirect(url_for("application.application_detail", slug=slug))
    if reported_url and not is_valid_http_url(reported_url):
        flash("Reported URL must be a valid HTTP or HTTPS link.", "danger")
        return redirect(url_for("application.application_detail", slug=slug))
    if reporter_email and not is_valid_email(reporter_email):
        flash("Please provide a valid email address or leave it blank.", "danger")
        return redirect(url_for("application.application_detail", slug=slug))

    create_broken_link_report(
        app_id=app_item["app_id"],
        reported_url=reported_url or app_item["official_website"],
        issue_type=issue_type,
        details=details,
        reporter_email=reporter_email,
    )
    flash("Thank you. Your link/information report has been submitted for admin review.", "success")
    return redirect(url_for("application.application_detail", slug=slug))


@application_bp.route("/applications/<slug>/review", methods=["POST"])
@rate_limit(max_requests=6, window_seconds=300, key_prefix="submit_review")
def submit_app_review(slug: str):
    require_csrf()
    app_item = get_application_by_slug(slug)
    if not app_item:
        abort(404)

    # Honeypot anti-bot check
    if (request.form.get("website_hp") or "").strip():
        flash("Unable to process submission.", "danger")
        return redirect(url_for("application.application_detail", slug=slug)), 400

    # Time-based anti-bot check (must take at least 3 seconds, not older than 2 hours)
    rendered_raw = (request.form.get("form_rendered_at") or "").strip()
    if not rendered_raw.isdigit():
        flash("Invalid form timestamp. Please reload the page and try again.", "danger")
        return redirect(url_for("application.application_detail", slug=slug)), 400
    elapsed = int(time.time()) - int(rendered_raw)
    if elapsed < 3 or elapsed > 7200:
        flash("Please spend a few seconds completing your review before submitting.", "warning")
        return redirect(url_for("application.application_detail", slug=slug)), 400

    author_name = (request.form.get("author_name") or "").strip()
    reviewer_email = (request.form.get("reviewer_email") or "").strip().lower()
    rating_raw = (request.form.get("rating") or "5").strip()
    title = (request.form.get("title") or "").strip()
    review_text = (request.form.get("review_text") or "").strip()

    if (
        len(author_name) < 2
        or not is_valid_email(reviewer_email)
        or len(title) < 3
        or len(review_text) < 10
        or not rating_raw.isdigit()
    ):
        flash("Please enter your name, a valid email, rating, headline, and at least 10 characters.", "danger")
        return redirect(url_for("application.application_detail", slug=slug)), 400

    if has_existing_review_for_email(app_item["app_id"], reviewer_email):
        flash("Only one review per email address is allowed for each application.", "warning")
        return redirect(url_for("application.application_detail", slug=slug)), 409

    token = secrets.token_urlsafe(32)
    create_app_review(
        app_id=app_item["app_id"],
        author_name=author_name[:100],
        reviewer_email=reviewer_email[:150],
        rating=int(rating_raw),
        title=title[:150],
        review_text=review_text[:2000],
        verification_token=token,
    )

    verify_url = f"{current_app.config['SITE_URL']}{url_for('application.verify_review_email', token=token)}"
    sent = _send_review_verification_email(reviewer_email, app_item["app_name"], verify_url)
    if sent:
        flash("Review saved! Please check your email for the verification link before moderation.", "success")
    elif current_app.config.get("DEBUG") or current_app.config.get("TESTING"):
        flash(
            f"SMTP not configured in dev mode. Verify your review via: {url_for('application.verify_review_email', token=token)}",
            "info",
        )
    else:
        flash("Review saved! Follow the verification link sent to your email before moderation.", "success")
    return redirect(url_for("application.application_detail", slug=slug))


@application_bp.route("/reviews/verify/<token>")
def verify_review_email(token: str):
    verified = verify_review_by_token(token)
    if not verified:
        flash("Invalid or expired review verification link.", "warning")
        return redirect(url_for("home.index"))
    flash(
        f"Email verified for your review of {verified['app_name']}. It is now awaiting moderator approval.",
        "success",
    )
    return redirect(url_for("application.application_detail", slug=verified["app_slug"]))


@application_bp.route("/reviews/<int:review_id>/helpful", methods=["POST"])
@rate_limit(max_requests=20, window_seconds=300, key_prefix="helpful_vote")
def vote_review_helpful(review_id: int):
    require_csrf()
    if "_tah_visitor_id" not in session:
        session["_tah_visitor_id"] = secrets.token_hex(12)
    voter_seed = f"{session['_tah_visitor_id']}:{get_client_ip()}"
    voter_hash = hashlib.sha256(voter_seed.encode("utf-8")).hexdigest()
    added, app_slug = add_review_helpful_vote(review_id, voter_hash)
    if not app_slug:
        abort(404)
    if added:
        flash("Marked review as helpful.", "success")
    else:
        flash("You have already voted on this review.", "info")
    return redirect(url_for("application.application_detail", slug=app_slug))


@application_bp.route("/api/track-view/<int:app_id>", methods=["POST"])
@rate_limit(max_requests=30, window_seconds=60, key_prefix="track_view")
def api_track_view(app_id: int):
    """Deduplicated view counter protected by CSRF/same-origin and rate limiting."""
    require_csrf_or_same_origin()
    app_item = get_application_by_id(app_id)
    if not app_item:
        return jsonify({"ok": False}), 404
    counted = False
    if should_count_engagement("view", app_id, ttl_seconds=1800):
        increment_app_view(app_id)
        counted = True
    return jsonify({"ok": True, "counted": counted})


@application_bp.route("/api/track-click/<int:app_id>", methods=["POST"])
@rate_limit(max_requests=20, window_seconds=60, key_prefix="track_click")
def api_track_click(app_id: int):
    """Deduplicated outbound click counter protected by CSRF/same-origin and rate limiting."""
    require_csrf_or_same_origin()
    app_item = get_application_by_id(app_id)
    if not app_item:
        return jsonify({"ok": False}), 404
    counted = False
    if should_count_engagement("click", app_id, ttl_seconds=1800):
        increment_app_click(app_id)
        counted = True
    return jsonify({"ok": True, "counted": counted})


@application_bp.route("/go/<int:app_id>/<target>")
@rate_limit(max_requests=20, window_seconds=60, key_prefix="go_redirect")
def outbound_redirect(app_id: int, target: str):
    """Track deduped outbound official clicks safely without allowing open redirects."""
    app_item = get_application_by_id(app_id)
    if not app_item:
        abort(404)

    destination = None
    if target == "website":
        destination = app_item["official_website"]
    elif target == "api" and app_item.get("api_docs_url"):
        destination = app_item["api_docs_url"]
    elif target == "primary":
        destination = app_item["primary_download_url"]
    else:
        for dl in app_item.get("downloads", []):
            if dl["platform"].lower() == target.lower():
                destination = dl["download_url"]
                break

    if not destination or not is_valid_http_url(destination):
        abort(404)

    if should_count_engagement("click", app_id, ttl_seconds=1800):
        increment_app_click(app_id)
    return redirect(destination)


@application_bp.route("/compare")
def compare_applications():
    raw_ids = (request.args.get("ids") or "").strip()
    ids = [int(x) for x in raw_ids.split(",") if x.strip().isdigit()][:4]
    selected_apps = get_applications_by_ids(ids) if ids else []
    all_apps = get_applications(sort="alphabetical")
    return render_template("compare.html", compared_apps=selected_apps, all_apps=all_apps)


@application_bp.route("/finder", methods=["GET", "POST"])
def platform_finder():
    categories = get_all_categories_with_counts()
    recommendations = None
    criteria = {
        "experience": "beginner",
        "category": "",
        "platform": "",
        "budget": "any",
        "features": [],
        "api_need": "not_needed",
        "market": "",
    }

    if request.method == "POST" or request.args.get("run") == "1":
        src = request.form if request.method == "POST" else request.args
        criteria = {
            "experience": (src.get("experience") or "beginner").strip(),
            "category": (src.get("category") or "").strip(),
            "platform": (src.get("platform") or "").strip(),
            "budget": (src.get("budget") or "any").strip(),
            "features": src.getlist("features") if hasattr(src, "getlist") else [],
            "api_need": (src.get("api_need") or "not_needed").strip(),
            "market": (src.get("market") or "").strip(),
        }
        all_apps = get_applications(sort="popular", fuzzy=False)
        recommendations = recommend_applications(
            apps=all_apps,
            experience=criteria["experience"],
            category_slug=criteria["category"],
            platform=criteria["platform"],
            budget=criteria["budget"],
            required_features=criteria["features"],
            api_need=criteria["api_need"],
            market=criteria["market"],
            limit=6,
        )

    return render_template(
        "finder.html",
        categories=categories,
        platforms=ALLOWED_PLATFORMS,
        regions=ALLOWED_REGIONS,
        criteria=criteria,
        recommendations=recommendations,
    )


@application_bp.route("/api/applications/search")
def api_search_applications():
    filters = _parse_filter_args(request.args)
    limit_arg = request.args.get("limit")
    limit = int(limit_arg) if (limit_arg and limit_arg.isdigit()) else None
    page_raw = (request.args.get("page") or "1").strip()
    page = int(page_raw) if page_raw.isdigit() else 1

    if filters["search"] and not limit:
        try:
            record_search_query(filters["search"])
        except Exception:
            pass

    all_apps = get_applications(**filters, limit=limit)
    if limit is not None:
        items = all_apps
        paged = {"items": items, "total": len(items), "page": 1, "per_page": limit, "total_pages": 1}
    else:
        paged = paginate_items(all_apps, page=page, per_page=12)
        items = paged["items"]

    categories = get_all_categories_with_counts(
        platform=filters["platform"],
        search=filters["search"],
        pricing_model=filters["pricing_model"],
        region=filters["region"],
        api_available=filters["api_available"],
        algo_support=filters["algo_support"],
        broker_type=filters["broker_type"],
        verified_only=filters["verified_only"],
        beginner_friendly=filters["beginner_friendly"],
        open_source=filters["open_source"],
    )

    html = render_template("partials/app_grid.html", applications=items, pagination=paged if limit is None else None)
    return jsonify(
        {
            "count": paged["total"],
            "page": paged["page"],
            "total_pages": paged["total_pages"],
            "html": html,
            "categories": [
                {
                    "slug": c["slug"],
                    "category_name": c["category_name"],
                    "app_count": c["app_count"],
                }
                for c in categories
            ],
            "applications": [
                {
                    "app_id": a["app_id"],
                    "app_name": a["app_name"],
                    "slug": a["slug"],
                    "category_name": a["category_name"],
                    "category_slug": a["category_slug"],
                    "description": a["description"],
                    "publisher": a.get("publisher"),
                    "pricing_model": a.get("pricing_model"),
                    "region": a.get("region"),
                    "platforms": a["platforms"],
                    "official_website": a["official_website"],
                    "primary_download_url": a["primary_download_url"],
                    "verification_status": a["display_verification_status"],
                    "featured": bool(a["featured"]),
                }
                for a in items
            ],
        }
    )


@application_bp.route("/api/search/suggestions")
def api_search_suggestions():
    q = (request.args.get("q") or "").strip()
    popular = get_popular_searches(limit=6)
    suggestions = []
    if len(q) >= 2:
        matched = get_applications(search=q, sort="popular", limit=5)
        suggestions = [
            {
                "app_name": a["app_name"],
                "slug": a["slug"],
                "category_name": a["category_name"],
                "pricing_model": a.get("pricing_model") or "Free",
                "platforms": a["platforms"],
            }
            for a in matched
        ]
    return jsonify({"suggestions": suggestions, "popular_searches": popular})


@application_bp.route("/api/favorites")
def api_favorites():
    raw_ids = (request.args.get("ids") or "").strip()
    ids = [int(x) for x in raw_ids.split(",") if x.strip().isdigit()]
    apps = get_applications_by_ids(ids[:50])
    html = render_template("partials/app_grid.html", applications=apps)
    return jsonify({"count": len(apps), "html": html})
