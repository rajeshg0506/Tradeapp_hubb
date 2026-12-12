import csv
from datetime import date, datetime, timezone
import io
import os
import secrets
from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.utils import secure_filename

from database.repository import (
    ALLOWED_EVENT_STATUSES,
    ALLOWED_EVENT_TYPES,
    create_application,
    create_calendar_event,
    create_category,
    delete_application,
    delete_calendar_event,
    delete_category,
    delete_margin_rule,
    delete_review,
    delete_tax_rule,
    get_ad_placements,
    get_admin_activity_logs,
    get_admin_by_id,
    get_admin_by_username,
    get_all_categories_with_counts,
    get_all_reviews,
    get_app_suggestion_by_id,
    get_app_suggestions,
    get_application_by_id,
    get_applications,
    get_broken_link_reports,
    get_calendar_events,
    get_category_by_id,
    get_dashboard_stats,
    get_margin_rules,
    get_popular_searches,
    get_recent_contact_messages,
    get_tax_rules,
    is_admin_locked,
    log_admin_action,
    record_admin_login_failure,
    reset_admin_login_failures,
    set_application_featured,
    update_ad_placement,
    update_admin_totp,
    update_app_suggestion_status,
    update_application,
    update_application_verification,
    update_broken_link_report_status,
    update_calendar_event,
    update_category,
    update_review_status,
    upsert_calendar_event,
    upsert_margin_rule,
    upsert_tax_rule,
    verify_admin_credentials,
)
from utils.security import admin_required, get_client_ip, rate_limit, require_csrf
from utils.totp import generate_totp_secret, get_totp_uri, verify_totp
from utils.validators import (
    ALLOWED_PLATFORMS,
    ALLOWED_PRICING_MODELS,
    ALLOWED_REGIONS,
    ALLOWED_VERIFICATION_STATUSES,
    allowed_logo_file,
    check_live_url,
    is_valid_http_url,
    sanitize_svg_bytes,
)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _audit(action: str, target_type: str = "", target_id: int | None = None, details: str = "") -> None:
    try:
        log_admin_action(
            admin_id=session.get("admin_id"),
            admin_username=session.get("admin_username") or "unknown",
            action=action,
            target_type=target_type,
            target_id=target_id,
            details=details,
            ip_address=get_client_ip(),
        )
    except Exception:
        current_app.logger.exception("Failed to write admin activity log")


def _save_uploaded_logo(file_storage) -> tuple[str | None, str | None]:
    """Validate and save an uploaded logo file securely, sanitizing SVG uploads."""
    if not file_storage or not file_storage.filename:
        return None, None

    if not allowed_logo_file(file_storage.filename, current_app.config["ALLOWED_LOGO_EXTENSIONS"]):
        return None, "Invalid logo format. Allowed: PNG, JPG, JPEG, WEBP, SVG."

    clean_name = secure_filename(file_storage.filename)
    ext = clean_name.rsplit(".", 1)[1].lower()
    unique_name = f"{secrets.token_hex(8)}-{clean_name[:40]}"
    if not unique_name.lower().endswith(f".{ext}"):
        unique_name = f"{unique_name}.{ext}"

    save_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)
    if ext == "svg":
        raw_bytes = file_storage.read()
        cleaned_bytes, svg_err = sanitize_svg_bytes(raw_bytes)
        if svg_err or cleaned_bytes is None:
            return None, svg_err or "Invalid SVG file."
        with open(save_path, "wb") as f:
            f.write(cleaned_bytes)
    else:
        file_storage.save(save_path)
    return unique_name, None


