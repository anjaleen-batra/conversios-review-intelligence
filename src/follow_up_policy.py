"""Deterministic policy decisions for Follow-up Agent campaigns."""

from dataclasses import dataclass
from datetime import date
from typing import Optional


SUPPORTED_PLATFORMS = ("Shopify App Store", "WordPress.org")


@dataclass(frozen=True)
class PolicyDecision:
    action: str
    reason: str


def normalize_platform(platform: str) -> str:
    normalized = (platform or "").strip()
    if normalized not in SUPPORTED_PLATFORMS:
        raise ValueError(
            "requested_platform must be 'Shopify App Store' or 'WordPress.org'"
        )
    return normalized


def evaluate_campaign(
    *,
    initial_sent_date: date,
    as_of_date: date,
    requested_platform: str,
    platform_review_received: bool,
    bounced: bool = False,
    unsubscribed: bool = False,
    manually_stopped: bool = False,
    campaign_status: str = "active",
    first_reminder_draft_date: Optional[date] = None,
    final_reminder_draft_date: Optional[date] = None,
    first_reminder_sent_date: Optional[date] = None,
    final_reminder_sent_date: Optional[date] = None,
) -> PolicyDecision:
    normalize_platform(requested_platform)
    if campaign_status not in ("active", "stopped", "stopped_final_reminder"):
        raise ValueError("invalid campaign_status")

    if as_of_date < initial_sent_date:
        raise ValueError("as_of_date cannot be before initial_sent_date")
    if campaign_status != "active":
        if campaign_status == "stopped_final_reminder":
            return PolicyDecision("stop", "final_reminder_sent")
        return PolicyDecision("stop", campaign_status)

    if final_reminder_sent_date is not None:
        return PolicyDecision("stop", "final_reminder_sent")
    if manually_stopped:
        return PolicyDecision("stop", "manual_stop")
    if bounced:
        return PolicyDecision("stop", "email_bounced")
    if unsubscribed:
        return PolicyDecision("stop", "unsubscribed")
    if platform_review_received:
        return PolicyDecision("stop", "review_received")

    elapsed = (as_of_date - initial_sent_date).days
    if elapsed > 14:
        return PolicyDecision("stop", "campaign_expired")

    if elapsed == 14:
        if final_reminder_draft_date is not None or final_reminder_sent_date is not None:
            return PolicyDecision("wait", "final_reminder_already_recorded")
        # In particular, if the scheduler first runs on Day 14, this is the
        # final reminder; no catch-up first reminder is created.
        return PolicyDecision("create_final_draft", "day_14")

    if 7 <= elapsed <= 13:
        if first_reminder_draft_date is not None or first_reminder_sent_date is not None:
            return PolicyDecision("wait", "first_reminder_already_recorded")
        return PolicyDecision("create_first_draft", "day_7_13")

    return PolicyDecision("wait", "not_due")
