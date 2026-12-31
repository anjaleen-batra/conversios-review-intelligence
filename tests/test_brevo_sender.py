import csv
import io
import os
import tempfile
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from unittest.mock import patch

from src.brevo_sender import (
    BrevoAPIError,
    BrevoSenderError,
    ConfigurationError,
    RecipientError,
    load_config,
    load_test_recipients,
    record_send_result,
    request_manual_approval,
    send_approved_draft,
    send_with_manual_approval,
)
from src.email_drafts import EmailDraft


class MockResponse:
    status = 201

    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False


class BrevoSenderTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)
        self.recipients_path = self.temp_path / "test_recipients.csv"
        self.results_path = self.temp_path / "brevo_send_results.csv"
        self.env_path = self.temp_path / ".env"
        self.recipients_path.write_text(
            "name,email\n"
            "Maulik, maulik@example.invalid \n"
            "Preksha,preksha@example.invalid\n"
            "Aayush,aayush@example.invalid\n"
            "Anjaleen,anjaleen@example.invalid\n",
            encoding="utf-8",
        )
        self.env_path.write_text(
            "BREVO_API_KEY=test-key\n"
            "BREVO_SENDER_EMAIL=batra.anjaleen@gmail.com\n"
            "BREVO_SENDER_NAME=Nexora Technologies\n",
            encoding="utf-8",
        )
        self.draft = EmailDraft(
            recipient="customer@example.invalid",
            subject="Test subject",
            body="Test body",
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_successful_mocked_send(self):
        def urlopen(request, timeout):
            self.assertEqual(
                request.full_url, "https://api.brevo.com/v3/smtp/email"
            )
            self.assertEqual(request.get_header("Api-key"), "test-key")
            return MockResponse(b'{"messageId":"test-message-id"}')

        with patch.dict(os.environ, {}, clear=True):
            response = send_approved_draft(
                self.draft,
                "maulik@example.invalid",
                "test-key",
                "batra.anjaleen@gmail.com",
                "Nexora Technologies",
                manually_approved=True,
                recipients_path=self.recipients_path,
                urlopen_func=urlopen,
            )
        self.assertEqual(response["messageId"], "test-message-id")

    def test_recipient_allowlist_enforcement(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RecipientError):
                send_approved_draft(
                    self.draft,
                    "not-allowed@example.com",
                    "test-key",
                    "batra.anjaleen@gmail.com",
                    "Nexora Technologies",
                    manually_approved=True,
                    recipients_path=self.recipients_path,
                    urlopen_func=lambda *args, **kwargs: None,
                )

    def test_whitespace_handling_and_normalization(self):
        recipients = load_test_recipients(self.recipients_path)
        self.assertIn("maulik@example.invalid", recipients)

    def test_duplicate_recipient_rejection(self):
        self.recipients_path.write_text(
            "name,email\n"
            "First,person@example.com\n"
            "Second, person@example.com \n",
            encoding="utf-8",
        )
        with self.assertRaises(RecipientError):
            load_test_recipients(self.recipients_path)

    def test_missing_api_key(self):
        self.env_path.write_text(
            "BREVO_SENDER_EMAIL=sender@example.com\n"
            "BREVO_SENDER_NAME=Sender\n",
            encoding="utf-8",
        )
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigurationError):
                load_config(self.env_path)

    def test_missing_sender_configuration(self):
        self.env_path.write_text(
            "BREVO_API_KEY=test-key\n"
            "BREVO_SENDER_EMAIL=sender@example.com\n",
            encoding="utf-8",
        )
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ConfigurationError):
                load_config(self.env_path)

    def test_cancelled_manual_approval(self):
        with patch.dict(os.environ, {}, clear=True):
            response = send_with_manual_approval(
                self.draft,
                "maulik@example.invalid",
                recipients_path=self.recipients_path,
                results_path=self.results_path,
                env_path=self.env_path,
                input_func=lambda prompt: "cancel",
                urlopen_func=lambda *args, **kwargs: self.fail(
                    "HTTP must not be called"
                ),
            )
        self.assertEqual(response, {})

    def test_manual_approval_must_be_exact_send(self):
        approved = request_manual_approval(
            self.draft,
            "maulik@example.invalid",
            "Nexora Technologies",
            "batra.anjaleen@gmail.com",
            input_func=lambda prompt: "send",
        )
        self.assertFalse(approved)

    def test_separate_send_result_logging(self):
        record_send_result(
            self.results_path,
            "customer@example.invalid",
            "maulik@example.invalid",
            "Test subject",
            "sent",
            message_id="test-message-id",
        )
        with self.results_path.open("r", newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 1)
        self.assertEqual(
            rows[0]["Original draft recipient"],
            "customer@example.invalid",
        )
        self.assertEqual(
            rows[0]["Actual test recipient"], "maulik@example.invalid"
        )
        self.assertEqual(rows[0]["Sending status"], "sent")

    def test_brevo_api_error(self):
        def urlopen(request, timeout):
            raise urllib.error.HTTPError(
                request.full_url, 400, "Bad Request", {}, io.BytesIO()
            )

        with self.assertRaises(BrevoAPIError):
            send_approved_draft(
                self.draft,
                "maulik@example.invalid",
                "test-key",
                "batra.anjaleen@gmail.com",
                "Nexora Technologies",
                manually_approved=True,
                recipients_path=self.recipients_path,
                urlopen_func=urlopen,
            )

    def test_network_error(self):
        def urlopen(request, timeout):
            raise urllib.error.URLError("offline")

        with self.assertRaises(BrevoSenderError):
            send_approved_draft(
                self.draft,
                "maulik@example.invalid",
                "test-key",
                "batra.anjaleen@gmail.com",
                "Nexora Technologies",
                manually_approved=True,
                recipients_path=self.recipients_path,
                urlopen_func=urlopen,
            )

    def test_cancelled_result_is_separate_from_draft_tracking(self):
        with patch.dict(os.environ, {}, clear=True):
            send_with_manual_approval(
                self.draft,
                "maulik@example.invalid",
                recipients_path=self.recipients_path,
                results_path=self.results_path,
                env_path=self.env_path,
                input_func=lambda prompt: "",
                urlopen_func=lambda *args, **kwargs: self.fail(
                    "HTTP must not be called"
                ),
            )
        with self.results_path.open("r", newline="", encoding="utf-8") as file:
            row = next(csv.DictReader(file))
        self.assertEqual(row["Sending status"], "cancelled")


if __name__ == "__main__":
    unittest.main()
