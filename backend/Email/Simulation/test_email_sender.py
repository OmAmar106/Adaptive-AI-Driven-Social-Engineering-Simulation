import os
import unittest
from unittest.mock import MagicMock, patch

from backend.Email.Simulation.Email_Sender import send_email


class EmailSenderTests(unittest.TestCase):
    @patch("backend.Email.Simulation.Email_Sender.smtplib.SMTP")
    def test_verified_request_accepts_valid_csv_recipient(self, smtp):
        smtp.return_value.__enter__.return_value = MagicMock()
        environment = {
            "SMTP_HOST": "smtp.example.test",
            "SMTP_PORT": "587",
            "SMTP_USERNAME": "sender",
            "SMTP_PASSWORD": "password",
            "SENDER_EMAIL": "sender@example.test",
            "APPROVED_RECIPIENTS": "",
        }
        with patch.dict(os.environ, environment, clear=False):
            result = send_email(
                recipient="employee@example.test",
                subject="Authorized test",
                body="Training message",
                authorization_verified=True,
            )

        self.assertTrue(result["success"])
        self.assertEqual(result["recipient"], "employee@example.test")
        smtp.return_value.__enter__.return_value.send_message.assert_called_once()

    @patch("backend.Email.Simulation.Email_Sender.smtplib.SMTP")
    def test_unverified_recipient_is_rejected(self, smtp):
        environment = {
            "SMTP_HOST": "smtp.example.test",
            "SMTP_PORT": "587",
            "SMTP_USERNAME": "sender",
            "SMTP_PASSWORD": "password",
            "SENDER_EMAIL": "sender@example.test",
            "APPROVED_RECIPIENTS": "",
        }
        with patch.dict(os.environ, environment, clear=False):
            with self.assertRaises(PermissionError):
                send_email(
                    recipient="employee@example.test",
                    subject="Unauthorized test",
                    body="Training message",
                )
        smtp.assert_not_called()


if __name__ == "__main__":
    unittest.main()
