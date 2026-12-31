"""Create local, human-approved draft replies for dummy customer reviews."""

import csv
from datetime import date
from pathlib import Path
from typing import Dict, List


DATA_DIRECTORY = Path(__file__).resolve().parent.parent / "data"
CUSTOMERS_CSV_PATH = DATA_DIRECTORY / "customers.csv"
REVIEWS_CSV_PATH = DATA_DIRECTORY / "customer_reviews.csv"
REPLY_DRAFTS_CSV_PATH = DATA_DIRECTORY / "review_reply_drafts.csv"

CUSTOMER_FIELDS = (
    "customer_id",
    "first_name",
    "email",
    "plugin_name",
)
REVIEW_FIELDS = (
    "review_id",
    "customer_id",
    "plugin_name",
    "review_date",
    "rating",
    "review_text",
)
REPLY_DRAFT_FIELDS = (
    "reply_id",
    "review_id",
    "customer_id",
    "plugin_name",
    "suggested_reply",
    "reply_status",
)
ALLOWED_REPLY_STATUSES = ("pending_approval", "approved", "rejected")


def normalize_reply_status(status: str) -> str:
    normalized_status = (status or "").strip().lower()
    if normalized_status not in ALLOWED_REPLY_STATUSES:
        raise ValueError(
            "reply_status must be pending_approval, approved, or rejected"
        )
    return normalized_status


def validate_reply_drafts(reply_drafts_csv_path: Path) -> List[Dict[str, str]]:
    if not reply_drafts_csv_path.exists():
        return []

    with reply_drafts_csv_path.open(
        "r", newline="", encoding="utf-8"
    ) as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != REPLY_DRAFT_FIELDS:
            raise ValueError(
                f"{reply_drafts_csv_path} must have columns "
                f"{', '.join(REPLY_DRAFT_FIELDS)}"
            )
        drafts = list(reader)

    seen_reply_ids = set()
    for draft in drafts:
        reply_id = (draft.get("reply_id") or "").strip()
        if not reply_id:
            raise ValueError("reply_id is required")
        if reply_id in seen_reply_ids:
            raise ValueError(f"duplicate reply_id: {reply_id}")
        seen_reply_ids.add(reply_id)
        draft["reply_id"] = reply_id
        draft["reply_status"] = normalize_reply_status(
            draft.get("reply_status", "")
        )

    return drafts


def load_csv(csv_path: Path, required_fields) -> List[Dict[str, str]]:
    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = tuple(reader.fieldnames or ())
        missing_fields = [
            field for field in required_fields if field not in fieldnames
        ]
        if missing_fields:
            raise ValueError(
                f"{csv_path} is missing columns {', '.join(missing_fields)}"
            )
        return list(reader)


def validate_reviews(
    customers_csv_path: Path,
    reviews_csv_path: Path,
) -> List[Dict[str, str]]:
    customers = load_csv(customers_csv_path, CUSTOMER_FIELDS)
    customer_by_id = {customer["customer_id"]: customer for customer in customers}
    reviews = load_csv(reviews_csv_path, REVIEW_FIELDS)

    seen_review_ids = set()
    for review in reviews:
        review_id = review["review_id"].strip()
        if not review_id:
            raise ValueError("review_id is required")
        if review_id in seen_review_ids:
            raise ValueError(f"duplicate review_id: {review_id}")
        seen_review_ids.add(review_id)

        customer_id = review["customer_id"].strip()
        if customer_id not in customer_by_id:
            raise ValueError(f"unknown customer_id: {customer_id}")

        if review["plugin_name"].strip() != customer_by_id[customer_id]["plugin_name"]:
            raise ValueError(
                f"plugin_name for customer {customer_id} does not match "
                "customers.csv"
            )

        review_date = review.get("review_date", "")
        try:
            parsed_review_date = date.fromisoformat(review_date)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"review_date for review {review_id} must use YYYY-MM-DD format"
            ) from error
        if parsed_review_date.isoformat() != review_date:
            raise ValueError(
                f"review_date for review {review_id} must use YYYY-MM-DD format"
            )

        try:
            rating = int(review["rating"])
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"rating for review {review_id} must be a whole number from 1 to 5"
            ) from error
        if rating not in range(1, 6):
            raise ValueError(
                f"rating for review {review_id} must be from 1 to 5"
            )

    return reviews


POSITIVE_WORDS = (
    "accurate",
    "easy",
    "excellent",
    "great",
    "helpful",
    "love",
    "recommend",
    "useful",
    "works",
)
NEGATIVE_WORDS = (
    "broken",
    "bug",
    "confusing",
    "crash",
    "difficult",
    "disappointed",
    "error",
    "frustrated",
    "issue",
    "not working",
    "problem",
    "slow",
)


