from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django.conf import settings

from apps.sqlrouter.planner import plan_to_json
from apps.sqlrouter.validator import validate_plan
from apps.sqlrouter.compiler import compile_oracle_sql
from apps.sqlrouter.nifi_client import nifi_execute_sql

from apps.rag.ollama_client import ollama_embed, ollama_chat
from apps.rag.qdrant_client import qdrant_search

@api_view(["GET"])
@permission_classes([AllowAny])
def healthz(_request):
    return JsonResponse({"ok": True})

@api_view(["POST"])
@permission_classes([AllowAny])
def chat_ask(request):
    q = (request.data.get("question") or "").strip()
    if not q:
        return Response({"error": "missing_question"}, status=400)

    if not request.user.is_authenticated:
        return Response(
            {"route": "auth_required", "answer": "Authentication required for database queries."},
            status=401,
        )

    plan = plan_to_json(q)
    ok, reason = validate_plan(plan, request.user)
    if not ok:
        return Response({"error": reason, "plan": plan}, status=403)

    sql = compile_oracle_sql(plan)
    data = nifi_execute_sql(sql)
    return Response({"route": "sql", "plan": plan, "sql": sql, "data": data})

@api_view(["POST"])
@permission_classes([AllowAny])
def policy_ask(request):
    q = (request.data.get("question") or "").strip()
    if not q:
        return Response({"error": "missing_question"}, status=400)

    top_k = int(request.data.get("top_k", 5))
    vec = ollama_embed(q)
    hits = qdrant_search(settings.QDRANT_COLLECTION_POLICY, vec, limit=top_k)

    contexts = []
    citations = []
    for h in hits:
        p = h.payload or {}
        text = p.get("text", "")
        source = p.get("source_file", p.get("source", "unknown"))
        chapter = p.get("chapter_title") or p.get("chapter") or ""
        ps = p.get("page_start")
        pe = p.get("page_end")
        page = ""
        if ps is not None and pe is not None:
            page = f"p{ps}-{pe}"
        elif ps is not None:
            page = f"p{ps}"
        cite = " / ".join([x for x in [source, chapter, page] if x])
        if cite:
            citations.append(cite)
        contexts.append({
            "score": float(h.score) if h.score is not None else None,
            "source": source,
            "chapter": chapter,
            "page_start": ps,
            "page_end": pe,
            "text": text,
        })

    system = (
        "You are a policy assistant. Answer ONLY from the provided context. "
        "If the context does not contain the answer, say exactly: 'ডেটা অপর্যাপ্ত।' "
        "Use short citations like [source / chapter / pX-Y] when you state a rule."
    )

    ctx_block = "\n\n".join(
        [
            f"CONTEXT {i+1}: {c['text']}\nSOURCE: {c['source']} | {c['chapter']} | p{c['page_start']}-{c['page_end']}"
            for i, c in enumerate(contexts) if c.get("text")
        ]
    )

    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": f"QUESTION: {q}\n\n{ctx_block}"},
    ]
    ans = ollama_chat(messages, temperature=0.0, num_ctx=2048, num_predict=512)

    return Response({
        "route": "policy",
        "answer": ans,
        "citations": citations[:top_k],
        "contexts": contexts,
    })
