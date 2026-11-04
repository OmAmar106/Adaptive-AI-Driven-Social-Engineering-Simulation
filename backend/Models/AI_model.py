import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

BASE_DIR=Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent / ".env")

class AIModel:
    def __init__(self):
        api_key=os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing.")

        self.model=os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        )

        self.client=Groq(
            api_key=api_key,
            max_retries=0,
            timeout=30.0
        )

        self.last_usage = None

    def response(self, text, history=None, response_format=None):
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Input text cannot be empty.")

        if len(text)>3000:
            raise ValueError("Input text is too long.")

        if history is None:
            history=[]

        if not isinstance(history, list):
            raise ValueError("History must be a list.")

        messages=[
            {
                "role":"system",
                "content":(
                    "Assist with authorized cybersecurity awareness "
                    "training and controlled simulations only. "
                    "Never request real passwords, OTPs, or sensitive "
                    "personal information. Use synthetic scenarios "
                    "and safe placeholder links."
                )
            }
        ]
        for item in history[-4:]:
            if not isinstance(item, dict):
                continue
            role=item.get("role")
            content=item.get("content")

            if(
                role in ("user","assistant")
                and isinstance(content, str)
                and content.strip()
            ):
                messages.append({
                    "role":role,
                    "content":content[:1500]
                })

        messages.append({
            "role":"user",
            "content":text.strip()
        })

        try:
            request_params = {
                "model": self.model,
                "messages": messages,
                "max_completion_tokens": 400,
                "reasoning_effort": "low",
                "include_reasoning": False
            }

            if response_format is not None:
                request_params["response_format"] = response_format

            completion = self.client.chat.completions.create(
                **request_params
            )

            self.last_usage = completion.usage

            content = completion.choices[0].message.content

            if not content:
                raise RuntimeError("Groq returned an empty response.")
            return content  

        except RuntimeError:
            raise
        except Exception as error:
            raise RuntimeError(f"Groq API request failed: {error}") from error