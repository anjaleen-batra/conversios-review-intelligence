import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.brevo_sender import RecipientError
from src.email_drafts import EmailDraft
from src.review_request_brevo import run_controlled_test, select_draft


class ReviewRequestBrevoTests(unittest.TestCase):
    def setUp(self):
        self.drafts = [
            EmailDraft(
                recipient="avery@example.invalid",
                subject="Avery subject",
                body="Avery body",
            ),
            EmailDraft(
                recipient="jordan@example.invalid",
                subject="Jordan subject",
                body="Jordan body",
            ),
        ]
        self.customer_ids = {
            "avery@example.invalid": "CUST-001",
            "jordan@example.invalid": "CUST-002",
        }

    def test_select_draft_by_customer_id(self):
        draft = select_draft(
            self.drafts,
            self.customer_ids,
            customer_id="CUST-002",
        )
        self.assertIs(draft, self.drafts[1])

    def test_select_draft_by_recipient(self):
        draft = select_draft(
            self.drafts,
            self.customer_ids,
            recipient="AVERY@example.invalid",
        )
        self.assertIs(draft, self.drafts[0])

    def test_integration_passes_selected_draft_directly_to_sender(self):
        captured = {}

        def fake_generate():
            return self.drafts, self.customer_ids

        def fake_sender(draft, test_recipient):
            captured["draft"] = draft
            captured["test_recipient"] = test_recipient
            return {"messageId": "mock-id"}

        with patch(
            "src.review_request_brevo.generate_available_drafts",
            side_effect=fake_generate,
        ):
            result = run_controlled_test(
                "CUST-001",
                None,
                "anjaleen@example.invalid",
                sender=fake_sender,
            )

        self.assertEqual(result["messageId"], "mock-id")
        self.assertIs(captured["draft"], self.drafts[0])
        self.assertEqual(
            captured["test_recipient"],
            "anjaleen@example.invalid",
        )

    def test_original_recipient_cannot_be_used_as_test_recipient(self):
        with patch(
            "src.review_request_brevo.generate_available_drafts",
            return_value=(self.drafts, self.customer_ids),
        ):
            with self.assertRaises(RecipientError):
                run_controlled_test(
                    "CUST-001",
                    None,
                    "avery@example.invalid",
                    sender=lambda draft, test_recipient: {},
                )

    def test_mocked_http_sender_flow_and_cancellation_need_no_live_call(self):
        from src.brevo_sender import send_with_manual_approval

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            env_path = root / ".env"
            recipients_path = root / "test_recipients.csv"
            results_path = root / "results.csv"
            env_path.write_text(
                "BREVO_API_KEY=test-key\n"
                "BREVO_SENDER_EMAIL=sender@example.com\n"
                "BREVO_SENDER_NAME=Nexora Technologies\n",
                encoding="utf-8",
            )
            recipients_path.write_text(
                "name,email\nAnjaleen,anjaleen@example.invalid\n",
                encoding="utf-8",
            )
            with patch.dict(os.environ, {}, clear=True):
                result = send_with_manual_approval(
                    self.drafts[0],
                    "anjaleen@example.invalid",
                    recipients_path=recipients_path,
                    results_path=results_path,
                    env_path=env_path,
                    input_func=lambda prompt: "not SEND",
                    urlopen_func=lambda *args, **kwargs: self.fail(
                        "HTTP must not be called"
                    ),
                )
            self.assertEqual(result, {})
            self.assertIn("cancelled", results_path.read_text())


if __name__ == "__main__":
    unittest.main()