def _extract_application_form(existing_logo: str = "default-app.svg"):
    """Parse and validate add/edit application form fields."""
    app_name = (request.form.get("app_name") or "").strip()
    category_id_raw = (request.form.get("category_id") or "").strip()
    description = (request.form.get("description") or "").strip()
    detailed_description = (request.form.get("detailed_description") or "").strip()
    features = (request.form.get("features") or "").strip()
    advantages = (request.form.get("advantages") or "").strip()
    limitations = (request.form.get("limitations") or "").strip()
    important_notice = (request.form.get("important_notice") or "").strip()
    official_website = (request.form.get("official_website") or "").strip()
    official_source_url = (request.form.get("official_source_url") or "").strip()
    fee_source_url = (request.form.get("fee_source_url") or "").strip()
    regulatory_source_url = (request.form.get("regulatory_source_url") or "").strip()
    publisher = (request.form.get("publisher") or "").strip()
    pricing_model = (request.form.get("pricing_model") or "Free").strip()
    region = (request.form.get("region") or "Global").strip()

    brokerage_charges = (request.form.get("brokerage_charges") or "").strip()
    account_opening_charges = (request.form.get("account_opening_charges") or "").strip()
    amc_charges = (request.form.get("amc_charges") or "").strip()
    supported_markets = (request.form.get("supported_markets") or "").strip()
    trading_segments = (request.form.get("trading_segments") or "").strip()
    charting_features = (request.form.get("charting_features") or "").strip()
    technical_indicators = (request.form.get("technical_indicators") or "").strip()
    customer_support = (request.form.get("customer_support") or "").strip()
    regulatory_info = (request.form.get("regulatory_info") or "").strip()
    api_docs_url = (request.form.get("api_docs_url") or "").strip()

    algo_support = request.form.get("algo_support") == "on"
    api_available = request.form.get("api_available") == "on"
    is_broker = request.form.get("is_broker") == "on"
    beginner_friendly = request.form.get("beginner_friendly") == "on"
    open_source = request.form.get("open_source") == "on"
    featured = request.form.get("featured") == "on"

    verification_status = (request.form.get("verification_status") or "pending").strip()
    verification_expiry = (request.form.get("verification_expiry") or "").strip()
    verification_notes = (request.form.get("verification_notes") or "").strip()
    extra_category_ids = [
        int(cid) for cid in request.form.getlist("extra_categories") if str(cid).isdigit()
    ]

    downloads: dict[str, str] = {}
    for platform in ALLOWED_PLATFORMS:
        url = (request.form.get(f"download_{platform}") or "").strip()
        if url:
            downloads[platform] = url

    errors: list[str] = []
    if len(app_name) < 2 or len(app_name) > 150:
        errors.append("Application name must be between 2 and 150 characters.")
    if not category_id_raw.isdigit():
        errors.append("Please select a valid primary category.")
    if len(description) < 10:
        errors.append("Short description must be at least 10 characters.")
    if not is_valid_http_url(official_website):
        errors.append("Official website must be a valid HTTP or HTTPS URL.")
    for label, u in (
        ("Official source URL", official_source_url),
        ("Fee source URL", fee_source_url),
        ("Regulatory source URL", regulatory_source_url),
        ("API documentation URL", api_docs_url),
    ):
        if u and not is_valid_http_url(u):
            errors.append(f"{label} must be a valid HTTP or HTTPS URL.")

    for platform, url in downloads.items():
        if not is_valid_http_url(url):
            errors.append(f"{platform} download link must be a valid HTTP or HTTPS URL.")

    if verification_status not in ALLOWED_VERIFICATION_STATUSES:
        verification_status = "pending"

    last_checked_at = None
    if verification_status == "verified":
        if request.form.get("confirm_verified") != "1":
            errors.append(
                "To set status to 'Verified', please confirm manual source verification."
            )
        else:
            last_checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    logo_filename = existing_logo or "default-app.svg"
    uploaded = request.files.get("logo_file")
    if uploaded and uploaded.filename:
        saved_logo, upload_err = _save_uploaded_logo(uploaded)
        if upload_err:
            errors.append(upload_err)
        elif saved_logo:
            logo_filename = saved_logo

    data = {
        "app_name": app_name,
        "category_id": int(category_id_raw) if category_id_raw.isdigit() else 0,
        "description": description,
        "detailed_description": detailed_description,
        "features": features,
        "advantages": advantages,
        "limitations": limitations,
        "important_notice": important_notice,
        "logo": logo_filename,
        "official_website": official_website,
        "official_source_url": official_source_url or official_website,
        "fee_source_url": fee_source_url,
        "regulatory_source_url": regulatory_source_url,
        "publisher": publisher,
        "pricing_model": pricing_model,
        "region": region,
        "brokerage_charges": brokerage_charges,
        "account_opening_charges": account_opening_charges,
        "amc_charges": amc_charges,
        "supported_markets": supported_markets,
        "trading_segments": trading_segments,
        "charting_features": charting_features,
        "technical_indicators": technical_indicators,
        "algo_support": algo_support,
        "api_available": api_available,
        "api_docs_url": api_docs_url,
        "is_broker": is_broker,
        "beginner_friendly": beginner_friendly,
        "open_source": open_source,
        "customer_support": customer_support,
        "regulatory_info": regulatory_info,
        "featured": featured,
        "verification_status": verification_status,
        "verification_expiry": verification_expiry,
        "verification_notes": verification_notes,
        "last_checked_at": last_checked_at,
        "downloads": downloads,
        "extra_category_ids": extra_category_ids,
    }
    return data, errors


@admin_bp.route("/login", methods=["GET", "POST"])
@rate_limit(max_requests=10, window_seconds=300, key_prefix="admin_login")
def login():
    if session.get("admin_id"):
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":
        require_csrf()
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        existing_user = get_admin_by_username(username)
        if existing_user and is_admin_locked(existing_user):
            flash("Account temporarily locked due to repeated failed attempts. Please try again later.", "danger")
            return render_template("admin/login.html", username=username), 423

        admin = verify_admin_credentials(username, password)
        if not admin:
            if existing_user:
                attempts, locked = record_admin_login_failure(existing_user["admin_id"])
                log_admin_action(
                    existing_user["admin_id"],
                    username,
                    "admin_login_failed",
                    "admin",
                    existing_user["admin_id"],
                    f"Attempt {attempts}; locked={locked}",
                    get_client_ip(),
                )
                if locked:
                    flash("Too many failed login attempts. Account locked for 15 minutes.", "danger")
                    return render_template("admin/login.html", username=username), 423
            flash("Invalid username or password.", "danger")
            return render_template("admin/login.html", username=username), 401

        reset_admin_login_failures(admin["admin_id"])
        next_url = request.args.get("next") or ""

        # If TOTP 2FA is enabled, require second step before issuing admin session
        if admin.get("totp_enabled") and admin.get("totp_secret"):
            session.clear()
            session["pending_2fa_admin_id"] = admin["admin_id"]
            session["pending_2fa_next"] = next_url if next_url.startswith("/admin") else ""
            return redirect(url_for("admin.login_2fa"))

        session.clear()
        session["admin_id"] = admin["admin_id"]
        session["admin_username"] = admin["username"]
        _audit("admin_login", "admin", admin["admin_id"], "Successful admin login")
        flash(f"Welcome back, {admin['username']}.", "success")
        if next_url.startswith("/admin"):
            return redirect(next_url)
        return redirect(url_for("admin.dashboard"))

    return render_template("admin/login.html", username="")


