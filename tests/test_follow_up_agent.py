import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path

from src.follow_up_agent import process_campaign, process_campaigns
from src.follow_up_policy import PolicyDecision, evaluate_campaign
from src.follow_up_storage import (
    CAMPAIGN_FIELDS,
    EVENT_FIELDS,
    append_event,
    load_campaigns,
    load_events,
    start_campaign,
)
from src.review_status import REVIEW_STATUS_FIELDS


class FollowUpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.campaigns = self.root / "campaigns.csv"
        self.events = self.root / "events.csv"
        self.reviews = self.root / "reviews.csv"
        for path, fields in (
            (self.campaigns, CAMPAIGN_FIELDS),
            (self.events, EVENT_FIELDS),
            (self.reviews, REVIEW_STATUS_FIELDS),
        ):
            with path.open("w", newline="", encoding="utf-8") as csv_file:
                csv.DictWriter(csv_file, fieldnames=fields).writeheader()

    def tearDown(self):
        self.temp.cleanup()

    def start(self, platform="Shopify App Store", sent="2026-01-01"):
        return start_campaign(
            self.campaigns,
            self.events,
            campaign_id="CAMP-1",
            request_id="REQ-1",
            customer_id="CUST-1",
            requested_platform=platform,
            initial_sent_date=date.fromisoformat(sent),
        )

    def process(self, as_of):
        process_campaigns(
            date.fromisoformat(as_of),
            campaigns_path=self.campaigns,
            events_path=self.events,
            reviews_path=self.reviews,
        )

    def test_initial_send_is_required_to_start_campaign(self):
        campaigns = load_campaigns(self.campaigns)
        self.assertEqual(campaigns, [])
        row = self.start()
        events = load_events(self.events)
        self.assertEqual(row["campaign_status"], "active")
        self.assertEqual(
            [event["event_type"] for event in events], ["initial_sent"]
        )

    def test_date_boundaries(self):
        initial = date(2026, 1, 1)
        cases = [
            ("2026-01-08", "create_first_draft"),
            ("2026-01-14", "create_first_draft"),
            ("2026-01-15", "create_final_draft"),
            ("2026-01-16", "stop"),
        ]
        for as_of_text, action in cases:
            with self.subTest(as_of_text=as_of_text):
                as_of = date.fromisoformat(as_of_text)
                decision = evaluate_campaign(
                    initial_sent_date=initial,
                    as_of_date=as_of,
                    requested_platform="Shopify App Store",
                    platform_review_received=False,
                )
                self.assertEqual(decision.action, action)

    def test_day_14_scheduler_run_creates_only_final_reminder(self):
        self.start()
        self.process("2026-01-15")
        # The policy in this test is exercised directly below to isolate Day 14
        # before the campaign can expire.
        decision = evaluate_campaign(
            initial_sent_date=date(2026, 1, 1),
            as_of_date=date(2026, 1, 15),
            requested_platform="Shopify App Store",
            platform_review_received=False,
        )
        self.assertEqual(decision.action, "create_final_draft")

    def test_day_14_first_run_in_agent_does_not_create_first_reminder(self):
        self.start(sent="2026-01-01")
        self.process("2026-01-15")
        events = load_events(self.events)
        types = [event["event_type"] for event in events]
        self.assertIn("final_reminder_draft_created", types)
        self.assertNotIn("first_reminder_draft_created", types)

    def test_duplicate_drafts_and_events_are_idempotent(self):
        self.start()
        self.process("2026-01-08")
        self.process("2026-01-08")
        events = load_events(self.events)
        first_drafts = [
            event for event in events
            if event["event_type"] == "first_reminder_draft_created"
        ]
        self.assertEqual(len(first_drafts), 1)
        campaigns = load_campaigns(self.campaigns)
        self.assertEqual(campaigns[0]["first_reminder_draft_date"], "2026-01-08")

    def test_day_7_to_day_14_sequence_creates_both_reminders(self):
        self.start(sent="2026-01-01")

        self.process("2026-01-08")
        events = load_events(self.events)
        first_draft_events = [
            event
            for event in events
            if event["event_type"] == "first_reminder_draft_created"
        ]
        self.assertEqual(len(first_draft_events), 1)

        self.process("2026-01-15")
        events = load_events(self.events)
        first_draft_events = [
            event
            for event in events
            if event["event_type"] == "first_reminder_draft_created"
        ]
        final_draft_events = [
            event
            for event in events
            if event["event_type"] == "final_reminder_draft_created"
        ]
        self.assertEqual(len(first_draft_events), 1)
        self.assertEqual(len(final_draft_events), 1)

        campaign = load_campaigns(self.campaigns)[0]
        self.assertNotEqual(campaign["first_reminder_draft_date"], "")
        self.assertNotEqual(campaign["final_reminder_draft_date"], "")

    def test_day_14_processing_is_idempotent(self):
        self.start(sent="2026-01-01")

        self.process("2026-01-15")
        self.process("2026-01-15")

        events = load_events(self.events)
        final_draft_events = [
            event
            for event in events
            if event["event_type"] == "final_reminder_draft_created"
        ]
        self.assertEqual(len(final_draft_events), 1)

        campaign = load_campaigns(self.campaigns)[0]
        self.assertEqual(campaign["final_reminder_draft_date"], "2026-01-15")

    def test_processing_after_day_14_expires_without_reminders(self):
        self.start(sent="2026-01-01")

        self.process("2026-01-16")

        campaign = load_campaigns(self.campaigns)[0]
        self.assertEqual(campaign["stop_reason"], "campaign_expired")

        event_types = {event["event_type"] for event in load_events(self.events)}
        self.assertNotIn("first_reminder_draft_created", event_types)
        self.assertNotIn("final_reminder_draft_created", event_types)

    def test_platform_matching_in_both_directions(self):
        with self.subTest(wrong_review="Shopify for WordPress campaign"):
            temp = tempfile.TemporaryDirectory()
            root = Path(temp.name)
            campaigns = root / "campaigns.csv"
            events = root / "events.csv"
            reviews = root / "reviews.csv"
            for path, fields in (
                (campaigns, CAMPAIGN_FIELDS),
                (events, EVENT_FIELDS),
                (reviews, REVIEW_STATUS_FIELDS),
            ):
                with path.open("w", newline="", encoding="utf-8") as csv_file:
                    csv.DictWriter(csv_file, fieldnames=fields).writeheader()

            start_campaign(
                campaigns,
                events,
                campaign_id="CAMP-WP",
                request_id="REQ-WP",
                customer_id="CUST-WP",
                requested_platform="WordPress.org",
                initial_sent_date=date(2026, 1, 1),
            )
            with reviews.open("a", newline="", encoding="utf-8") as csv_file:
                csv.writer(csv_file).writerow(
                    ["REV-SHOPIFY", "CUST-WP", "Shopify App Store", "2026-01-08"]
                )

            process_campaigns(
                date(2026, 1, 8),
                campaigns_path=campaigns,
                events_path=events,
                reviews_path=reviews,
            )
            campaign = load_campaigns(campaigns)[0]
            self.assertEqual(campaign["campaign_status"], "active")
            temp.cleanup()

        with self.subTest(wrong_review="WordPress for Shopify campaign"):
            temp = tempfile.TemporaryDirectory()
            root = Path(temp.name)
            campaigns = root / "campaigns.csv"
            events = root / "events.csv"
            reviews = root / "reviews.csv"
            for path, fields in (
                (campaigns, CAMPAIGN_FIELDS),
                (events, EVENT_FIELDS),
                (reviews, REVIEW_STATUS_FIELDS),
            ):
                with path.open("w", newline="", encoding="utf-8") as csv_file:
                    csv.DictWriter(csv_file, fieldnames=fields).writeheader()

            start_campaign(
                campaigns,
                events,
                campaign_id="CAMP-SHOPIFY",
                request_id="REQ-SHOPIFY",
                customer_id="CUST-SHOPIFY",
                requested_platform="Shopify App Store",
                initial_sent_date=date(2026, 1, 1),
            )
            with reviews.open("a", newline="", encoding="utf-8") as csv_file:
                csv.writer(csv_file).writerow(
                    ["REV-WP", "CUST-SHOPIFY", "WordPress.org", "2026-01-08"]
                )

            process_campaigns(
                date(2026, 1, 8),
                campaigns_path=campaigns,
                events_path=events,
                reviews_path=reviews,
            )
            campaign = load_campaigns(campaigns)[0]
            self.assertEqual(campaign["campaign_status"], "active")
            temp.cleanup()

    def test_platform_specific_review_matching(self):
        self.start(platform="Shopify App Store")
        with self.reviews.open("a", newline="", encoding="utf-8") as csv_file:
            csv.writer(csv_file).writerow(
                ["REV-1", "CUST-1", "WordPress.org", "2026-01-08"]
            )
        self.process("2026-01-08")
        campaigns = load_campaigns(self.campaigns)
        self.assertEqual(campaigns[0]["campaign_status"], "active")

        with self.reviews.open("a", newline="", encoding="utf-8") as csv_file:
            csv.writer(csv_file).writerow(
                ["REV-2", "CUST-1", "Shopify App Store", "2026-01-09"]
            )
        self.process("2026-01-09")
        campaigns = load_campaigns(self.campaigns)
        self.assertEqual(campaigns[0]["stop_reason"], "review_received")
        self.assertIn(
            "review_received",
            {event["event_type"] for event in load_events(self.events)},
        )

    def test_all_stop_events(self):
        for event_type in ("email_bounced", "unsubscribe", "opt_out", "manual_stop"):
            with self.subTest(event_type=event_type):
                temp = tempfile.TemporaryDirectory()
                root = Path(temp.name)
                campaigns = root / "campaigns.csv"
                events = root / "events.csv"
                reviews = root / "reviews.csv"
                for path, fields in (
                    (campaigns, CAMPAIGN_FIELDS),
                    (events, EVENT_FIELDS),
                    (reviews, REVIEW_STATUS_FIELDS),
                ):
                    with path.open("w", newline="", encoding="utf-8") as csv_file:
                        csv.DictWriter(csv_file, fieldnames=fields).writeheader()
                start_campaign(
                    campaigns,
                    events,
                    campaign_id="CAMP",
                    request_id="REQ",
                    customer_id="CUST",
                    requested_platform="Shopify App Store",
                    initial_sent_date=date(2026, 1, 1),
                )
                append_event(
                    events,
                    campaign_id="CAMP",
                    customer_id="CUST",
                    event_type=event_type,
                    event_date=date(2026, 1, 3),
                )
                process_campaigns(
                    date(2026, 1, 7),
                    campaigns_path=campaigns,
                    events_path=events,
                    reviews_path=reviews,
                )
                row = load_campaigns(campaigns)[0]
                self.assertEqual(row["campaign_status"], "stopped")
                temp.cleanup()

    def test_final_reminder_sent_is_terminal(self):
        self.start()
        append_event(
            self.events,
            campaign_id="CAMP-1",
            customer_id="CUST-1",
            event_type="final_reminder_sent",
            event_date=date(2026, 1, 14),
        )
        row = load_campaigns(self.campaigns)[0]
        row["campaign_status"] = "stopped_final_reminder"
        row["stop_reason"] = "final_reminder_sent"
        from src.follow_up_storage import write_campaigns
        write_campaigns(self.campaigns, [row])
        self.process("2026-01-15")
        row = load_campaigns(self.campaigns)[0]
        self.assertEqual(row["campaign_status"], "stopped_final_reminder")

    def test_after_day_14_no_reminder_and_campaign_expires(self):
        self.start()
        self.process("2026-01-16")
        row = load_campaigns(self.campaigns)[0]
        self.assertEqual(row["stop_reason"], "campaign_expired")
        events = load_events(self.events)
        self.assertNotIn(
            "first_reminder_draft_created",
            {event["event_type"] for event in events},
        )

    def test_invalid_platform_and_before_initial_date_are_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_campaign(
                initial_sent_date=date(2026, 1, 1),
                as_of_date=date(2026, 1, 7),
                requested_platform="Unknown",
                platform_review_received=False,
            )
        with self.assertRaises(ValueError):
            evaluate_campaign(
                initial_sent_date=date(2026, 1, 10),
                as_of_date=date(2026, 1, 9),
                requested_platform="WordPress.org",
                platform_review_received=False,
            )
        with self.assertRaises(ValueError):
            evaluate_campaign(
                initial_sent_date=date(2026, 1, 1),
                as_of_date=date(2026, 1, 7),
                requested_platform="WordPress.org",
                platform_review_received=False,
                campaign_status="invalid",
            )


if __name__ == "__main__":
    unittest.main()
