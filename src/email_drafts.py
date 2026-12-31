"""Create local, unsent review-request email drafts for eligible customers."""

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

from .eligibility import (
    MILESTONE_CATEGORY,
    PRODUCT_USAGE_CATEGORY,
    SUBSCRIPTION_CATEGORY,
    SUPPORT_CATEGORY,
    EligibleCustomer,
    find_eligible_customers,
    load_customers,
)


TRACKING_CSV_PATH = (
    Path(__file__).resolve().parent.parent / "data" / "review_requests.csv"
)
_TRACKING_FIELDS = (
    "customer_id",
    "request_date",
    "matched_categories",
    "matched_triggers",
    "request_status",
)
_PREVIOUS_REQUEST_STATUSES = {"drafted", "sent"}


@dataclass(frozen=True)
class EmailDraft:
    recipient: str
    subject: str
    body: str


def _load_previously_requested_customer_ids(tracking_csv_path: Path) -> Set[str]:
    if not tracking_csv_path.exists():
        return set()

    with tracking_csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != list(_TRACKING_FIELDS):
            raise ValueError(
                f"{tracking_csv_path} must have columns "
                f"{', '.join(_TRACKING_FIELDS)}"
            )
        return {
            row["customer_id"]
            for row in reader
            if (
                row.get("customer_id")
                and (row.get("request_status") or "").strip().lower()
                in _PREVIOUS_REQUEST_STATUSES
            )
        }


def _record_draft_request(
    tracking_csv_path: Path,
    eligible_customer: EligibleCustomer,
    request_date: date,
) -> None:
    write_header = not tracking_csv_path.exists()
    with tracking_csv_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=_TRACKING_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(
            {
                "customer_id": eligible_customer.customer_id,
                "request_date": request_date.isoformat(),
                "matched_categories": "; ".join(eligible_customer.triggers),
                "matched_triggers": "; ".join(
                    trigger
                    for triggers in eligible_customer.triggers.values()
                    for trigger in triggers
                ),
                "request_status": "drafted",
            }
        )


def _experience_sentences(
    customer: Dict[str, str], eligible_customer: EligibleCustomer
) -> List[str]:
    category_priority = {
        SUPPORT_CATEGORY: 0,
        SUBSCRIPTION_CATEGORY: 1,
        MILESTONE_CATEGORY: 2,
        PRODUCT_USAGE_CATEGORY: 3,
    }
    experiences: List[Tuple[int, str]] = []

    def add_experience(category: str, sentence: str) -> None:
        experiences.append((category_priority[category], sentence))

    plugin_name = eligible_customer.plugin_name or "Conversios"
    product_triggers = eligible_customer.triggers.get(PRODUCT_USAGE_CATEGORY, [])

    if "Frequently visit the dashboard" in product_triggers:
        add_experience(
            PRODUCT_USAGE_CATEGORY,
            "It sounds like your dashboard has become a regular stop; we hope "
            "it makes it easy to keep tabs on your results.",
        )
    elif "Used the plugin for at least one month" in product_triggers:
        add_experience(
            PRODUCT_USAGE_CATEGORY,
            f"We hope {plugin_name} has settled into your workflow and is "
            "making day-to-day work easier.",
        )
    elif "Successfully installed the plugin" in product_triggers:
        add_experience(
            PRODUCT_USAGE_CATEGORY,
            f"Thanks for setting up {plugin_name}; we hope it's useful in "
            "your day-to-day work.",
        )

    if MILESTONE_CATEGORY in eligible_customer.triggers:
        conversions = customer["tracked_conversions"]
        add_experience(
            MILESTONE_CATEGORY,
            f"Nice work reaching {conversions} tracked conversions; that's "
            "a real milestone.",
        )

    subscription_triggers = eligible_customer.triggers.get(
        SUBSCRIPTION_CATEGORY, []
    )
    if "Returned to Conversios after cancelling their subscription" in (
        subscription_triggers
    ):
        add_experience(
            SUBSCRIPTION_CATEGORY,
            "Welcome back to Conversios; it's good to have you with us again.",
        )
    elif "Subscription renewal or upgrade" in subscription_triggers:
        renewed = customer.get("subscription_renewed") == "true"
        upgraded = customer.get("upgraded_to_paid") == "true"
        if renewed and upgraded:
            add_experience(
                SUBSCRIPTION_CATEGORY,
                "Thanks for renewing and upgrading to a paid plan; we "
                "appreciate you sticking with us.",
            )
        elif renewed:
            add_experience(
                SUBSCRIPTION_CATEGORY,
                "Thanks for renewing your subscription; we appreciate you "
                "sticking with us.",
            )
        elif upgraded:
            add_experience(
                SUBSCRIPTION_CATEGORY,
                "Congratulations on moving to a paid plan; I hope it's "
                "working well for you.",
            )

    support_triggers = eligible_customer.triggers.get(SUPPORT_CATEGORY, [])
    if "Requested feature was developed and released" in support_triggers:
        add_experience(
            SUPPORT_CATEGORY,
            "You suggested a feature that's now part of the product; thanks "
            "for helping us improve it.",
        )
    elif "Successfully resolved support ticket" in support_triggers:
        add_experience(
            SUPPORT_CATEGORY,
            "I hope the support resolution got things back on track.",
        )
    elif "Reported plugin conflict or glitch was successfully fixed" in (
        support_triggers
    ):
        add_experience(
            SUPPORT_CATEGORY,
            "The issue you reported has been fixed; thanks for taking the "
            "time to let us know.",
        )

    experiences.sort(key=lambda experience: experience[0])
    return [sentence for _, sentence in experiences[:3]]


