from flask import Blueprint, abort, render_template, request

from database.repository import (
    get_all_categories_with_counts,
    get_applications,
    get_category_by_slug,
    get_popular_searches,
    paginate_items,
)
from utils.validators import ALLOWED_PLATFORMS, ALLOWED_PRICING_MODELS, ALLOWED_REGIONS

category_bp = Blueprint("category", __name__)


@category_bp.route("/categories")
def categories_list():
    categories = get_all_categories_with_counts()
    return render_template("categories.html", categories=categories)


@category_bp.route("/categories/<slug>")
def category_detail(slug: str):
    category = get_category_by_slug(slug)
    if not category:
        abort(404)

    platform = (request.args.get("platform") or "").strip()
    pricing_model = (request.args.get("pricing") or "").strip()
    region = (request.args.get("region") or "").strip()
    sort = (request.args.get("sort") or "popular").strip()
    search = (request.args.get("q") or "").strip()
    api_available = request.args.get("api") == "1"
    algo_support = request.args.get("algo") == "1"
    broker_type = (request.args.get("broker") or "").strip()
    verified_only = request.args.get("verified") == "1"
    beginner_friendly = request.args.get("beginner") == "1"
    open_source = request.args.get("open_source") == "1"
    page_raw = (request.args.get("page") or "1").strip()
    page = int(page_raw) if page_raw.isdigit() else 1

    all_apps = get_applications(
        search=search,
        category_slug=slug,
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
    )
    paged = paginate_items(all_apps, page=page, per_page=12)

    return render_template(
        "applications.html",
        applications=paged["items"],
        pagination=paged,
        active_category=category,
        categories=get_all_categories_with_counts(
            platform=platform,
            search=search,
            pricing_model=pricing_model,
            region=region,
            api_available=api_available,
            algo_support=algo_support,
            broker_type=broker_type,
            verified_only=verified_only,
            beginner_friendly=beginner_friendly,
            open_source=open_source,
        ),
        popular_searches=get_popular_searches(limit=6),
        selected_category=slug,
        selected_platform=platform,
        selected_pricing=pricing_model,
        selected_region=region,
        selected_broker=broker_type,
        selected_api=api_available,
        selected_algo=algo_support,
        selected_verified=verified_only,
        selected_beginner=beginner_friendly,
        selected_open_source=open_source,
        selected_sort=sort,
        search_query=search,
        platforms=ALLOWED_PLATFORMS,
        pricing_models=ALLOWED_PRICING_MODELS,
        regions=ALLOWED_REGIONS,
        page_title=f"{category['category_name']} Apps",
        page_description=category["category_description"],
    )
