from datetime import datetime, timezone
import logging
import os
from flask import Flask, render_template, request, session
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from database.repository import get_ad_placements, get_all_categories_with_counts
from routes.admin_routes import admin_bp
from routes.application_routes import application_bp
from routes.category_routes import category_bp
from routes.home_routes import home_bp
from routes.tools_routes import tools_bp
from utils.security import generate_csrf_token


def create_app(config_class=Config) -> Flask:
    """Application factory for TradeApps Hub."""
    if hasattr(config_class, "validate"):
        config_class.validate()

    app = Flask(__name__)
    app.config.from_object(config_class)

    proxy_count = int(app.config.get("TRUSTED_PROXY_COUNT") or 0)
    if proxy_count > 0:
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=proxy_count,
            x_proto=proxy_count,
            x_host=proxy_count,
            x_port=proxy_count,
        )

    if not app.logger.handlers:
        logging.basicConfig(
            level=logging.INFO if not app.config.get("TESTING") else logging.WARNING,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        )

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    app.register_blueprint(home_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(application_bp)
    app.register_blueprint(tools_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_globals():
        try:
            nav_categories = get_all_categories_with_counts()
        except Exception:
            nav_categories = []

        default_slots = {
            "hero": {"ad_slot_id": app.config["ADSENSE_SLOT_HERO"], "enabled": 1},
            "infeed": {"ad_slot_id": app.config["ADSENSE_SLOT_INFEED"], "enabled": 1},
            "details": {"ad_slot_id": app.config["ADSENSE_SLOT_DETAILS"], "enabled": 1},
            "footer": {"ad_slot_id": app.config["ADSENSE_SLOT_FOOTER"], "enabled": 1},
        }
        try:
            db_ads = get_ad_placements()
            for key, row in db_ads.items():
                default_slots[key] = {
                    "ad_slot_id": row.get("ad_slot_id") or default_slots.get(key, {}).get("ad_slot_id", ""),
                    "enabled": bool(row.get("enabled", 1)),
                }
        except Exception:
            pass

        canonical_url = f"{app.config['SITE_URL']}{request.path}" if request else app.config["SITE_URL"]

        return {
            "site_name": app.config["SITE_NAME"],
            "site_tagline": app.config["SITE_TAGLINE"],
            "site_url": app.config["SITE_URL"],
            "canonical_url": canonical_url,
            "nav_categories": nav_categories,
            "csrf_token": generate_csrf_token,
            "current_year": datetime.now(timezone.utc).year,
            "adsense_enabled": app.config["ADSENSE_ENABLED"],
            "adsense_publisher_id": app.config["ADSENSE_PUBLISHER_ID"],
            "adsense_slots": {k: v["ad_slot_id"] for k, v in default_slots.items()},
            "adsense_slot_enabled": {k: bool(v["enabled"]) for k, v in default_slots.items()},
            "is_admin_logged_in": bool(session.get("admin_id")),
            "admin_username": session.get("admin_username"),
        }

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")

        if app.config.get("IS_PRODUCTION") or request.is_secure:
            response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")

        # Sandbox uploaded SVG logos so inline scripts can never execute even if opened directly
        if request.path.startswith("/static/images/logos/") and request.path.lower().endswith(".svg"):
            response.headers["Content-Security-Policy"] = "sandbox; default-src 'none'; style-src 'unsafe-inline'"
        else:
            ad_script = " https://pagead2.googlesyndication.com https://googleads.g.doubleclick.net" if app.config.get("ADSENSE_ENABLED") else ""
            ad_frame = " https://googleads.g.doubleclick.net https://tpc.googlesyndication.com" if app.config.get("ADSENSE_ENABLED") else ""
            csp = (
                "default-src 'self'; "
                f"script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net{ad_script}; "
                "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
                "font-src 'self' https://cdnjs.cloudflare.com https://fonts.gstatic.com; "
                "img-src 'self' data: https:; "
                f"frame-src 'self'{ad_frame}; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "frame-ancestors 'self';"
            )
            response.headers.setdefault("Content-Security-Policy", csp)
        return response

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("404.html"), 404

    @app.errorhandler(429)
    def rate_limited(_error):
        return render_template("404.html", error_code=429, error_title="Too Many Requests"), 429

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unhandled server error: %s", error)
        return render_template("404.html", error_code=500, error_title="Server Error"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5000")),
        debug=app.config.get("DEBUG", False),
    )
