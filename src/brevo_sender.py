"""Controlled sending of existing email drafts through Brevo."""

import argparse
import csv
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable, Optional

from dotenv import load_dotenv

from .email_drafts import EmailDraft


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ENV_PATH = PROJECT_ROOT / ".env"
DEFAULT_RECIPIENTS_PATH = PROJECT_ROOT / "data" / "test_recipients.csv"
DEFAULT_RESULTS_PATH = PROJECT_ROOT / "data" / "brevo_send_results.csv"
BREVO_ENDPOINT = "https://api.brevo.com/v3/smtp/email"
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class BrevoSenderError(Exception):
    """Base error for controlled Brevo sending."""


class ConfigurationError(BrevoSenderError):
    pass


class RecipientError(BrevoSenderError):
    pass


class BrevoAPIError(BrevoSenderError):
    pass


def normalize_email(email: str) -> str:
    return email.strip().lower()


def load_config(env_path: Path = DEFAULT_ENV_PATH) -> tuple[str, str, str]:
    load_dotenv(dotenv_path=str(env_path), override=False)
    api_key = os.getenv("BREVO_API_KEY", "").strip()
    sender_email = os.getenv("BREVO_SENDER_EMAIL", "").strip()
    sender_name = os.getenv("BREVO_SENDER_NAME", "").strip()
    if not api_key:
        raise ConfigurationError("BREVO_API_KEY is missing.")
    if not sender_email or not sender_name:
        raise ConfigurationError(
            "BREVO_SENDER_EMAIL and BREVO_SENDER_NAME are required."
        )
    if not EMAIL_PATTERN.match(normalize_email(sender_email)):
        raise ConfigurationError("BREVO_SENDER_EMAIL is invalid.")
    return api_key, sender_email, sender_name


