import requests
from django.conf import settings

def ollama_chat(messages, temperature=0.0, num_ctx=1024, num_predict=256) -> str:
    url = settings.OLLAMA_BASE_URL.rstrip("/") + "/api/chat"
    payload = {
        "model": settings.OLLAMA_CHAT_MODEL,
        "stream": False,
        "messages": messages,
        "options": {
            "temperature": float(temperature),
            "num_ctx": int(num_ctx),
            "num_predict": int(num_predict),
        },
    }
    r = requests.post(url, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    return (data.get("message") or {}).get("content", "")

def ollama_embed(text: str):
    url = settings.OLLAMA_BASE_URL.rstrip("/") + "/api/embeddings"
    payload = {"model": settings.OLLAMA_EMBED_MODEL, "prompt": text}
    r = requests.post(url, json=payload, timeout=60)
    r.raise_for_status()
    return r.json().get("embedding")
