import json
from django.conf import settings
from apps.rag.ollama_client import ollama_chat

SYSTEM = '''You are a strict SQL planner.
You MUST output ONLY valid JSON matching this schema:

{
  "domain": "hr|loan|savings|dw|policy",
  "intent": "aggregate|list|detail|compare",
  "tables": ["SCHEMA.TABLE", "..."],
  "select": [{"col":"SCHEMA.TABLE.COLUMN","agg":"SUM|COUNT|AVG|MIN|MAX|NONE","as":"alias"}],
  "filters": [{"col":"SCHEMA.TABLE.COLUMN","op":"=|!=|>|>=|<|<=|LIKE|IN|BETWEEN","val":"..."}],
  "group_by": ["SCHEMA.TABLE.COLUMN", "..."],
  "order_by": [{"col":"alias_or_col","dir":"ASC|DESC"}],
  "limit": 200
}

Rules:
- Output JSON only. No markdown.
- Do not invent tables/columns if unsure; then set "tables":[] and include {"error":"need_more_context"}.
- Keep limit <= {limit}.
- Prefer Oracle-style time expressions if asked like "last 6 months" -> use "LAST_6_MONTHS" token in val.
'''

def plan_to_json(user_question: str) -> dict:
    msg = [
        {"role": "system", "content": SYSTEM.format(limit=settings.DEFAULT_SQL_ROW_LIMIT)},
        {"role": "user", "content": user_question},
    ]
    text = ollama_chat(msg, temperature=0.0, num_ctx=1024, num_predict=512)
    try:
        return json.loads(text)
    except Exception:
        return {"error": "planner_output_not_json", "raw": text}
