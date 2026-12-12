"""
Transparent, deterministic feature-based Platform Finder for TradeApps Hub.
Matches visitor requirements against verified catalog attributes without
promising profits or offering personalized investment advice.
"""
from typing import Any


def recommend_applications(
    apps: list[dict[str, Any]],
    experience: str = "beginner",
    category_slug: str = "",
    platform: str = "",
    budget: str = "any",
    required_features: list[str] | None = None,
    api_need: str = "not_needed",
    market: str = "",
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Score and explain matching applications transparently."""
    required_features = [f.lower() for f in (required_features or [])]
    results: list[dict[str, Any]] = []

    for app in apps:
        score = 0
        max_score = 0
        reasons: list[str] = []
        compatibility: list[str] = []

        # 1. Category preference (weight 30)
        if category_slug:
            max_score += 30
            extra_slugs = [c["slug"] for c in app.get("extra_categories", [])]
            if app.get("category_slug") == category_slug or category_slug in extra_slugs:
                score += 30
                reasons.append(f"Matches preferred category: {app['category_name']}")

        # 2. Operating system / platform (weight 20)
        if platform:
            max_score += 20
            if platform in app.get("platforms", []):
                score += 20
                reasons.append(f"Supports {platform}")
                compatibility.append(f"{platform} Supported")
            else:
                # Hard penalty if platform is explicitly required and missing
                continue

        # 3. Budget / pricing preference (weight 15)
        pricing = (app.get("pricing_model") or "Free").lower()
        if budget == "free":
            max_score += 15
            if pricing == "free":
                score += 15
                reasons.append("100% Free / open-access pricing model")
            elif pricing in ("freemium", "discount broker"):
                score += 7
                reasons.append(f"Offers free tier or zero-cost onboarding ({app.get('pricing_model')})")
        elif budget == "freemium":
            max_score += 15
            if pricing in ("free", "freemium", "discount broker"):
                score += 15
                reasons.append(f"Fits free/freemium budget ({app.get('pricing_model')})")

        # 4. Trading experience (weight 15)
        max_score += 15
        if experience == "beginner":
            if app.get("beginner_friendly"):
                score += 15
                reasons.append("Marked as beginner-friendly")
                compatibility.append("Beginner-Friendly")
        elif experience == "advanced":
            if app.get("algo_support") or app.get("api_available") or not app.get("beginner_friendly"):
                score += 15
                reasons.append("Includes advanced charting, derivatives, or automation workflows")
        else:  # intermediate
            score += 12
            reasons.append("Suitable for intermediate active market participants")

        # 5. API requirement (weight 15)
        if api_need == "required":
            max_score += 15
            if app.get("api_available"):
                score += 15
                reasons.append("Provides developer/trading API support")
                compatibility.append("API Available")
            else:
                continue
        elif api_need == "nice_to_have":
            max_score += 10
            if app.get("api_available"):
                score += 10
                reasons.append("Bonus: Trading/developer API available")
                compatibility.append("API Available")

        # 6. Market / Region (weight 15)
        if market:
            max_score += 15
            app_region = (app.get("region") or "Global").lower()
            app_markets = (app.get("supported_markets") or "").lower()
            if market.lower() in app_region or market.lower() in app_markets or app_region == "global":
                score += 15
                reasons.append(f"Available for {app.get('region', 'Global')} markets")

        # 7. Required feature keywords (weight 10 per feature)
        haystack = " ".join(
            [
                app.get("description") or "",
                app.get("features") or "",
                app.get("charting_features") or "",
                app.get("trading_segments") or "",
                app.get("category_name") or "",
            ]
        ).lower()

        feature_map = {
            "charting": ("chart", "Charting"),
            "options": ("option", "Options Analytics"),
            "screener": ("screener", "Stock Screeners"),
            "algo": ("algo", "Algorithmic Trading"),
            "backtesting": ("backtest", "Backtesting"),
            "journaling": ("journal", "Trade Journaling"),
            "learning": ("education", "Learning & Guides"),
        }
        for feat in required_features:
            max_score += 10
            keyword, label = feature_map.get(feat, (feat, feat.title()))
            if keyword in haystack or (feat == "algo" and app.get("algo_support")) or (
                feat == "learning" and app.get("category_slug") == "trading-learning-and-books"
            ):
                score += 10
                reasons.append(f"Supports {label}")
                compatibility.append(label)

        # Small tie-breaker for verified status
        if app.get("verification_status") == "verified":
            score += 3
            compatibility.append("Verified Official Links")

        if max_score == 0:
            match_pct = 85 if app.get("verification_status") == "verified" else 70
        else:
            match_pct = min(100, max(10, round((score / max_score) * 100)))

        if not reasons:
            reasons.append(f"Listed in {app['category_name']} ({app.get('pricing_model', 'Free')})")

        limitations_list = [
            line.strip()
            for line in (app.get("limitations") or "").splitlines()
            if line.strip()
        ]
        if not limitations_list:
            limitations_list = ["Verify current pricing, regional eligibility, and terms on the official website."]

        results.append(
            {
                "app": app,
                "score": score,
                "match_pct": match_pct,
                "reasons": reasons,
                "compatibility": list(dict.fromkeys(compatibility)),
                "limitations": limitations_list,
                "source_url": app.get("official_source_url") or app.get("official_website"),
            }
        )

    results.sort(key=lambda r: (r["match_pct"], r["score"], r["app"].get("popularity_score", 0)), reverse=True)
    return results[:limit]
