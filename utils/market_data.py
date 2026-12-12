from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone
import json
import logging
from typing import Any, Optional
import urllib.error
import urllib.parse
import urllib.request

from flask import current_app

from utils.cache import app_cache

logger = logging.getLogger(__name__)

MARKET_STRIP_CACHE_KEY = "market_strip:v1"


class MarketDataProvider(ABC):
    """Adapter interface for licensed / free-tier market quote providers."""

    @abstractmethod
    def fetch_quotes(self, timeout: float = 4.0) -> list[dict[str, Any]]:
        """Return normalized quote dictionaries or raise/return empty on failure."""


class OfficialApiMarketProvider(MarketDataProvider):
    """
    Fetches quotes solely from official/licensed APIs configured via .env:
      - Indices (NIFTY 50, SENSEX, BANK NIFTY): Twelve Data API (requires MARKET_DATA_API_KEY)
      - Crypto (BTC, ETH, SOL): CoinGecko Official API v3 (requires COINGECKO_API_KEY)
    Never scrapes NSE/BSE websites or undocumented endpoints.
    """

    INDICES = (
        ("NIFTY", "NIFTY 50", "NIFTY:NSE", "INR"),
        ("SENSEX", "SENSEX", "BSESN:BSE", "INR"),
        ("BANKNIFTY", "BANK NIFTY", "BANKNIFTY:NSE", "INR"),
    )
    CRYPTO_IDS = (
        ("bitcoin", "BTC", "Bitcoin"),
        ("ethereum", "ETH", "Ethereum"),
        ("solana", "SOL", "Solana"),
    )

    def __init__(
        self,
        provider_name: str = "twelvedata",
        indices_api_key: str = "",
        coingecko_api_key: str = "",
    ) -> None:
        self.provider_name = (provider_name or "twelvedata").strip().lower()
        self.indices_api_key = (indices_api_key or "").strip()
        self.coingecko_api_key = (coingecko_api_key or "").strip()

    @staticmethod
    def _http_get_json(url: str, headers: Optional[dict[str, str]] = None, timeout: float = 4.0) -> Any:
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/json",
                "User-Agent": "TradeAppsHub/1.0 (+https://tradeappshub.local)",
                **(headers or {}),
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Unexpected HTTP status {resp.status}")
            return json.loads(resp.read().decode("utf-8"))

    def _fetch_indices_twelvedata(self, timeout: float) -> list[dict[str, Any]]:
        if not self.indices_api_key:
            return []
        quotes: list[dict[str, Any]] = []
        for sym_key, label, api_symbol, currency in self.INDICES:
            query = urllib.parse.urlencode({"symbol": api_symbol, "apikey": self.indices_api_key})
            url = f"https://api.twelvedata.com/quote?{query}"
            try:
                payload = self._http_get_json(url, timeout=timeout)
                if not isinstance(payload, dict) or payload.get("status") == "error":
                    continue
                close_raw = payload.get("close") or payload.get("price")
                pct_raw = payload.get("percent_change")
                if close_raw is None:
                    continue
                quotes.append(
                    {
                        "symbol": sym_key,
                        "label": label,
                        "price": round(float(close_raw), 2),
                        "currency": currency,
                        "change_pct": round(float(pct_raw), 2) if pct_raw is not None else None,
                        "source": "Twelve Data API",
                    }
                )
            except Exception as exc:
                logger.warning("Twelve Data quote fetch failed for %s: %s", api_symbol, exc)
        return quotes

    def _fetch_crypto_coingecko(self, timeout: float) -> list[dict[str, Any]]:
        if not self.coingecko_api_key:
            return []
        ids_param = ",".join(item[0] for item in self.CRYPTO_IDS)
        query = urllib.parse.urlencode(
            {
                "ids": ids_param,
                "vs_currencies": "usd",
                "include_24hr_change": "true",
            }
        )
        url = f"https://api.coingecko.com/api/v3/simple/price?{query}"
        headers = {"x-cg-demo-api-key": self.coingecko_api_key}
        try:
            payload = self._http_get_json(url, headers=headers, timeout=timeout)
            if not isinstance(payload, dict):
                return []
            quotes: list[dict[str, Any]] = []
            for cg_id, short_sym, label in self.CRYPTO_IDS:
                entry = payload.get(cg_id)
                if not isinstance(entry, dict) or entry.get("usd") is None:
                    continue
                chg = entry.get("usd_24h_change")
                quotes.append(
                    {
                        "symbol": short_sym,
                        "label": label,
                        "price": round(float(entry["usd"]), 2),
                        "currency": "USD",
                        "change_pct": round(float(chg), 2) if chg is not None else None,
                        "source": "CoinGecko API",
                    }
                )
            return quotes
        except Exception as exc:
            logger.warning("CoinGecko quote fetch failed: %s", exc)
            return []

    def fetch_quotes(self, timeout: float = 4.0) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        if self.provider_name == "twelvedata":
            items.extend(self._fetch_indices_twelvedata(timeout=timeout))
        items.extend(self._fetch_crypto_coingecko(timeout=timeout))
        return items


def get_market_data_provider() -> Optional[MarketDataProvider]:
    """Return configured or test-injected MarketDataProvider, or None if disabled."""
    injected = current_app.extensions.get("market_data_provider")
    if injected is not None:
        return injected

    if not current_app.config.get("MARKET_DATA_ENABLED", False):
        return None

    indices_key = current_app.config.get("MARKET_DATA_API_KEY", "")
    cg_key = current_app.config.get("COINGECKO_API_KEY", "")
    if not indices_key and not cg_key:
        return None

    return OfficialApiMarketProvider(
        provider_name=current_app.config.get("MARKET_DATA_PROVIDER", "twelvedata"),
        indices_api_key=indices_key,
        coingecko_api_key=cg_key,
    )


def get_market_strip_payload() -> dict[str, Any]:
    """
    Return cached market strip payload (TTL 60-300s).
    Never returns errors or stale expired data; when unavailable, returns available=False
    so the UI hides the strip silently.
    """
    hidden_payload = {
        "available": False,
        "items": [],
        "delayed_label": "",
        "last_updated": None,
    }

    provider = get_market_data_provider()
    if provider is None:
        return hidden_payload

    cached = app_cache.get(MARKET_STRIP_CACHE_KEY)
    if cached is not None:
        return cached

    try:
        items = provider.fetch_quotes(timeout=4.0)
    except Exception as exc:
        logger.warning("Market strip provider failed: %s", exc)
        return hidden_payload

    if not items:
        return hidden_payload

    now_utc = datetime.now(timezone.utc)
    ist_dt = now_utc + timedelta(hours=5, minutes=30)
    ttl = max(60, min(300, int(current_app.config.get("MARKET_DATA_CACHE_SECONDS", 180))))

    payload = {
        "available": True,
        "items": items,
        "delayed_label": f"Delayed · Last updated {ist_dt.strftime('%d %b %H:%M')} IST",
        "last_updated": now_utc.isoformat(),
        "cache_ttl_seconds": ttl,
    }
    app_cache.set(MARKET_STRIP_CACHE_KEY, payload, ttl_seconds=ttl)
    return payload