def select_reply_category(rating: int, review_text: str) -> str:
    text = review_text.lower()
    positive_count = sum(word in text for word in POSITIVE_WORDS)
    negative_count = sum(word in text for word in NEGATIVE_WORDS)

    if 1 <= rating <= 5:
        if rating >= 4:
            rating_score = 1
        elif rating <= 2:
            rating_score = -1
        else:
            rating_score = 0
    else:
        raise ValueError("rating must be from 1 to 5")

    combined_score = positive_count - negative_count + rating_score

    # Mixed signals take precedence over rating alone.
    if positive_count and negative_count:
        return "mixed"
    if negative_count and (rating <= 2 or combined_score < 0):
        return "negative"
    if positive_count and (rating >= 4 or combined_score > 0):
        return "positive"
    return "mixed"


def generate_reply(
    category: str,
    customer_first_name: str,
    plugin_name: str,
) -> str:
    if category == "positive":
        return (
            f"Thank you, {customer_first_name}, for sharing this feedback about "
            f"{plugin_name}. We're glad to hear about your experience and "
            "appreciate you taking the time to leave a review."
        )
    if category == "negative":
        return (
            f"Thank you, {customer_first_name}, for telling us about your "
            f"experience with {plugin_name}. We're sorry this has been "
            "difficult and appreciate you highlighting where improvements "
            "are needed."
        )
    if category == "mixed":
        return (
            f"Thank you, {customer_first_name}, for your thoughtful feedback "
            f"about {plugin_name}. We appreciate both what is working and "
            "where your experience could be better."
        )
    raise ValueError(f"unknown reply category: {category}")


def _load_existing_reply_review_ids(reply_drafts_csv_path: Path) -> set:
    drafts = validate_reply_drafts(reply_drafts_csv_path)
    if not drafts:
        return set()
    return {
        draft["review_id"]
        for draft in drafts
        if draft.get("review_id")
    }


def generate_reply_drafts(
    customers_csv_path: Path = CUSTOMERS_CSV_PATH,
    reviews_csv_path: Path = REVIEWS_CSV_PATH,
    reply_drafts_csv_path: Path = REPLY_DRAFTS_CSV_PATH,
) -> List[Dict[str, str]]:
    customers = load_csv(customers_csv_path, CUSTOMER_FIELDS)
    customer_by_id = {customer["customer_id"]: customer for customer in customers}
    reviews = validate_reviews(customers_csv_path, reviews_csv_path)
    existing_review_ids = _load_existing_reply_review_ids(reply_drafts_csv_path)
    write_header = not reply_drafts_csv_path.exists()
    new_drafts = []

    with reply_drafts_csv_path.open(
        "a", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=REPLY_DRAFT_FIELDS)
        if write_header:
            writer.writeheader()

        for review in reviews:
            if review["review_id"] in existing_review_ids:
                continue

            rating = int(review["rating"])
            category = select_reply_category(rating, review["review_text"])
            customer = customer_by_id[review["customer_id"]]
            draft = {
                "reply_id": f"REPLY-{review['review_id']}",
                "review_id": review["review_id"],
                "customer_id": review["customer_id"],
                "plugin_name": review["plugin_name"],
                "suggested_reply": generate_reply(
                    category,
                    customer["first_name"],
                    review["plugin_name"],
                ),
                "reply_status": "pending_approval",
            }
            writer.writerow(draft)
            new_drafts.append(draft)
            existing_review_ids.add(review["review_id"])

    return new_drafts


def process_reply_draft(
    reply_id: str,
    new_status: str,
    reply_drafts_csv_path: Path = REPLY_DRAFTS_CSV_PATH,
) -> bool:
    """Update a pending reply draft, or return False if it cannot be processed."""
    normalized_new_status = normalize_reply_status(new_status)
    if normalized_new_status not in ("approved", "rejected"):
        raise ValueError("status must be approved or rejected")

    drafts = validate_reply_drafts(reply_drafts_csv_path)

    matching_drafts = [
        draft for draft in drafts if draft["reply_id"] == reply_id.strip()
    ]
    if not matching_drafts:
        return False

    draft = matching_drafts[0]
    if draft["reply_status"] != "pending_approval":
        return False

    draft["reply_status"] = normalized_new_status
    with reply_drafts_csv_path.open(
        "w", newline="", encoding="utf-8"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=REPLY_DRAFT_FIELDS)
        writer.writeheader()
        writer.writerows(drafts)

    return True


def main() -> None:
    generate_reply_drafts()
    print("Review reply drafts remain local and require human approval.")

    drafts = validate_reply_drafts(REPLY_DRAFTS_CSV_PATH)

    pending_drafts = [
        draft
        for draft in drafts
        if draft["reply_status"] == "pending_approval"
    ]
    if not pending_drafts:
        print("There are no pending reply drafts.")
        return

    print("Pending reply drafts:")
    for draft in pending_drafts:
        print(f"{draft['reply_id']} - {draft['plugin_name']}")

    try:
        reply_id = input("Reply ID: ").strip()
        requested_status = input("Decision (approved/rejected): ").strip()
        updated = process_reply_draft(
            reply_id,
            requested_status,
        )
    except (EOFError, KeyboardInterrupt):
        print("Approval workflow cancelled.")
        return
    except ValueError as error:
        print(f"Invalid input: {error}")
        return

    if updated:
        print("Reply status updated.")
    else:
        print(
            "Reply ID was not found or is no longer pending approval."
        )


if __name__ == "__main__":
    main()
