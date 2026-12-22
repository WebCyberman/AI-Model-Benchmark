"""Accès HTTP à Ollama et métriques de génération."""
import json
import time
from urllib.request import Request, urlopen


def request_json(url, payload=None, timeout=300):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(url, data=body, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


class OllamaClient:
    def __init__(self, server_url):
        self.server_url = server_url.rstrip("/")

    def list_models(self):
        response = request_json(self.server_url + "/api/tags", timeout=5)
        return [item["name"] for item in response.get("models", [])]

    def generate(self, model, prompt, timeout):
        start = time.monotonic()
        response = request_json(
            self.server_url + "/api/generate",
            {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0, "num_predict": 512},
            },
            timeout,
        )
        count = response.get("eval_count", 0)
        duration = response.get("eval_duration", 0)
        return {
            "text": response.get("response", ""),
            "seconds": round(time.monotonic() - start, 2),
            "tokens": count,
            "speed": round(count * 1e9 / duration, 2) if duration else 0,
            "load": round(response.get("load_duration", 0) / 1e9, 2),
        }
