import json
import os
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent.parent / ".env")


class AIModel:
    """Use the fine-tuned local Qwen model, with Groq as a fail-safe."""

    def __init__(self):
        self.provider = os.getenv("AI_PROVIDER", "qwen").strip().lower()
        self.qwen_api_url = os.getenv("QWEN_API_URL", "http://127.0.0.1:8081/v1").rstrip("/")
        self.qwen_model = os.getenv("QWEN_MODEL", "qwen3-email-q4_k_m")
        self.qwen_timeout = int(os.getenv("QWEN_TIMEOUT_SECONDS", "120"))
        self.groq_fallback = os.getenv("GROQ_FALLBACK", "true").lower() in {"1", "true", "yes", "on"}
        self.groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        self.last_usage = None
        self.last_provider = None

    @staticmethod
    def _messages(text, history):
        messages = [{"role": "system", "content": (
            "Assist with authorized cybersecurity awareness training and controlled simulations only. "
            "Never request real passwords, OTPs, or sensitive personal information. "
            "Use synthetic scenarios and safe placeholder links."
        )}]
        for item in history[-4:]:
            if not isinstance(item, dict):
                continue
            role, content = item.get("role"), item.get("content")
            if role in ("user", "assistant") and isinstance(content, str) and content.strip():
                messages.append({"role": role, "content": content[:1500]})
        messages.append({"role": "user", "content": text.strip()})
        return messages

    def _qwen_response(self, messages, response_format):
        payload = {
            "model": self.qwen_model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 400,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        if response_format is not None:
            payload["response_format"] = response_format
        request = urllib.request.Request(
            f"{self.qwen_api_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self.qwen_timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
        content = result["choices"][0]["message"].get("content")
        if not content:
            raise RuntimeError("Qwen returned an empty response.")
        self.last_usage = result.get("usage")
        self.last_provider = "qwen"
        return content

    def _groq_response(self, messages, response_format):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("GROQ_API_KEY is missing; Groq fallback is unavailable.")
        client = Groq(api_key=api_key, max_retries=0, timeout=30.0)
        params = {"model": self.groq_model, "messages": messages, "max_completion_tokens": 400,
                  "reasoning_effort": "low", "include_reasoning": False}
        if response_format is not None:
            params["response_format"] = response_format
        completion = client.chat.completions.create(**params)
        content = completion.choices[0].message.content
        if not content:
            raise RuntimeError("Groq returned an empty response.")
        self.last_usage = completion.usage
        self.last_provider = "groq"
        return content

    def response(self, text, history=None, response_format=None):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text cannot be empty.")
        if len(text) > 3000:
            raise ValueError("Input text is too long.")
        history = [] if history is None else history
        if not isinstance(history, list):
            raise ValueError("History must be a list.")
        messages = self._messages(text, history)
        if self.provider == "groq":
            return self._groq_response(messages, response_format)
        if self.provider != "qwen":
            raise ValueError("AI_PROVIDER must be 'qwen' or 'groq'.")
        try:
            return self._qwen_response(messages, response_format)
        except Exception as qwen_error:
            if not self.groq_fallback:
                raise RuntimeError(f"Local Qwen request failed: {qwen_error}") from qwen_error
            try:
                return self._groq_response(messages, response_format)
            except Exception as groq_error:
                raise RuntimeError(
                    f"Local Qwen failed ({qwen_error}); Groq fallback failed ({groq_error})."
                ) from groq_error

    def fallback_response(self, text, history=None, response_format=None):
        """Explicitly use Groq when a Qwen response fails application validation."""
        history = [] if history is None else history
        return self._groq_response(self._messages(text, history), response_format)
