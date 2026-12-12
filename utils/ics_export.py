from datetime import date, datetime, timedelta, timezone
from typing import Any


def _escape_ics_text(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
    )


def build_calendar_event_ics(event: dict[str, Any], site_url: str) -> str:
    """Build an RFC 5545 compliant .ics payload for a single market calendar event."""
    raw_date = str(event.get("event_date") or "")[:10]
    start_date = date.fromisoformat(raw_date)
    end_date = start_date + timedelta(days=1)

    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    uid = f"event-{event['event_id']}@tradeappshub.local"
    title = _escape_ics_text(str(event.get("title") or "Market Event"))
    exchange = str(event.get("exchange") or "").strip()
    event_type = str(event.get("event_type") or "other").replace("_", " ").title()
    desc_parts = [f"Type: {event_type}"]
    if exchange:
        desc_parts.append(f"Exchange/Body: {exchange}")
    if event.get("description"):
        desc_parts.append(str(event["description"]))
    if event.get("source_url"):
        desc_parts.append(f"Official Source: {event['source_url']}")
    desc_parts.append("For information only; verify dates on official exchange/regulator websites.")
    description = _escape_ics_text(" | ".join(desc_parts))

    status_map = {
        "scheduled": "CONFIRMED",
        "completed": "CONFIRMED",
        "tentative": "TENTATIVE",
        "cancelled": "CANCELLED",
    }
    ics_status = status_map.get(str(event.get("status") or "scheduled").lower(), "CONFIRMED")
    event_url = str(event.get("source_url") or f"{site_url.rstrip('/')}/calendar").strip()

    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//TradeApps Hub//Market Calendar//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{dtstamp}",
        f"DTSTART;VALUE=DATE:{start_date.strftime('%Y%m%d')}",
        f"DTEND;VALUE=DATE:{end_date.strftime('%Y%m%d')}",
        f"SUMMARY:{title}",
        f"DESCRIPTION:{description}",
        f"URL:{event_url}",
        f"STATUS:{ics_status}",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(lines) + "\r\n"
