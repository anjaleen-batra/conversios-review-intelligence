"""Generate in-memory review-request drafts and route one to an internal test recipient."""

import argparse
import sys
import tempfile
from pathlib import Path
from typing import Callable, Optional

from .brevo_sender import (
    BrevoSenderError,
    RecipientError,
    send_with_manual_approval,
)
from .email_drafts import EmailDraft, generate_email_drafts
from .eligibility import load_customers


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RECIPIENTS_PATH = PROJECT_ROOT / "data" / "test_recipients.csv"


def generate_available_drafts() -> tuple[list[EmailDraft], dict[str, str]]:
    customers = load_customers()
    customer_ids_by_recipient = {
        customer["email"].strip().lower(): customer["customer_id"]
        for customer in customers
        if customer.get("email") and customer.get("customer_id")
    }
    with tempfile.TemporaryDirectory() as temporary_directory:
        temporary_tracking_path = (
            Path(temporary_directory) / "review_requests.csv"
        )
        drafts = generate_email_drafts(
            customers,
            tracking_csv_path=temporary_tracking_path,
        )
    return drafts, customer_ids_by_recipient


def select_draft(
    drafts: list[EmailDraft],
    customer_ids_by_recipient: dict[str, str],
    customer_id: Optional[str] = None,
    recipient: Optional[str] = None,
) -> EmailDraft:
    if customer_id is not None:
        matches = [
            draft
            for draft in drafts
            if customer_ids_by_recipient.get(draft.recipient.strip().lower())
            == customer_id
        ]
        if not matches:
            raise ValueError(
                f"No generated draft found for customer ID {customer_id}."
            )
        if len(matches) > 1:
            raise ValueError(
                f"Multiple generated drafts found for customer ID {customer_id}."
            )
        return matches[0]

    if recipient is not None:
        normalized = recipient.strip().lower()
        matches = [
            draft
            for draft in drafts
            if draft.recipient.strip().lower() == normalized
        ]
        if not matches:
            raise ValueError(
                f"No generated draft found for recipient {recipient}."
            )
        if len(matches) > 1:
            raise ValueError(
                f"Multiple generated drafts found for recipient {recipient}."
            )
        return matches[0]

    raise ValueError("Select a draft using --customer-id or --recipient.")


def run_controlled_test(
    customer_id: Optional[str],
    recipient: Optional[str],
    test_recipient: str,
    sender: Callable = send_with_manual_approval,
) -> dict:
    drafts, customer_ids_by_recipient = generate_available_drafts()
    draft = select_draft(
        drafts,
        customer_ids_by_recipient,
        customer_id=customer_id,
        recipient=recipient,
    )
    if test_recipient.strip().lower() == draft.recipient.strip().lower():
        raise RecipientError(
            "The actual test recipient must differ from the original draft recipient."
        )
    return sender(draft, test_recipient)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate an in-memory review-request draft and route it to an internal test recipient."
    )
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--customer-id")
    selection.add_argument("--recipient")
    parser.add_argument("--test-recipient", required=True)
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        run_controlled_test(
            args.customer_id,
            args.recipient,
            args.test_recipient,
        )
    except (BrevoSenderError, ValueError) as error:
        print(f"Controlled test could not be started: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