@admin_bp.route("/login/2fa", methods=["GET", "POST"])
@rate_limit(max_requests=10, window_seconds=300, key_prefix="admin_2fa")
def login_2fa():
    pending_id = session.get("pending_2fa_admin_id")
    if not pending_id:
        return redirect(url_for("admin.login"))

    admin = get_admin_by_id(int(pending_id))
    if not admin or not admin.get("totp_enabled"):
        session.clear()
        return redirect(url_for("admin.login"))

    if is_admin_locked(admin):
        session.clear()
        flash("Account temporarily locked due to repeated failed attempts.", "danger")
        return redirect(url_for("admin.login")), 423

    if request.method == "POST":
        require_csrf()
        code = (request.form.get("totp_code") or "").strip()
        if verify_totp(admin["totp_secret"], code):
            reset_admin_login_failures(admin["admin_id"])
            next_url = session.get("pending_2fa_next") or ""
            session.clear()
            session["admin_id"] = admin["admin_id"]
            session["admin_username"] = admin["username"]
            _audit("admin_login_2fa", "admin", admin["admin_id"], "Successful TOTP 2FA verification")
            flash(f"Welcome back, {admin['username']}.", "success")
            return redirect(next_url or url_for("admin.dashboard"))

        attempts, locked = record_admin_login_failure(admin["admin_id"])
        log_admin_action(
            admin["admin_id"],
            admin["username"],
            "admin_2fa_failed",
            "admin",
            admin["admin_id"],
            f"2FA attempt {attempts}; locked={locked}",
            get_client_ip(),
        )
        if locked:
            session.clear()
            flash("Too many failed 2FA attempts. Account locked for 15 minutes.", "danger")
            return redirect(url_for("admin.login")), 423
        flash("Invalid 6-digit authenticator code.", "danger")
        return render_template("admin/login_2fa.html"), 401

    return render_template("admin/login_2fa.html")


@admin_bp.route("/security", methods=["GET", "POST"])
@admin_required
def security_settings():
    admin = get_admin_by_id(int(session["admin_id"]))
    if not admin:
        session.clear()
        return redirect(url_for("admin.login"))

    if request.method == "POST":
        require_csrf()
        action = request.form.get("action") or ""
        if action == "generate":
            secret = generate_totp_secret()
            session["pending_totp_setup_secret"] = secret
            flash("Generated a new 2FA secret. Scan or enter it in your authenticator app and confirm with a code.", "info")
            return redirect(url_for("admin.security_settings"))
        elif action == "enable":
            secret = session.get("pending_totp_setup_secret") or ""
            code = (request.form.get("totp_code") or "").strip()
            if not secret or not verify_totp(secret, code):
                flash("Invalid 6-digit verification code. 2FA was not enabled.", "danger")
            else:
                update_admin_totp(admin["admin_id"], secret, True)
                session.pop("pending_totp_setup_secret", None)
                _audit("enable_2fa", "admin", admin["admin_id"], "Enabled TOTP 2FA")
                flash("Two-factor authentication (TOTP) is now enabled.", "success")
            return redirect(url_for("admin.security_settings"))
        elif action == "disable":
            code = (request.form.get("totp_code") or "").strip()
            if admin.get("totp_enabled") and verify_totp(admin["totp_secret"], code):
                update_admin_totp(admin["admin_id"], None, False)
                _audit("disable_2fa", "admin", admin["admin_id"], "Disabled TOTP 2FA")
                flash("Two-factor authentication has been disabled.", "info")
            else:
                flash("Enter a valid current 6-digit code to disable 2FA.", "danger")
            return redirect(url_for("admin.security_settings"))

    pending_secret = session.get("pending_totp_setup_secret")
    otpauth_uri = get_totp_uri(admin["username"], pending_secret) if pending_secret else None
    return render_template(
        "admin/security.html",
        admin=admin,
        pending_secret=pending_secret,
        otpauth_uri=otpauth_uri,
    )


@admin_bp.route("/logout", methods=["POST"])
@admin_required
def logout():
    require_csrf()
    _audit("admin_logout", "admin", session.get("admin_id"), "Admin signed out")
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("admin.login"))


