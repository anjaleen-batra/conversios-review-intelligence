import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from src.eligibility import (
    EligibleCustomer,
    PRODUCT_USAGE_CATEGORY,
    SUPPORT_CATEGORY,
)
from src.email_drafts import generate_email_drafts


def make_customer(customer_id, **overrides):
    customer = {
        "customer_id": customer_id,
        "first_name": "Taylor",
        "email": f"{customer_id.lower()}@example.invalid",
        "plugin_name": "Dummy Analytics Plugin",
        "plugin_installed": "true",
        "install_date": "2026-01-01",
        "tracked_conversions": "138",
        "subscription_renewed": "false",
        "upgraded_to_paid": "false",
        "returned_after_cancellation": "false",
        "support_ticket_resolved": "false",
        "feature_request_released": "false",
        "plugin_issue_fixed": "false",
        "dashboard_visits_30d": "0",
        "tutorial_visits_30d": "0",
        "review_submitted": "false",
    }
    customer.update(overrides)
    return customer


class EmailDraftTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.tracking_csv_path = (
            Path(self.temporary_directory.name) / "review_requests.csv"
        )

    def tearDown(self):
        self.temporary_directory.cleanup()

    def generate_drafts(self, customers, evaluation_date=None):
        return generate_email_drafts(
            customers,
            evaluation_date,
            tracking_csv_path=self.tracking_csv_path,
        )

    def write_tracking_record(self, customer_id, status):
        with self.tracking_csv_path.open(
            "w", newline="", encoding="utf-8"
        ) as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=[
                    "customer_id",
                    "request_date",
                    "matched_categories",
                    "matched_triggers",
                    "request_status",
                ],
            )
            writer.writeheader()
            writer.writerow(
                {
                    "customer_id": customer_id,
                    "request_date": "2026-03-01",
                    "matched_categories": SUPPORT_CATEGORY,
                    "matched_triggers": "Successfully resolved support ticket",
                    "request_status": status,
                }
            )

    def test_only_eligible_customers_receive_drafts(self):
        eligible = make_customer(
            "CUST-ELIGIBLE",
            first_name="Avery",
            email="avery@example.invalid",
        )
        ineligible = make_customer(
            "CUST-INELIGIBLE",
            plugin_installed="false",
            install_date="",
            tracked_conversions="0",
        )
        already_reviewed = make_customer(
            "CUST-REVIEWED",
            review_submitted="true",
        )

        drafts = self.generate_drafts(
            [eligible, ineligible, already_reviewed],
            evaluation_date=date(2026, 3, 1),
        )

        self.assertEqual(len(drafts), 1)
        self.assertEqual(drafts[0].recipient, "avery@example.invalid")

    def test_records_generated_draft_in_tracking_csv(self):
        customer = make_customer(
            "CUST-TRACKED",
            plugin_installed="false",
            install_date="",
            tracked_conversions="0",
            support_ticket_resolved="true",
        )

        self.generate_drafts(
            [customer],
            evaluation_date=date(2026, 3, 1),
        )

        with self.tracking_csv_path.open(
            "r", newline="", encoding="utf-8"
        ) as csv_file:
            rows = list(csv.DictReader(csv_file))

        self.assertEqual(
            rows,
            [
                {
                    "customer_id": "CUST-TRACKED",
                    "request_date": "2026-03-01",
                    "matched_categories": SUPPORT_CATEGORY,
                    "matched_triggers": "Successfully resolved support ticket",
                    "request_status": "drafted",
                }
            ],
        )

    def test_skips_customers_with_drafted_or_sent_tracking_records(self):
        customer = make_customer(
            "CUST-ALREADY-REQUESTED",
            plugin_installed="false",
            install_date="",
            tracked_conversions="0",
            support_ticket_resolved="true",
        )

        for status in ("drafted", "sent"):
            with self.subTest(status=status):
                self.write_tracking_record(customer["customer_id"], status)
                drafts = self.generate_drafts(
                    [customer],
                    evaluation_date=date(2026, 3, 1),
                )
                self.assertEqual(drafts, [])

    def test_allows_customer_without_previous_tracking_record(self):
        customer = make_customer("CUST-NO-REQUEST")
        self.assertFalse(self.tracking_csv_path.exists())

        drafts = self.generate_drafts(
            [customer],
            evaluation_date=date(2026, 3, 1),
        )

        self.assertEqual(len(drafts), 1)
        self.assertTrue(self.tracking_csv_path.exists())

    def test_draft_uses_original_csv_row_matched_by_customer_id(self):
        first = make_customer(
            "CUST-FIRST",
            email="first@example.invalid",
            plugin_name="First Plugin",
        )
        second = make_customer(
            "CUST-SECOND",
            email="second@example.invalid",
            plugin_name="Second Plugin",
        )

        matched_customers = [
            EligibleCustomer(
                customer_id="CUST-SECOND",
                first_name="Second",
                plugin_name="Second Plugin",
                triggers={
                    PRODUCT_USAGE_CATEGORY: ["Successfully installed the plugin"]
                },
            ),
            EligibleCustomer(
                customer_id="CUST-FIRST",
                first_name="First",
                plugin_name="First Plugin",
                triggers={
                    PRODUCT_USAGE_CATEGORY: ["Successfully installed the plugin"]
                },
            ),
        ]
        with patch(
            "src.email_drafts.find_eligible_customers",
            return_value=matched_customers,
        ):
            drafts = self.generate_drafts([first, second])

        self.assertEqual(
            [(draft.recipient, draft.subject) for draft in drafts],
            [
                ("second@example.invalid", "How has Second Plugin been working for you?"),
                ("first@example.invalid", "How has First Plugin been working for you?"),
            ],
        )

    def test_body_personalizes_with_customer_experience(self):
        customer = make_customer(
            "CUST-PERSONAL",
            first_name="Jordan",
            plugin_installed="false",
            install_date="",
            tracked_conversions="138",
            support_ticket_resolved="true",
        )

        drafts = self.generate_drafts(
            [customer],
            evaluation_date=date(2026, 3, 1),
        )

        body = drafts[0].body
        self.assertIn("Hi Jordan,", body)
        self.assertIn("Dummy Analytics Plugin", body)
        self.assertIn("Nice work reaching 138 tracked conversions", body)
        self.assertIn("support resolution got things back on track", body)
        self.assertNotIn("day-to-day work", body)
        self.assertNotIn("Achieved at least 100 tracked conversions", body)

    def test_body_selects_at_most_three_experiences(self):
        customer = make_customer(
            "CUST-MANY-EXPERIENCES",
            install_date="2025-01-01",
            tracked_conversions="138",
            subscription_renewed="true",
            upgraded_to_paid="true",
            returned_after_cancellation="true",
            support_ticket_resolved="true",
            feature_request_released="true",
            plugin_issue_fixed="true",
            dashboard_visits_30d="8",
        )

        draft = self.generate_drafts(
            [customer],
            evaluation_date=date(2026, 3, 1),
        )[0]
        experience = draft.body.split("\n\n")[1]

        self.assertEqual(len(experience.split(". ")), 3)
        self.assertIn("138 tracked conversions", experience)
        self.assertIn("Welcome back to Conversios", experience)
        self.assertIn("You suggested a feature", experience)
        self.assertNotIn("dashboard", experience)
        self.assertNotIn("at least a month", experience)
        self.assertNotIn("glad", experience.lower())

    def test_review_request_is_honest_and_optional(self):
        customer = make_customer("CUST-OPTIONAL")
        draft = self.generate_drafts(
            [customer],
            evaluation_date=date(2026, 3, 1),
        )[0]

        self.assertIn("an honest review", draft.body)
        self.assertIn("There's no obligation", draft.body)
        self.assertNotIn("positive review", draft.body.lower())


if __name__ == "__main__":
    unittest.main()
