import asyncio
import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from agent import SYSTEM


class HostedModel:
    def __init__(self, model):
        self.model = model
        self.api_key = os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("Set OPENAI_API_KEY to use a hosted model.")

    async def __call__(self, messages):
        return await asyncio.to_thread(self.complete, messages)

    def complete(self, messages):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": json.dumps(messages)},
            ],
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 600,
        }
        request = Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode(),
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=12) as response:
                body = json.load(response)
            decision = json.loads(body["choices"][0]["message"]["content"])
            usage = body.get("usage", {})
            return decision, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
        except HTTPError as exc:
            raise RuntimeError(f"Model request failed (HTTP {exc.code}).") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError("The model request was unavailable or timed out.") from exc
        except (KeyError, ValueError, TypeError, IndexError) as exc:
            raise RuntimeError("The model did not return readable JSON.") from exc
