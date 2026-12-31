import csv
import tempfile
import unittest
from pathlib import Path

from src.review_management import (
    REPLY_DRAFT_FIELDS,
    REVIEW_FIELDS,
    generate_reply_drafts,
    normalize_reply_status,
    process_reply_draft,
    select_reply_category,
    validate_reply_drafts,
    validate_reviews,
)


class ReviewManagementTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.customers_path = self.directory / "customers.csv"
        self.reviews_path = self.directory / "customer_reviews.csv"
        self.reply_drafts_path = self.directory / "review_reply_drafts.csv"
        self.write_customers()
        self.write_reply_drafts_header()

    def tearDown(self):
        self.temporary_directory.cleanup()

    def write_customers(self):
        with self.customers_path.open(
            "w", newline="", encoding="utf-8"
        ) as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=[
                    "customer_id",
                    "first_name",
                    "email",
                    "plugin_name",
                ],
            )
            writer.writeheader()
            writer.writerow(
                {
                    "customer_id": "CUST-001",
                    "first_name": "Avery",
                    "email": "avery@example.invalid",
                    "plugin_name": "Google Analytics for WooCommerce",
                }
            )
            writer.writerow(
                {
                    "customer_id": "CUST-002",
                    "first_name": "Jordan",
                    "email": "jordan@example.invalid",
                    "plugin_name": "Google Ads Conversion Tracking",
                }
            )

    def write_reply_drafts_header(self):
        with self.reply_drafts_path.open(
            "w", newline="", encoding="utf-8"
        ) as csv_file:
            csv.DictWriter(
                csv_file,
                fieldnames=REPLY_DRAFT_FIELDS,
            ).writeheader()

    def write_reviews(self, reviews):
        with self.reviews_path.open(
            "w", newline="", encoding="utf-8"
        ) as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=REVIEW_FIELDS)
            writer.writeheader()
            writer.writerows(reviews)

    def write_reply_drafts(self, drafts):
        with self.reply_drafts_path.open(
            "w", newline="", encoding="utf-8"
        ) as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=REPLY_DRAFT_FIELDS,
            )
            writer.writeheader()
            writer.writerows(drafts)

    def pending_draft(self, reply_id="REPLY-REV-1", status="pending_approval"):
        return {
            "reply_id": reply_id,
            "review_id": "REV-1",
            "customer_id": "CUST-001",
            "plugin_name": "Google Analytics for WooCommerce",
            "suggested_reply": "Thank you for your feedback.",
            "reply_status": status,
        }

    def review(self, review_id, customer_id="CUST-001", plugin_name=None,
               rating="5", review_text="Setup was easy and useful."):
        if plugin_name is None:
            plugin_name = "Google Analytics for WooCommerce"
        return {
            "review_id": review_id,
            "customer_id": customer_id,
            "plugin_name": plugin_name,
            "review_date": "2026-12-10",
            "rating": rating,
            "review_text": review_text,
        }

    def test_category_uses_rating_and_text(self):
        self.assertEqual(
            select_reply_category(5, "Useful reports, but setup is difficult."),
            "mixed",
        )
        self.assertEqual(
            select_reply_category(5, "The plugin is excellent and easy to use."),
            "positive",
        )
        self.assertEqual(
            select_reply_category(1, "The plugin is broken and not working."),
            "negative",
        )
        self.assertEqual(
            select_reply_category(1, "The plugin is excellent."),
            "mixed",
        )
        self.assertEqual(
            select_reply_category(1, "I have no specific details to add."),
            "mixed",
        )

    def test_validates_unknown_customer_plugin_and_duplicate_review_ids(self):
        with self.subTest("unknown customer"):
            self.write_reviews([self.review("REV-1", customer_id="CUST-999")])
            with self.assertRaisesRegex(ValueError, "unknown customer_id"):
                validate_reviews(self.customers_path, self.reviews_path)

        with self.subTest("plugin mismatch"):
            self.write_reviews(
                [
                    self.review(
                        "REV-1",
                        plugin_name="Google Ads Conversion Tracking",
                    )
                ]
            )
            with self.assertRaisesRegex(ValueError, "plugin_name"):
                validate_reviews(self.customers_path, self.reviews_path)

        with self.subTest("duplicate review id"):
            duplicate = self.review("REV-1")
            self.write_reviews([duplicate, dict(duplicate)])
            with self.assertRaisesRegex(ValueError, "duplicate review_id"):
                validate_reviews(self.customers_path, self.reviews_path)

    def test_validates_rating_values(self):
        for invalid_rating in ("0", "6", "not-a-rating"):
            with self.subTest(rating=invalid_rating):
                self.write_reviews(
                    [self.review("REV-1", rating=invalid_rating)]
                )
                with self.assertRaisesRegex(ValueError, "rating"):
                    validate_reviews(self.customers_path, self.reviews_path)

    def test_validates_invalid_review_dates(self):
        for invalid_date in ("2026-2-01", "2026-02-30", "02/01/2026"):
            with self.subTest(review_date=invalid_date):
                review = self.review("REV-1")
                review["review_date"] = invalid_date
                self.write_reviews([review])
                with self.assertRaisesRegex(ValueError, "review_date"):
                    validate_reviews(self.customers_path, self.reviews_path)

    def test_accepts_valid_review_dates(self):
        review = self.review("REV-1")
        review["review_date"] = "2026-02-28"
        self.write_reviews([review])
        self.assertEqual(
            validate_reviews(self.customers_path, self.reviews_path),
            [review],
        )

    def test_rejects_duplicate_reply_ids(self):
        duplicate_drafts = [
            self.pending_draft(" REPLY-REV-1 "),
            self.pending_draft("REPLY-REV-1"),
        ]
        self.write_reply_drafts(duplicate_drafts)

        with self.assertRaisesRegex(ValueError, "duplicate reply_id"):
            validate_reply_drafts(self.reply_drafts_path)

    def test_rejects_invalid_reply_statuses(self):
        for invalid_status in ("", "pending", "unknown"):
            with self.subTest(reply_status=invalid_status):
                draft = self.pending_draft()
                draft["reply_status"] = invalid_status
                self.write_reply_drafts([draft])
                with self.assertRaisesRegex(ValueError, "reply_status"):
                    validate_reply_drafts(self.reply_drafts_path)

    def test_normalizes_status_whitespace_and_casing(self):
        draft = self.pending_draft(status="  APPROVED  ")
        self.write_reply_drafts([draft])

        drafts = validate_reply_drafts(self.reply_drafts_path)
        self.assertEqual(drafts[0]["reply_status"], "approved")
        self.assertEqual(normalize_reply_status("  Pending_Approval "), "pending_approval")

    def test_processes_normalized_status_input(self):
        self.write_reply_drafts([self.pending_draft()])

        updated = process_reply_draft(
            "REPLY-REV-1",
            "  APPROVED ",
            self.reply_drafts_path,
        )

        self.assertTrue(updated)
        with self.reply_drafts_path.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            row = next(csv.DictReader(csv_file))
        self.assertEqual(row["reply_status"], "approved")

    def test_generates_pending_drafts_and_prevents_duplicates(self):
        self.write_reviews(
            [
                self.review("REV-1"),
                self.review(
                    "REV-2",
                    customer_id="CUST-002",
                    plugin_name="Google Ads Conversion Tracking",
                    rating="1",
                    review_text="The setup is difficult and the plugin is slow.",
                ),
            ]
        )

        first_drafts = generate_reply_drafts(
            self.customers_path,
            self.reviews_path,
            self.reply_drafts_path,
        )
        second_drafts = generate_reply_drafts(
            self.customers_path,
            self.reviews_path,
            self.reply_drafts_path,
        )

        self.assertEqual(len(first_drafts), 2)
        self.assertEqual(second_drafts, [])
        with self.reply_drafts_path.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            rows = list(csv.DictReader(csv_file))

        self.assertEqual(len(rows), 2)
        self.assertEqual(
            {row["reply_status"] for row in rows},
            {"pending_approval"},
        )
        self.assertIn(
            "Google Analytics for WooCommerce",
            rows[0]["suggested_reply"],
        )

    def test_successfully_approves_pending_draft(self):
        self.write_reply_drafts([self.pending_draft()])

        updated = process_reply_draft(
            "REPLY-REV-1",
            "approved",
            self.reply_drafts_path,
        )

        self.assertTrue(updated)
        with self.reply_drafts_path.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            row = next(csv.DictReader(csv_file))
        self.assertEqual(row["reply_status"], "approved")

    def test_successfully_rejects_pending_draft(self):
        self.write_reply_drafts([self.pending_draft()])

        updated = process_reply_draft(
            "REPLY-REV-1",
            "rejected",
            self.reply_drafts_path,
        )

        self.assertTrue(updated)
        with self.reply_drafts_path.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            row = next(csv.DictReader(csv_file))
        self.assertEqual(row["reply_status"], "rejected")

    def test_invalid_reply_id_is_handled_gracefully(self):
        self.write_reply_drafts([self.pending_draft()])

        updated = process_reply_draft(
            "REPLY-DOES-NOT-EXIST",
            "approved",
            self.reply_drafts_path,
        )

        self.assertFalse(updated)

    def test_cannot_process_already_reviewed_draft_again(self):
        for status in ("approved", "rejected"):
            with self.subTest(status=status):
                self.write_reply_drafts(
                    [self.pending_draft(status=status)]
                )
                updated = process_reply_draft(
                    "REPLY-REV-1",
                    "rejected" if status == "approved" else "approved",
                    self.reply_drafts_path,
                )
                self.assertFalse(updated)


if __name__ == "__main__":
    unittest.main()
