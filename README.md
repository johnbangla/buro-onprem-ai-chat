# BURO On-Prem Chat (Django + Ollama + Qdrant + NiFi)

This is a deployable starter project for:
- Django 5 + DRF chat API
- RBAC (department-based) for SQL access
- LLM -> JSON Plan -> validated SQL compiler -> NiFi executes (Oracle behind NiFi)
- Qdrant RAG helpers (policy/schema collections)
- Admin panel to manage schema graph (tables/columns/join rules)

## Quick start (Docker Compose)
1. Copy `.env.example` to `.env` and edit values.
2. Run:
   ```bash
   docker compose up -d --build
   docker compose exec web python manage.py migrate
   docker compose exec web python manage.py createsuperuser
   ```
3. Open:
   - Admin: http://localhost:8000/admin/
   - Health: http://localhost:8000/healthz
   - Chat API: POST http://localhost:8000/api/chat/ask

## Chat API example
```bash
curl -s -X POST http://localhost:8000/api/chat/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Top 5 branches by disbursement last 6 months"}' | jq
```

### Notes
- Anonymous users are blocked from SQL queries by default.
- You must populate schema graph in Django Admin (Tables/Columns/JoinRules) for validation to pass.
- NiFi must expose an endpoint that accepts `{"sql":"...Oracle SQL..."}` and returns JSON.


## Policy RAG endpoint
POST http://localhost:8000/api/chat/policy

```bash
curl -s -X POST http://localhost:8000/api/chat/policy   -H "Content-Type: application/json"   -d '{"question":"Can I take early leave?", "top_k": 5}' | jq
```

## Admin JSONL Upload to Qdrant
1. Admin -> **Rag uploads**
2. Upload a JSONL file (one JSON object per line). Minimum fields:
   - `id` (int)
   - `text` (string)
   Optional (recommended): `source_file`, `chapter`, `chapter_title`, `page_start`, `page_end`
3. After upload, select the row(s) and choose admin action:
   **Ingest selected JSONL uploads to Qdrant**
# buro-onprem-ai-chat
