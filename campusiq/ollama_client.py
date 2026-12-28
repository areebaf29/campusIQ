"""Small HTTP client for a locally running Ollama instance."""
import json
from urllib.request import Request, urlopen


def generate(prompt: str, model: str = "campusiq", host: str = "http://localhost:11434", timeout: int = 120) -> str:
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    request = Request(f"{host.rstrip('/')}/api/generate", data=payload, headers={"Content-Type": "application/json"})
    with urlopen(request, timeout=timeout) as response:
        result = json.loads(response.read().decode("utf-8"))
    return result.get("response", "").strip()