def load_test_recipients(
    recipients_path: Path = DEFAULT_RECIPIENTS_PATH,
) -> dict[str, str]:
    if not recipients_path.exists():
        raise RecipientError(
            f"Test recipient CSV does not exist: {recipients_path}"
        )

    recipients: dict[str, str] = {}
    with recipients_path.open("r", newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.reader(csv_file)
        try:
            header = next(reader)
        except StopIteration as error:
            raise RecipientError(
                "Test recipient CSV is missing a header."
            ) from error
        if [field.strip() for field in header] != ["name", "email"]:
            raise RecipientError(
                "Test recipient CSV header must be exactly name,email."
            )

        for line_number, row in enumerate(reader, start=2):
            if len(row) != 2:
                raise RecipientError(
                    f"Invalid CSV row on line {line_number}."
                )
            name = row[0].strip()
            email = normalize_email(row[1])
            if not name:
                raise RecipientError(
                    f"Missing recipient name on CSV line {line_number}."
                )
            if not EMAIL_PATTERN.match(email):
                raise RecipientError(
                    f"Invalid recipient address on CSV line {line_number}."
                )
            if email in recipients:
                raise RecipientError(
                    f"Duplicate recipient address on CSV line {line_number}: "
                    f"{email}"
                )
            recipients[email] = name
    if not recipients:
        raise RecipientError("Test recipient CSV contains no recipients.")
    return recipients


def validate_test_recipient(
    email: str,
    recipients_path: Path = DEFAULT_RECIPIENTS_PATH,
) -> tuple[str, str]:
    normalized = normalize_email(email)
    if not EMAIL_PATTERN.match(normalized):
        raise RecipientError("Invalid recipient address.")
    recipients = load_test_recipients(recipients_path)
    if normalized not in recipients:
        raise RecipientError("Recipient is not in the test-recipient allowlist.")
    return normalized, recipients[normalized]


def revalidate_test_recipient(
    email: str,
    recipients_path: Path = DEFAULT_RECIPIENTS_PATH,
) -> None:
    validate_test_recipient(email, recipients_path)


def request_manual_approval(
    draft: EmailDraft,
    test_recipient: str,
    sender_name: str,
    sender_email: str,
    input_func: Callable[[str], str] = input,
) -> bool:
    print(f"Sender: {sender_name} <{sender_email}>")
    print(f"Selected test recipient: {test_recipient}")
    print(f"Original draft recipient: {draft.recipient}")
    print(f"Subject: {draft.subject}")
    print("Body:")
    print(draft.body)
    try:
        response = input_func("Type exactly SEND to approve: ")
    except (EOFError, KeyboardInterrupt):
        return False
    return response == "SEND"


def _utc_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def record_send_result(
    results_path: Path,
    original_recipient: str,
    test_recipient: str,
    subject: str,
    status: str,
    message_id: str = "",
    error_information: str = "",
) -> None:
    fieldnames = [
        "Timestamp",
        "Original draft recipient",
        "Actual test recipient",
        "Subject",
        "Sending status",
        "Brevo message ID",
        "Error information",
    ]
    results_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not results_path.exists() or results_path.stat().st_size == 0
    with results_path.open("a", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        writer.writerow(
            {
                "Timestamp": _utc_timestamp(),
                "Original draft recipient": original_recipient,
                "Actual test recipient": test_recipient,
                "Subject": subject,
                "Sending status": status,
                "Brevo message ID": message_id,
                "Error information": error_information,
            }
        )


def send_approved_draft(
    draft: EmailDraft,
    test_recipient: str,
    api_key: str,
    sender_email: str,
    sender_name: str,
    manually_approved: bool,
    recipients_path: Path = DEFAULT_RECIPIENTS_PATH,
    urlopen_func: Callable = urllib.request.urlopen,
) -> dict:
    if not manually_approved:
        raise BrevoSenderError("Manual approval was not provided.")

    normalized_test_recipient = normalize_email(test_recipient)
    if normalized_test_recipient == normalize_email(draft.recipient):
        raise RecipientError(
            "The actual test recipient must differ from the original draft recipient."
        )

    revalidate_test_recipient(normalized_test_recipient, recipients_path)
    payload = {
        "sender": {"name": sender_name, "email": sender_email},
        "to": [{"email": normalized_test_recipient}],
        "subject": draft.subject,
        "textContent": draft.body,
    }
    request = urllib.request.Request(
        BREVO_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": api_key,
            "accept": "application/json",
            "content-type": "application/json",
        },
        method="POST",
    )

    try:
        with urlopen_func(request, timeout=30) as response:
            status = getattr(response, "status", None)
            response_body = response.read()
            if status is not None and status >= 400:
                raise BrevoAPIError(
                    f"Brevo API returned HTTP status {status}."
                )
    except urllib.error.HTTPError as error:
        raise BrevoAPIError(
            f"Brevo API returned HTTP status {error.code}: "
            f"{error.reason}"
        ) from error
    except urllib.error.URLError as error:
        raise BrevoSenderError(
            f"Network error while contacting Brevo: {error.reason}"
        ) from error

    try:
        response_data = json.loads(response_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise BrevoAPIError("Brevo returned an invalid JSON response.") from error
    if not isinstance(response_data, dict):
        raise BrevoAPIError("Brevo returned an unexpected API response.")
    if "messageId" not in response_data:
        raise BrevoAPIError(
            "Brevo response did not include a message ID."
        )
    return response_data


def send_with_manual_approval(
    draft: EmailDraft,
    test_recipient: str,
    recipients_path: Path = DEFAULT_RECIPIENTS_PATH,
    results_path: Path = DEFAULT_RESULTS_PATH,
    env_path: Path = DEFAULT_ENV_PATH,
    input_func: Callable[[str], str] = input,
    urlopen_func: Callable = urllib.request.urlopen,
) -> dict:
    api_key, sender_email, sender_name = load_config(env_path)
    normalized, _ = validate_test_recipient(test_recipient, recipients_path)
    if normalized == normalize_email(draft.recipient):
        raise RecipientError(
            "The actual test recipient must differ from the original draft recipient."
        )

    approved = request_manual_approval(
        draft, normalized, sender_name, sender_email, input_func
    )
    if not approved:
        record_send_result(
            results_path,
            draft.recipient,
            normalized,
            draft.subject,
            "cancelled",
            error_information="Manual approval was not granted.",
        )
        return {}

    revalidate_test_recipient(normalized, recipients_path)
    try:
        response = send_approved_draft(
            draft,
            normalized,
            api_key,
            sender_email,
            sender_name,
            manually_approved=True,
            recipients_path=recipients_path,
            urlopen_func=urlopen_func,
        )
    except (BrevoSenderError, OSError) as error:
        record_send_result(
            results_path,
            draft.recipient,
            normalized,
            draft.subject,
            "failed",
            error_information=str(error),
        )
        raise

    record_send_result(
        results_path,
        draft.recipient,
        normalized,
        draft.subject,
        "sent",
        message_id=str(response.get("messageId", "")),
    )
    return response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Route an existing draft to an approved internal test recipient."
    )
    parser.add_argument("--test-recipient", required=True)
    parser.add_argument("--original-recipient", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--body", required=True)
    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    draft = EmailDraft(
        recipient=args.original_recipient,
        subject=args.subject,
        body=args.body,
    )
    try:
        send_with_manual_approval(draft, args.test_recipient)
    except BrevoSenderError as error:
        print(f"Sending cancelled or failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
