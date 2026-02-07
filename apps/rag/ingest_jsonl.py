import json
from typing import Any, Dict

from .ollama_client import ollama_embed
from .qdrant_client import qdrant_upsert
from .models import RagUpload

def ingest_jsonl_to_qdrant(upload: RagUpload) -> int:
    upload.status = "PENDING"
    upload.last_error = ""
    upload.processed_count = 0
    upload.save(update_fields=["status", "last_error", "processed_count"])

    count = 0
    try:
        path = upload.jsonl_file.path
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r: Dict[str, Any] = json.loads(line)
                pid = r.get("id")
                text = r.get("text") or ""
                if pid is None or not text:
                    continue

                vec = ollama_embed(text)
                payload = dict(r)
                payload.setdefault("domain", upload.collection_key)
                qdrant_upsert(upload.target_collection, int(pid), vec, payload)
                count += 1

        upload.status = "DONE"
        upload.processed_count = count
        upload.save(update_fields=["status", "processed_count"])
        return count
    except Exception as e:
        upload.status = "ERROR"
        upload.last_error = str(e)
        upload.processed_count = count
        upload.save(update_fields=["status", "last_error", "processed_count"])
        raise