@admin_bp.route("/")
@admin_required
def dashboard():
    stats = get_dashboard_stats()
    categories = get_all_categories_with_counts()
    recent_apps = get_applications(sort="recent", limit=6)
    top_apps = get_applications(sort="popular", limit=6)
    recent_messages = get_recent_contact_messages(limit=5)
    popular_searches = get_popular_searches(limit=6)
    return render_template(
        "admin/dashboard.html",
        stats=stats,
        categories=categories,
        recent_apps=recent_apps,
        top_apps=top_apps,
        recent_messages=recent_messages,
        popular_searches=popular_searches,
    )


@admin_bp.route("/applications")
@admin_required
def applications():
    search = (request.args.get("q") or "").strip()
    category_slug = (request.args.get("category") or "").strip()
    apps = get_applications(search=search, category_slug=category_slug, sort="recent")
    categories = get_all_categories_with_counts()
    return render_template(
        "admin/applications.html",
        applications=apps,
        categories=categories,
        search_query=search,
        selected_category=category_slug,
    )


@admin_bp.route("/applications/add", methods=["GET", "POST"])
@admin_required
def add_application():
    categories = get_all_categories_with_counts()
    if request.method == "POST":
        require_csrf()
        data, errors = _extract_application_form()
        if errors:
            for err in errors:
                flash(err, "danger")
            return render_template(
                "admin/add_application.html",
                categories=categories,
                platforms=ALLOWED_PLATFORMS,
                pricing_models=ALLOWED_PRICING_MODELS,
                regions=ALLOWED_REGIONS,
                statuses=ALLOWED_VERIFICATION_STATUSES,
                form_app=data,
                is_edit=False,
            ), 400

        app_id = create_application(**data)
        _audit("create_application", "application", app_id, f"Created '{data['app_name']}'")
        flash(f"Application '{data['app_name']}' added successfully.", "success")
        return redirect(url_for("admin.applications"))

    prefill = {"verification_status": "pending", "downloads": {}, "extra_category_ids": []}
    suggestion_id = request.args.get("suggestion_id")
    if suggestion_id and suggestion_id.isdigit():
        sug = get_app_suggestion_by_id(int(suggestion_id))
        if sug:
            prefill.update(
                {
                    "app_name": sug["app_name"],
                    "official_website": sug["official_website"],
                    "official_source_url": sug["official_website"],
                    "description": sug["description"],
                }
            )

    return render_template(
        "admin/add_application.html",
        categories=categories,
        platforms=ALLOWED_PLATFORMS,
        pricing_models=ALLOWED_PRICING_MODELS,
        regions=ALLOWED_REGIONS,
        statuses=ALLOWED_VERIFICATION_STATUSES,
        form_app=prefill,
        is_edit=False,
    )


