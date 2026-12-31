"""Orchestrate local, draft-only Follow-up Agent campaigns."""

import argparse
from datetime import date
from pathlib import Path
from typing import Dict, Optional

from .follow_up_policy import evaluate_campaign, normalize_platform
from .follow_up_storage import (
    append_event,
    load_campaigns,
    load_events,
    parse_iso_date,
    start_campaign,
    write_campaigns,
)
from .review_status import has_requested_platform_review


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CAMPAIGNS_PATH = DATA_DIR / "follow_up_campaigns.csv"
EVENTS_PATH = DATA_DIR / "follow_up_events.csv"
REVIEWS_PATH = DATA_DIR / "follow_up_reviews.csv"


def _event_types(events, campaign_id: str):
    return {
        event["event_type"]
        for event in events
        if event["campaign_id"] == campaign_id
    }


def _optional_date(row: Dict[str, str], field: str):
    value = row[field]
    return parse_iso_date(value, field) if value else None


def record_reminder_sent(
    campaigns_path: Path,
    events_path: Path,
    *,
    campaign_id: str,
    reminder: str,
    sent_date: date,
) -> None:
    if reminder not in ("first", "final"):
        raise ValueError("reminder must be 'first' or 'final'")
    campaigns = load_campaigns(campaigns_path)
    row = next((r for r in campaigns if r["campaign_id"] == campaign_id), None)
    if row is None:
        raise ValueError("unknown campaign_id")
    event_type = f"{reminder}_reminder_sent"
    events = load_events(events_path)
    if event_type not in _event_types(events, campaign_id):
        append_event(
            events_path,
            campaign_id=campaign_id,
            customer_id=row["customer_id"],
            event_type=event_type,
            event_date=sent_date,
        )
    row[f"{reminder}_reminder_sent_date"] = sent_date.isoformat()
    if reminder == "final":
        row["campaign_status"] = "stopped_final_reminder"
        row["stop_reason"] = "final_reminder_sent"
        row["stop_date"] = sent_date.isoformat()
    write_campaigns(campaigns_path, campaigns)


def process_campaign(
    row: Dict[str, str],
    *,
    as_of_date: date,
    campaigns_path: Path,
    events_path: Path,
    reviews_path: Path,
) -> Dict[str, str]:
    normalize_platform(row["requested_platform"])
    initial_sent = parse_iso_date(row["initial_sent_date"], "initial_sent_date")
    events = load_events(events_path)
    event_types = _event_types(events, row["campaign_id"])
    for reminder in ("first", "final"):
        event_type = f"{reminder}_reminder_sent"
        sent_event = next(
            (
                event
                for event in events
                if event["campaign_id"] == row["campaign_id"]
                and event["event_type"] == event_type
            ),
            None,
        )
        if sent_event is not None:
            row[f"{reminder}_reminder_sent_date"] = sent_event["event_date"]
    if "final_reminder_sent" in event_types:
        row["campaign_status"] = "stopped_final_reminder"
        row["stop_reason"] = "final_reminder_sent"

    review_received = has_requested_platform_review(
        reviews_path,
        customer_id=row["customer_id"],
        requested_platform=row["requested_platform"],
        initial_sent_date=initial_sent,
        as_of_date=as_of_date,
    )
    bounced = "email_bounced" in event_types
    unsubscribed = bool(
        {"unsubscribe", "unsubscribe_or_opt_out", "opt_out"} & event_types
    )
    manually_stopped = "manual_stop" in event_types

    decision = evaluate_campaign(
        initial_sent_date=initial_sent,
        as_of_date=as_of_date,
        requested_platform=row["requested_platform"],
        platform_review_received=review_received,
        bounced=bounced,
        unsubscribed=unsubscribed,
        manually_stopped=manually_stopped,
        campaign_status=row["campaign_status"],
        first_reminder_draft_date=_optional_date(row, "first_reminder_draft_date"),
        final_reminder_draft_date=_optional_date(row, "final_reminder_draft_date"),
        first_reminder_sent_date=_optional_date(row, "first_reminder_sent_date"),
        final_reminder_sent_date=_optional_date(row, "final_reminder_sent_date"),
    )

    if decision.action == "stop":
        row["campaign_status"] = (
            "stopped_final_reminder"
            if decision.reason == "final_reminder_sent"
            else "stopped"
        )
        row["stop_reason"] = decision.reason
        row["stop_date"] = as_of_date.isoformat()
        stop_event = {
            "review_received": "review_received",
            "email_bounced": "email_bounced",
            "unsubscribed": "unsubscribe",
            "manual_stop": "manual_stop",
            "campaign_expired": "campaign_expired",
            "final_reminder_sent": "final_reminder_sent",
        }.get(decision.reason)
        if stop_event and stop_event not in event_types:
            append_event(
                events_path,
                campaign_id=row["campaign_id"],
                customer_id=row["customer_id"],
                event_type=stop_event,
                event_date=as_of_date,
            )
    elif decision.action in ("create_first_draft", "create_final_draft"):
        reminder = "first" if decision.action == "create_first_draft" else "final"
        event_type = f"{reminder}_reminder_draft_created"
        if event_type not in event_types:
            append_event(
                events_path,
                campaign_id=row["campaign_id"],
                customer_id=row["customer_id"],
                event_type=event_type,
                event_date=as_of_date,
                details=f"{reminder.capitalize()} reminder draft/pending-send; no email sent",
            )
            row[f"{reminder}_reminder_draft_date"] = as_of_date.isoformat()
    row["last_evaluated_date"] = as_of_date.isoformat()
    return row


def process_campaigns(
    as_of_date: date,
    campaigns_path: Optional[Path] = None,
    events_path: Optional[Path] = None,
    reviews_path: Optional[Path] = None,
) -> None:
    campaigns_path = campaigns_path or CAMPAIGNS_PATH
    events_path = events_path or EVENTS_PATH
    reviews_path = reviews_path or REVIEWS_PATH
    campaigns = load_campaigns(campaigns_path)
    updated = [
        process_campaign(
            row,
            as_of_date=as_of_date,
            campaigns_path=campaigns_path,
            events_path=events_path,
            reviews_path=reviews_path,
        )
        for row in campaigns
    ]
    write_campaigns(campaigns_path, updated)


def main() -> None:
    parser = argparse.ArgumentParser(description="Local draft-only Follow-up Agent")
    parser.add_argument("--as-of-date", help="Evaluation date YYYY-MM-DD")
    parser.add_argument("--start-campaign")
    parser.add_argument("--request-id")
    parser.add_argument("--customer-id")
    parser.add_argument("--platform")
    parser.add_argument("--initial-sent-date")
    args = parser.parse_args()

    if args.start_campaign:
        required = (args.request_id, args.customer_id, args.platform, args.initial_sent_date)
        if not all(required):
            parser.error(
                "--start-campaign requires --request-id, --customer-id, "
                "--platform, and --initial-sent-date"
            )
        start_campaign(
            CAMPAIGNS_PATH,
            EVENTS_PATH,
            campaign_id=args.start_campaign,
            request_id=args.request_id,
            customer_id=args.customer_id,
            requested_platform=args.platform,
            initial_sent_date=parse_iso_date(args.initial_sent_date, "initial_sent_date"),
        )
        print("Campaign started with an explicit initial_sent event.")

    as_of = (
        parse_iso_date(args.as_of_date, "as_of_date")
        if args.as_of_date
        else date.today()
    )
    process_campaigns(as_of)
    print(
        "Follow-up processing complete. This prototype creates drafts/pending-send "
        "events only; no email is sent."
    )


if __name__ == "__main__":
    main()
