import unittest
from datetime import date

from src.eligibility import (
    FREQUENT_DASHBOARD_VISITS_THRESHOLD,
    PRODUCT_USAGE_CATEGORY,
    SUBSCRIPTION_CATEGORY,
    detect_customer_eligibility,
)


def make_customer(**overrides):
    customer = {
        "customer_id": "CUST-TEST",
        "first_name": "Taylor",
        "plugin_name": "Dummy Plugin",
        "plugin_installed": "true",
        "install_date": "2026-01-31",
        "tracked_conversions": "100",
        "subscription_renewed": "true",
        "upgraded_to_paid": "true",
        "returned_after_cancellation": "true",
        "support_ticket_resolved": "true",
        "feature_request_released": "true",
        "plugin_issue_fixed": "true",
        "dashboard_visits_30d": "4",
        "tutorial_visits_30d": "0",
        "review_submitted": "false",
    }
    customer.update(overrides)
    return customer


class EligibilityTests(unittest.TestCase):
    def test_records_all_nine_triggers_without_duplicate_subscription_trigger(self):
        result = detect_customer_eligibility(
            make_customer(), evaluation_date=date(2026, 3, 1)
        )

        self.assertIsNotNone(result)
        self.assertEqual(len(result.triggers[PRODUCT_USAGE_CATEGORY]), 3)
        self.assertEqual(sum(len(items) for items in result.triggers.values()), 9)
        self.assertEqual(len(result.triggers[SUBSCRIPTION_CATEGORY]), 2)

    def test_excludes_customers_who_already_submitted_a_review(self):
        result = detect_customer_eligibility(
            make_customer(review_submitted="true", tracked_conversions="not a number"),
            evaluation_date=date(2026, 3, 1),
        )

        self.assertIsNone(result)

    def test_subscription_trigger_matches_renewal_or_upgrade(self):
        base_overrides = {
            "plugin_installed": "false",
            "install_date": "",
            "tracked_conversions": "0",
            "dashboard_visits_30d": "0",
            "returned_after_cancellation": "false",
            "support_ticket_resolved": "false",
            "feature_request_released": "false",
            "plugin_issue_fixed": "false",
        }

        for field_name in ("subscription_renewed", "upgraded_to_paid"):
            overrides = dict(base_overrides)
            overrides.update(
                {"subscription_renewed": "false", "upgraded_to_paid": "false"}
            )
            overrides[field_name] = "true"
            result = detect_customer_eligibility(
                make_customer(**overrides), evaluation_date=date(2026, 3, 1)
            )

            self.assertIsNotNone(result)
            self.assertEqual(
                result.triggers[SUBSCRIPTION_CATEGORY],
                ["Subscription renewal or upgrade"],
            )

    def test_dashboard_threshold_and_calendar_month_boundary(self):
        one_visit_below_threshold = str(FREQUENT_DASHBOARD_VISITS_THRESHOLD - 1)
        result = detect_customer_eligibility(
            make_customer(
                install_date="2026-02-01",
                dashboard_visits_30d=one_visit_below_threshold,
                tracked_conversions="0",
                subscription_renewed="false",
                upgraded_to_paid="false",
                returned_after_cancellation="false",
                support_ticket_resolved="false",
                feature_request_released="false",
                plugin_issue_fixed="false",
            ),
            evaluation_date=date(2026, 3, 1),
        )

        self.assertIsNotNone(result)
        self.assertIn(
            "Used the plugin for at least one month",
            result.triggers[PRODUCT_USAGE_CATEGORY],
        )
        self.assertNotIn(
            "Frequently visit the dashboard",
            result.triggers[PRODUCT_USAGE_CATEGORY],
        )


if __name__ == "__main__":
    unittest.main()
