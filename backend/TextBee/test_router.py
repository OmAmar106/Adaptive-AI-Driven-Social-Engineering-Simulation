import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.TextBee.models import TextBeeMessage
from backend.TextBee.router import _decide_reply, _send_ai_reply


class TextBeeReplyTests(unittest.TestCase):
    @patch("backend.TextBee.router.AIModel")
    def test_decide_reply_requests_structured_json(self, ai_model):
        ai_model.return_value.response.return_value = (
            '{"reply_needed": true, "reply": "Can you confirm the request?"}'
        )
        reply = _decide_reply(
            "Who is this?",
            [SimpleNamespace(direction="outbound", body="Security notice")],
        )
        self.assertEqual(reply, "Can you confirm the request?")
        self.assertEqual(
            ai_model.return_value.response.call_args.kwargs["response_format"],
            {"type": "json_object"},
        )

    @patch("backend.TextBee.router.record_behavior_event")
    @patch("backend.TextBee.router.send_sms", return_value="batch-2")
    @patch("backend.TextBee.router._decide_reply", return_value="AI follow-up")
    @patch("backend.TextBee.router.SessionLocal")
    def test_active_conversation_sends_and_records_ai_reply(
        self,
        session_local,
        decide_reply,
        send_sms,
        record_event,
    ):
        db = MagicMock()
        session_local.return_value = db
        conversation = SimpleNamespace(
            active=True,
            auto_reply=True,
            phone="+919999999999",
            device_id="device-1",
        )
        db.get.return_value = conversation
        db.scalars.return_value.all.return_value = []

        _send_ai_reply("result-1", "Employee reply")

        decide_reply.assert_called_once()
        send_sms.assert_called_once_with(
            "+919999999999",
            "AI follow-up",
            "device-1",
        )
        added = db.add.call_args.args[0]
        self.assertIsInstance(added, TextBeeMessage)
        self.assertEqual(added.direction, "outbound")
        self.assertEqual(added.body, "AI follow-up")
        record_event.assert_called_once()
        db.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
