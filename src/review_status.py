"""Platform-specific review lookup using a separate follow-up review-status CSV."""

import csv
from datetime import date
from pathlib import Path
from typing import Iterable

from .follow_up_policy import normalize_platform
from .follow_up_storage import parse_iso_date


REVIEW_STATUS_FIELDS = (
    "review_id",
    "customer_id",
    "requested_platform",
    "review_date",
)


def load_review_status(path: Path) -> Iterable[dict]:
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as csv_file:
            csv.DictWriter(csv_file, fieldnames=REVIEW_STATUS_FIELDS).writeheader()
        return []
    with path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != REVIEW_STATUS_FIELDS:
            raise ValueError(
                f"{path} must have columns {', '.join(REVIEW_STATUS_FIELDS)}"
            )
        return list(reader)


def has_requested_platform_review(
    path: Path,
    *,
    customer_id: str,
    requested_platform: str,
    initial_sent_date: date,
    as_of_date: date,
) -> bool:
    normalize_platform(requested_platform)
    for row in load_review_status(path):
        if row["customer_id"] != customer_id:
            continue
        normalize_platform(row["requested_platform"])
        if row["requested_platform"] != requested_platform:
            continue
        review_date = parse_iso_date(row["review_date"], "review_date")
        if initial_sent_date <= review_date <= as_of_date:
            return True
    return False
