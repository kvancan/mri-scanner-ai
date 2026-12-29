"""Small client for the local Ollama chat API."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def chat(base_url: str, model: str, messages: list[dict]) -> str:
    payload = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
    request = Request(base_url.rstrip("/") + "/api/chat", data=payload,
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=180) as response:
            result = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"Ollama HTTP hatası: {exc.code}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError("Ollama bağlantısı kurulamadı. Servisin çalıştığını kontrol edin.") from exc
    return result.get("message", {}).get("content", "")
