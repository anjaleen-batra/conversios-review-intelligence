"""CSV storage helpers for Follow-up Agent campaigns and events."""

import csv
import uuid
from datetime import date
from pathlib import Path
from typing import Dict, Iterable, List, Optional


CAMPAIGN_FIELDS = (
    "campaign_id",
    "request_id",
    "customer_id",
    "requested_platform",
    "initial_sent_date",
    "first_reminder_draft_date",
    "final_reminder_draft_date",
    "first_reminder_sent_date",
    "final_reminder_sent_date",
    "campaign_status",
    "stop_reason",
    "stop_date",
    "last_evaluated_date",
)

EVENT_FIELDS = (
    "event_id",
    "campaign_id",
    "customer_id",
    "event_type",
    "event_date",
    "details",
)


def parse_iso_date(value: str, field_name: str) -> date:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field_name} must use YYYY-MM-DD format") from error
    if parsed.isoformat() != value:
        raise ValueError(f"{field_name} must use YYYY-MM-DD format")
    return parsed


def _ensure_csv(path: Path, fields: Iterable[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        with path.open("r", newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            if tuple(reader.fieldnames or ()) != tuple(fields):
                raise ValueError(f"{path} must have columns {', '.join(fields)}")
        return
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        csv.DictWriter(csv_file, fieldnames=fields).writeheader()


def load_campaigns(path: Path) -> List[Dict[str, str]]:
    _ensure_csv(path, CAMPAIGN_FIELDS)
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def load_events(path: Path) -> List[Dict[str, str]]:
    _ensure_csv(path, EVENT_FIELDS)
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def append_event(
    path: Path,
    *,
    campaign_id: str,
    customer_id: str,
    event_type: str,
    event_date: date,
    details: str = "",
    event_id: Optional[str] = None,
) -> Dict[str, str]:
    _ensure_csv(path, EVENT_FIELDS)
    event = {
        "event_id": event_id or str(uuid.uuid4()),
        "campaign_id": campaign_id,
        "customer_id": customer_id,
        "event_type": event_type,
        "event_date": event_date.isoformat(),
        "details": details,
    }
    with path.open("a", newline="", encoding="utf-8") as csv_file:
        csv.DictWriter(csv_file, fieldnames=EVENT_FIELDS).writerow(event)
    return event


def write_campaigns(path: Path, campaigns: Iterable[Dict[str, str]]) -> None:
    _ensure_csv(path, CAMPAIGN_FIELDS)
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CAMPAIGN_FIELDS)
        writer.writeheader()
        writer.writerows(campaigns)


def start_campaign(
    campaigns_path: Path,
    events_path: Path,
    *,
    campaign_id: str,
    request_id: str,
    customer_id: str,
    requested_platform: str,
    initial_sent_date: date,
) -> Dict[str, str]:
    from .follow_up_policy import normalize_platform

    normalize_platform(requested_platform)
    campaigns = load_campaigns(campaigns_path)
    existing = [row for row in campaigns if row["campaign_id"] == campaign_id]
    if existing:
        row = existing[0]
        if (
            row["request_id"] != request_id
            or row["customer_id"] != customer_id
            or row["requested_platform"] != requested_platform
            or row["initial_sent_date"] != initial_sent_date.isoformat()
        ):
            raise ValueError("campaign_id already exists with different values")
        events = load_events(events_path)
        if not any(
            event["campaign_id"] == campaign_id
            and event["event_type"] == "initial_sent"
            for event in events
        ):
            raise ValueError("existing campaign has no initial_sent event")
        return row

    row = {field: "" for field in CAMPAIGN_FIELDS}
    row.update(
        {
            "campaign_id": campaign_id,
            "request_id": request_id,
            "customer_id": customer_id,
            "requested_platform": requested_platform,
            "initial_sent_date": initial_sent_date.isoformat(),
            "campaign_status": "active",
        }
    )
    campaigns.append(row)
    write_campaigns(campaigns_path, campaigns)
    append_event(
        events_path,
        campaign_id=campaign_id,
        customer_id=customer_id,
        event_type="initial_sent",
        event_date=initial_sent_date,
        details="Explicit initial send recorded",
    )
    return row