def _create_email_draft(
    customer: Dict[str, str], eligible_customer: EligibleCustomer
) -> EmailDraft:
    recipient = customer.get("email", "")
    if not recipient:
        raise ValueError(
            f"email is required for eligible customer {eligible_customer.customer_id}"
        )

    first_name = eligible_customer.first_name or "there"
    plugin_name = eligible_customer.plugin_name or "Conversios"
    experience = " ".join(_experience_sentences(customer, eligible_customer))
    body = (
        f"Hi {first_name},\n\n"
        f"{experience}\n\n"
        f"If you have a moment, we'd appreciate an honest review of your "
        f"experience with {plugin_name}. Your perspective helps us understand "
        "what's working and where we can improve. There's no obligation; thank "
        "you for considering it.\n\n"
        "Thank you,\n"
        "The Conversios team"
    )

    return EmailDraft(
        recipient=recipient,
        subject=f"How has {plugin_name} been working for you?",
        body=body,
    )


def generate_email_drafts(
    customers: List[Dict[str, str]],
    evaluation_date: Optional[date] = None,
    tracking_csv_path: Optional[Path] = None,
) -> List[EmailDraft]:
    """Return unsent, unrequested-customer drafts and record each as drafted."""
    if tracking_csv_path is None:
        tracking_csv_path = TRACKING_CSV_PATH

    customer_by_id = {}
    for customer in customers:
        customer_id = customer.get("customer_id", "")
        if not customer_id:
            continue
        if customer_id in customer_by_id:
            raise ValueError(f"duplicate customer_id: {customer_id}")
        customer_by_id[customer_id] = customer

    previously_requested = _load_previously_requested_customer_ids(
        tracking_csv_path
    )
    eligible_customers = find_eligible_customers(customers, evaluation_date)
    drafts = []
    request_date = evaluation_date or date.today()
    for eligible_customer in eligible_customers:
        if eligible_customer.customer_id in previously_requested:
            continue

        customer = customer_by_id.get(eligible_customer.customer_id)
        if customer is None:
            raise ValueError(
                "no source customer row found for "
                f"{eligible_customer.customer_id}"
            )
        drafts.append(_create_email_draft(customer, eligible_customer))
        _record_draft_request(
            tracking_csv_path,
            eligible_customer,
            request_date,
        )
        previously_requested.add(eligible_customer.customer_id)
    return drafts


def main() -> None:
    drafts = generate_email_drafts(load_customers())
    if not drafts:
        print("No new email drafts were created; no email was sent.")
        return

    for draft in drafts:
        print(f"To: {draft.recipient}")
        print(f"Subject: {draft.subject}")
        print()
        print(draft.body)
        print("\n" + "-" * 72 + "\n")


if __name__ == "__main__":
    main()