@admin_bp.route("/applications/<int:app_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_application(app_id: int):
    existing = get_application_by_id(app_id)
    if not existing:
        flash("Application not found.", "warning")
        return redirect(url_for("admin.applications"))

    categories = get_all_categories_with_counts()
    if request.method == "POST":
        require_csrf()
        data, errors = _extract_application_form(existing_logo=existing["logo"])
        if errors:
            for err in errors:
                flash(err, "danger")
            data["app_id"] = app_id
            return render_template(
                "admin/add_application.html",
                categories=categories,
                platforms=ALLOWED_PLATFORMS,
                pricing_models=ALLOWED_PRICING_MODELS,
                regions=ALLOWED_REGIONS,
                statuses=ALLOWED_VERIFICATION_STATUSES,
                form_app=data,
                is_edit=True,
            ), 400

        update_application(app_id=app_id, **data)
        _audit("update_application", "application", app_id, f"Updated '{data['app_name']}' (status={data['verification_status']})")
        flash(f"Application '{data['app_name']}' updated successfully.", "success")
        return redirect(url_for("admin.applications"))

    downloads_map = {d["platform"]: d["download_url"] for d in existing.get("downloads", [])}
    form_app = {
        **existing,
        "downloads": downloads_map,
        "extra_category_ids": [c["category_id"] for c in existing.get("extra_categories", [])],
    }
    return render_template(
        "admin/add_application.html",
        categories=categories,
        platforms=ALLOWED_PLATFORMS,
        pricing_models=ALLOWED_PRICING_MODELS,
        regions=ALLOWED_REGIONS,
        statuses=ALLOWED_VERIFICATION_STATUSES,
        form_app=form_app,
        is_edit=True,
    )


@admin_bp.route("/applications/<int:app_id>/delete", methods=["POST"])
@admin_required
def remove_application(app_id: int):
    require_csrf()
    app_item = get_application_by_id(app_id)
    delete_application(app_id)
    _audit("delete_application", "application", app_id, f"Deleted '{app_item['app_name'] if app_item else app_id}'")
    flash("Application deleted.", "info")
    return redirect(url_for("admin.applications"))


@admin_bp.route("/applications/<int:app_id>/toggle-featured", methods=["POST"])
@admin_required
def toggle_featured(app_id: int):
    require_csrf()
    app_item = get_application_by_id(app_id)
    if not app_item:
        flash("Application not found.", "warning")
        return redirect(url_for("admin.applications"))
    new_val = not bool(app_item["featured"])
    set_application_featured(app_id, new_val)
    _audit("toggle_featured", "application", app_id, f"Featured={new_val}")
    flash(
        f"'{app_item['app_name']}' {'marked as featured' if new_val else 'removed from featured'}.",
        "success",
    )
    return redirect(url_for("admin.applications"))


@admin_bp.route("/applications/<int:app_id>/verify-and-update", methods=["POST"])
@admin_required
def verify_and_update_app(app_id: int):
    """
    Check link reachability via SSRF-safe IP-pinned HTTP check and record last_checked_at.
    Does NOT automatically promote an application to 'verified' solely because HTTP 200 returned.
    """
    require_csrf()
    app_item = get_application_by_id(app_id)
    if not app_item:
        flash("Application not found.", "warning")
        return redirect(url_for("admin.applications"))

    urls_to_test = [app_item["official_website"]] + [
        d["download_url"] for d in app_item.get("downloads", [])
    ]
    results = [check_live_url(u) for u in urls_to_test]
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    if all(r["reachable"] for r in results):
        next_status = "verified" if app_item["verification_status"] == "verified" else "needs_review"
        note = f"All {len(urls_to_test)} URL(s) responded HTTP 2xx/3xx on {checked_at}."
        update_application_verification(app_id, next_status, last_checked_at=checked_at, verification_notes=note)
        _audit("check_links_ok", "application", app_id, note)
        if next_status == "needs_review":
            flash(
                f"Links for '{app_item['app_name']}' responded OK, status set to 'Needs Review'. "
                "Open Edit to review source details and confirm Verified status.",
                "info",
            )
        else:
            flash(f"Verified links for '{app_item['app_name']}' re-checked OK.", "success")
    else:
        failed = [
            f"{u} ({r['error'] or r['status_code']})"
            for u, r in zip(urls_to_test, results)
            if not r["reachable"]
        ]
        note = f"Link check failed on {checked_at}: {'; '.join(failed)}"
        update_application_verification(app_id, "broken", last_checked_at=checked_at, verification_notes=note)
        _audit("check_links_failed", "application", app_id, note)
        flash(
            f"Link check failed for '{app_item['app_name']}' (marked Broken): {'; '.join(failed)}",
            "warning",
        )
    return redirect(url_for("admin.applications"))


@admin_bp.route("/verify-url", methods=["POST"])
@admin_required
def verify_url_ajax():
    """AJAX helper allowing admins to live-check a URL safely inside the add/edit form."""
    require_csrf()
    payload = request.get_json(silent=True) or {}
    url = (payload.get("url") or "").strip()
    return jsonify(check_live_url(url))


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        require_csrf()
        action = request.form.get("action") or "create"
        if action == "create":
            name = (request.form.get("category_name") or "").strip()
            desc = (request.form.get("category_description") or "").strip()
            icon = (request.form.get("category_icon") or "fa-solid fa-chart-line").strip()
            if len(name) < 2 or len(desc) < 5:
                flash("Category name and description are required.", "danger")
            else:
                cid = create_category(name, desc, icon)
                _audit("create_category", "category", cid, f"Created '{name}'")
                flash(f"Category '{name}' created.", "success")
        elif action == "update":
            cid_raw = request.form.get("category_id") or ""
            name = (request.form.get("category_name") or "").strip()
            desc = (request.form.get("category_description") or "").strip()
            icon = (request.form.get("category_icon") or "fa-solid fa-chart-line").strip()
            if cid_raw.isdigit() and len(name) >= 2 and len(desc) >= 5:
                update_category(int(cid_raw), name, desc, icon)
                _audit("update_category", "category", int(cid_raw), f"Updated '{name}'")
                flash(f"Category '{name}' updated.", "success")
            else:
                flash("Invalid category update data.", "danger")
        elif action == "delete":
            cid_raw = request.form.get("category_id") or ""
            if cid_raw.isdigit():
                cat = get_category_by_id(int(cid_raw))
                try:
                    delete_category(int(cid_raw))
                    _audit("delete_category", "category", int(cid_raw), f"Deleted '{cat['category_name'] if cat else cid_raw}'")
                    flash(f"Category '{cat['category_name'] if cat else cid_raw}' deleted.", "info")
                except Exception:
                    flash("Cannot delete this category because applications are currently assigned to it.", "warning")
        return redirect(url_for("admin.categories"))

    cats = get_all_categories_with_counts()
    return render_template("admin/categories.html", categories=cats)


@admin_bp.route("/reports", methods=["GET", "POST"])
@admin_required
def reports():
    if request.method == "POST":
        require_csrf()
        report_id = request.form.get("report_id") or ""
        status = (request.form.get("status") or "resolved").strip()
        admin_note = (request.form.get("admin_note") or "").strip()
        flag_app = request.form.get("flag_app_status") or ""
        app_id_raw = request.form.get("app_id") or ""

        if report_id.isdigit() and status in ("open", "resolved", "dismissed"):
            update_broken_link_report_status(int(report_id), status, admin_note)
            if flag_app in ("needs_review", "broken") and app_id_raw.isdigit():
                update_application_verification(
                    int(app_id_raw),
                    flag_app,
                    verification_notes=admin_note or f"Flagged via report #{report_id}",
                )
            _audit("update_report", "broken_link_report", int(report_id), f"Status={status}")
            flash("Report updated.", "success")
        return redirect(url_for("admin.reports"))

    all_reports = get_broken_link_reports()
    return render_template("admin/reports.html", reports=all_reports)


@admin_bp.route("/suggestions", methods=["GET", "POST"])
@admin_required
def suggestions():
    if request.method == "POST":
        require_csrf()
        suggestion_id = request.form.get("suggestion_id") or ""
        status = (request.form.get("status") or "approved").strip()
        admin_note = (request.form.get("admin_note") or "").strip()
        if suggestion_id.isdigit() and status in ("pending", "approved", "rejected"):
            update_app_suggestion_status(int(suggestion_id), status, admin_note)
            _audit("update_suggestion", "app_suggestion", int(suggestion_id), f"Status={status}")
            flash("Suggestion status updated.", "success")
        return redirect(url_for("admin.suggestions"))

    items = get_app_suggestions()
    return render_template("admin/suggestions.html", suggestions=items)


@admin_bp.route("/reviews", methods=["GET", "POST"])
@admin_required
def reviews():
    if request.method == "POST":
        require_csrf()
        review_id = request.form.get("review_id") or ""
        action = (request.form.get("action") or "approved").strip()
        if review_id.isdigit():
            rid = int(review_id)
            if action == "delete":
                delete_review(rid)
                _audit("delete_review", "app_review", rid, "Deleted review")
                flash("Review deleted.", "info")
            elif action in ("approved", "rejected", "pending"):
                update_review_status(rid, action)
                _audit("moderate_review", "app_review", rid, f"Status={action}")
                flash(f"Review marked {action}.", "success")
        return redirect(url_for("admin.reviews"))

    items = get_all_reviews()
    return render_template("admin/reviews.html", reviews=items)


@admin_bp.route("/ads", methods=["GET", "POST"])
@admin_required
def ads():
    if request.method == "POST":
        require_csrf()
        slot_key = (request.form.get("slot_key") or "").strip()
        ad_slot_id = (request.form.get("ad_slot_id") or "").strip()
        enabled = request.form.get("enabled") == "on"
        if slot_key in ("hero", "infeed", "details", "footer"):
            update_ad_placement(slot_key, ad_slot_id, enabled)
            _audit("update_ad_placement", "ad_placement", None, f"slot={slot_key}, enabled={enabled}")
            flash(f"Updated ad placement '{slot_key}'.", "success")
        return redirect(url_for("admin.ads"))

    placements = get_ad_placements()
    return render_template("admin/ads.html", placements=placements)


@admin_bp.route("/logs")
@admin_required
def logs():
    activity_logs = get_admin_activity_logs(limit=100)
    return render_template("admin/logs.html", logs=activity_logs)


def _parse_optional_float(raw: str, label: str, *, min_val: float = 0.0, max_val: float = 1e12) -> tuple[float | None, str | None]:
    clean = (raw or "").strip()
    if clean == "":
        return None, None
    try:
        val = float(clean)
    except ValueError:
        return None, f"{label} must be numeric."
    if val < min_val or val > max_val:
        return None, f"{label} must be between {min_val:g} and {max_val:g}."
    return val, None


def _parse_optional_date(raw: str, label: str) -> tuple[str, str | None]:
    clean = (raw or "").strip()
    if not clean:
        return "", None
    try:
        date.fromisoformat(clean)
        return clean, None
    except ValueError:
        return "", f"{label} must be YYYY-MM-DD."


@admin_bp.route("/calculators", methods=["GET", "POST"])
@admin_required
def calculators_config():
    if request.method == "POST":
        require_csrf()
        action = (request.form.get("action") or "").strip()

        if action == "save_margin":
            rule_id_raw = (request.form.get("rule_id") or "").strip()
            exchange = (request.form.get("exchange") or "").strip()
            segment = (request.form.get("segment") or "").strip()
            source_url = (request.form.get("source_url") or "").strip()
            notes = (request.form.get("notes") or "").strip()
            is_active = request.form.get("is_active") == "on"

            margin_pct, err1 = _parse_optional_float(request.form.get("margin_pct") or "", "Margin %", min_val=0.1, max_val=100.0)
            max_lev, err2 = _parse_optional_float(request.form.get("max_leverage") or "", "Max leverage", min_val=1.0, max_val=100.0)
            eff_date, err3 = _parse_optional_date(request.form.get("effective_date") or "", "Effective date")

            errors = [e for e in (err1, err2, err3) if e]
            if not exchange or not segment:
                errors.append("Exchange and segment are required.")
            if source_url and not is_valid_http_url(source_url):
                errors.append("Source URL must be a valid HTTP or HTTPS URL.")

            if errors:
                for err in errors:
                    flash(err, "danger")
            else:
                rid = upsert_margin_rule(
                    exchange=exchange,
                    segment=segment,
                    margin_pct=margin_pct,
                    max_leverage=max_lev,
                    source_url=source_url,
                    effective_date=eff_date,
                    notes=notes,
                    is_active=is_active,
                    rule_id=int(rule_id_raw) if rule_id_raw.isdigit() else None,
                )
                _audit("upsert_margin_rule", "margin_rule", rid, f"{exchange} - {segment} (margin={margin_pct})")
                flash(f"Saved margin rule for {exchange} — {segment}.", "success")

        elif action == "delete_margin":
            rid_raw = (request.form.get("rule_id") or "").strip()
            if rid_raw.isdigit():
                delete_margin_rule(int(rid_raw))
                _audit("delete_margin_rule", "margin_rule", int(rid_raw), "Deleted margin rule")
                flash("Margin rule deleted.", "info")

        elif action == "save_tax":
            rule_id_raw = (request.form.get("rule_id") or "").strip()
            tax_type = (request.form.get("tax_type") or "STCG").strip().upper()
            asset_class = (request.form.get("asset_class") or "").strip()
            months_raw = (request.form.get("holding_period_months") or "12").strip()
            source_url = (request.form.get("source_url") or "").strip()
            notes = (request.form.get("notes") or "").strip()
            is_active = request.form.get("is_active") == "on"

            rate_pct, err1 = _parse_optional_float(request.form.get("rate_pct") or "", "Tax rate %", min_val=0.0, max_val=100.0)
            exemption, err2 = _parse_optional_float(request.form.get("annual_exemption") or "", "Annual exemption", min_val=0.0, max_val=1e10)
            eff_from, err3 = _parse_optional_date(request.form.get("effective_from") or "", "Effective from date")

            errors = [e for e in (err1, err2, err3) if e]
            if tax_type not in ("STCG", "LTCG"):
                errors.append("Tax type must be STCG or LTCG.")
            if not asset_class:
                errors.append("Asset class is required.")
            if not months_raw.isdigit() or int(months_raw) < 1:
                errors.append("Holding period (months) must be a positive integer.")
            if source_url and not is_valid_http_url(source_url):
                errors.append("Source URL must be a valid HTTP or HTTPS URL.")

            if errors:
                for err in errors:
                    flash(err, "danger")
            else:
                rid = upsert_tax_rule(
                    tax_type=tax_type,
                    asset_class=asset_class,
                    holding_period_months=int(months_raw),
                    rate_pct=rate_pct,
                    annual_exemption=exemption,
                    effective_from=eff_from,
                    source_url=source_url,
                    notes=notes,
                    is_active=is_active,
                    rule_id=int(rule_id_raw) if rule_id_raw.isdigit() else None,
                )
                _audit("upsert_tax_rule", "tax_rule", rid, f"{tax_type} {asset_class} (rate={rate_pct})")
                flash(f"Saved {tax_type} tax rule.", "success")

        elif action == "delete_tax":
            rid_raw = (request.form.get("rule_id") or "").strip()
            if rid_raw.isdigit():
                delete_tax_rule(int(rid_raw))
                _audit("delete_tax_rule", "tax_rule", int(rid_raw), "Deleted tax rule")
                flash("Tax rule deleted.", "info")

        elif action in ("import_margin_csv", "import_tax_csv"):
            upload = request.files.get("csv_file")
            if not upload or not upload.filename:
                flash("Please upload a CSV file.", "danger")
            else:
                raw_text = upload.read().decode("utf-8-sig", errors="replace")
                reader = csv.DictReader(io.StringIO(raw_text))
                imported = 0
                skipped = 0
                for row in reader:
                    if action == "import_margin_csv":
                        ex = (row.get("exchange") or "").strip()
                        seg = (row.get("segment") or "").strip()
                        mpct, e1 = _parse_optional_float(row.get("margin_pct") or "", "margin_pct", min_val=0.1, max_val=100.0)
                        mlev, e2 = _parse_optional_float(row.get("max_leverage") or "", "max_leverage", min_val=1.0, max_val=100.0)
                        edate, e3 = _parse_optional_date(row.get("effective_date") or "", "effective_date")
                        src = (row.get("source_url") or "").strip()
                        if not ex or not seg or e1 or e2 or e3 or (src and not is_valid_http_url(src)):
                            skipped += 1
                            continue
                        upsert_margin_rule(
                            exchange=ex,
                            segment=seg,
                            margin_pct=mpct,
                            max_leverage=mlev,
                            effective_date=edate,
                            source_url=src,
                            notes=(row.get("notes") or "").strip(),
                            is_active=(row.get("is_active") or "1").strip() in ("1", "true", "yes", ""),
                        )
                        imported += 1
                    else:
                        tt = (row.get("tax_type") or "").strip().upper()
                        ac = (row.get("asset_class") or "").strip()
                        hm_raw = (row.get("holding_period_months") or "12").strip()
                        rpct, e1 = _parse_optional_float(row.get("rate_pct") or "", "rate_pct", min_val=0.0, max_val=100.0)
                        exemp, e2 = _parse_optional_float(row.get("annual_exemption") or "", "annual_exemption", min_val=0.0, max_val=1e10)
                        efrom, e3 = _parse_optional_date(row.get("effective_from") or "", "effective_from")
                        src = (row.get("source_url") or "").strip()
                        if tt not in ("STCG", "LTCG") or not ac or not hm_raw.isdigit() or e1 or e2 or e3 or (src and not is_valid_http_url(src)):
                            skipped += 1
                            continue
                        upsert_tax_rule(
                            tax_type=tt,
                            asset_class=ac,
                            holding_period_months=int(hm_raw),
                            rate_pct=rpct,
                            annual_exemption=exemp,
                            effective_from=efrom,
                            source_url=src,
                            notes=(row.get("notes") or "").strip(),
                            is_active=(row.get("is_active") or "1").strip() in ("1", "true", "yes", ""),
                        )
                        imported += 1
                _audit(action, "calculator_config", None, f"imported={imported}, skipped={skipped}")
                flash(f"CSV import complete: {imported} rule(s) saved, {skipped} row(s) skipped.", "success" if imported else "warning")

        return redirect(url_for("admin.calculators_config"))

    return render_template(
        "admin/calculators.html",
        margin_rules=get_margin_rules(active_only=False),
        tax_rules=get_tax_rules(active_only=False),
    )


@admin_bp.route("/calendar", methods=["GET", "POST"])
@admin_required
def calendar_events_admin():
    if request.method == "POST":
        require_csrf()
        action = (request.form.get("action") or "").strip()

        if action in ("create", "update"):
            event_id_raw = (request.form.get("event_id") or "").strip()
            event_type = (request.form.get("event_type") or "other").strip()
            title = (request.form.get("title") or "").strip()
            event_date_raw = (request.form.get("event_date") or "").strip()
            exchange = (request.form.get("exchange") or "").strip()
            description = (request.form.get("description") or "").strip()
            source_url = (request.form.get("source_url") or "").strip()
            status = (request.form.get("status") or "scheduled").strip()

            errors: list[str] = []
            if event_type not in ALLOWED_EVENT_TYPES:
                errors.append("Invalid event type.")
            if status not in ALLOWED_EVENT_STATUSES:
                errors.append("Invalid event status.")
            if len(title) < 3 or len(title) > 200:
                errors.append("Title must be 3 to 200 characters.")
            parsed_date, date_err = _parse_optional_date(event_date_raw, "Event date")
            if not parsed_date or date_err:
                errors.append(date_err or "Event date (YYYY-MM-DD) is required.")
            if source_url and not is_valid_http_url(source_url):
                errors.append("Source URL must be a valid HTTP or HTTPS URL.")

            if errors:
                for err in errors:
                    flash(err, "danger")
            elif action == "update" and event_id_raw.isdigit():
                update_calendar_event(
                    event_id=int(event_id_raw),
                    event_type=event_type,
                    title=title,
                    event_date=parsed_date,
                    exchange=exchange,
                    description=description,
                    source_url=source_url,
                    status=status,
                )
                _audit("update_calendar_event", "calendar_event", int(event_id_raw), f"{title} ({parsed_date})")
                flash(f"Updated event '{title}'.", "success")
            else:
                eid = create_calendar_event(
                    event_type=event_type,
                    title=title,
                    event_date=parsed_date,
                    exchange=exchange,
                    description=description,
                    source_url=source_url,
                    status=status,
                )
                _audit("create_calendar_event", "calendar_event", eid, f"{title} ({parsed_date})")
                flash(f"Added event '{title}'.", "success")

        elif action == "delete":
            event_id_raw = (request.form.get("event_id") or "").strip()
            if event_id_raw.isdigit():
                delete_calendar_event(int(event_id_raw))
                _audit("delete_calendar_event", "calendar_event", int(event_id_raw), "Deleted event")
                flash("Calendar event deleted.", "info")

        elif action == "import_csv":
            upload = request.files.get("csv_file")
            if not upload or not upload.filename:
                flash("Please upload a CSV file.", "danger")
            else:
                raw_text = upload.read().decode("utf-8-sig", errors="replace")
                reader = csv.DictReader(io.StringIO(raw_text))
                inserted = 0
                updated = 0
                skipped = 0
                for row in reader:
                    etype = (row.get("event_type") or "").strip()
                    title = (row.get("title") or "").strip()
                    edate, d_err = _parse_optional_date(row.get("event_date") or "", "event_date")
                    estatus = (row.get("status") or "scheduled").strip() or "scheduled"
                    src = (row.get("source_url") or "").strip()
                    if (
                        etype not in ALLOWED_EVENT_TYPES
                        or estatus not in ALLOWED_EVENT_STATUSES
                        or len(title) < 3
                        or not edate
                        or d_err
                        or (src and not is_valid_http_url(src))
                    ):
                        skipped += 1
                        continue
                    res = upsert_calendar_event(
                        event_type=etype,
                        title=title,
                        event_date=edate,
                        exchange=(row.get("exchange") or "").strip(),
                        description=(row.get("description") or "").strip(),
                        source_url=src,
                        status=estatus,
                    )
                    if res == "inserted":
                        inserted += 1
                    else:
                        updated += 1
                _audit("import_calendar_csv", "calendar_event", None, f"inserted={inserted}, updated={updated}, skipped={skipped}")
                flash(
                    f"Calendar CSV import: {inserted} inserted, {updated} updated, {skipped} skipped.",
                    "success" if (inserted + updated) else "warning",
                )

        return redirect(url_for("admin.calendar_events_admin"))

    return render_template(
        "admin/calendar.html",
        events=get_calendar_events(),
        event_types=ALLOWED_EVENT_TYPES,
        event_statuses=ALLOWED_EVENT_STATUSES,
    )
