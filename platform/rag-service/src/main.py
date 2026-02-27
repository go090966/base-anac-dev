"""RAG Service — Retrieval-Augmented Generation per chat su collezioni."""
import asyncio
import json
import logging
import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

import httpx
from elasticsearch import AsyncElasticsearch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

logger = logging.getLogger(__name__)

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://elasticsearch:9200")
LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://llm-gateway:8008")

es: Optional[AsyncElasticsearch] = None
http_client: Optional[httpx.AsyncClient] = None


class ChatMessage(BaseModel):
    role: str
    content: str


class RagChatRequest(BaseModel):
    collection_id: str
    messages: list[ChatMessage]
    max_context_entries: int = 10
    stream: bool = False


class RagResponse(BaseModel):
    answer: str
    sources: list[dict] = []
    model: str = ""
    provider: str = ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    global es, http_client
    es = AsyncElasticsearch(ES_URL)
    http_client = httpx.AsyncClient(timeout=120)
    yield
    await es.close()
    await http_client.aclose()


app = FastAPI(
    title="RAG Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/rag",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/rag/health")
async def health():
    return {"status": "ok", "service": "rag-service"}


@app.post("/api/rag/chat")
async def rag_chat(body: RagChatRequest):
    """Chat RAG: recupera contesto da ES e genera risposta LLM."""
    # Estrai ultima domanda utente
    user_query = ""
    for msg in reversed(body.messages):
        if msg.role == "user":
            user_query = msg.content
            break

    if not user_query:
        raise HTTPException(400, "Nessuna domanda utente trovata")

    # 1. Retrieval: cerca documenti rilevanti in ES
    sources = await _retrieve_context(body.collection_id, user_query, body.max_context_entries)

    # 2. Costruisci prompt con contesto
    context_text = _build_context(sources)
    system_prompt = _build_system_prompt(context_text)

    # 3. Genera risposta LLM
    messages = [{"role": "system", "content": system_prompt}]
    messages.extend([{"role": m.role, "content": m.content} for m in body.messages])

    if body.stream:
        return EventSourceResponse(
            _stream_response(messages, sources),
            media_type="text/event-stream",
        )

    # Non-streaming
    try:
        resp = await http_client.post(
            f"{LLM_GATEWAY_URL}/api/llm/chat",
            json={
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.5,
            },
        )
        if resp.status_code == 200:
            data = resp.json()
            answer_text = data.get("message", {}).get("content", data.get("text", ""))
            return RagResponse(
                answer=answer_text,
                sources=[{"url": s["url"], "filename": s["filename"], "section": s.get("section")} for s in sources],
                model=data.get("model", ""),
                provider=data.get("provider", ""),
            )
        return RagResponse(
            answer="Mi dispiace, il servizio LLM non è disponibile al momento.",
            sources=[],
        )
    except Exception as e:
        logger.error(f"LLM error: {e}")
        return RagResponse(
            answer=f"Errore di comunicazione con il servizio LLM: {str(e)}",
            sources=[{"url": s["url"], "filename": s["filename"]} for s in sources],
        )


@app.post("/api/rag/retrieve")
async def retrieve_only(body: RagChatRequest):
    """Solo retrieval, senza generazione LLM (utile per debug)."""
    user_query = ""
    for msg in reversed(body.messages):
        if msg.role == "user":
            user_query = msg.content
            break

    sources = await _retrieve_context(body.collection_id, user_query, body.max_context_entries)
    return {"sources": sources, "query": user_query}


# ── Retrieval ───────────────────────────────────────────────────────
async def _retrieve_context(collection_id: str, query: str, max_results: int) -> list[dict]:
    """Recupera documenti rilevanti da Elasticsearch."""
    body = {
        "query": {
            "bool": {
                "must": [
                    {
                        "multi_match": {
                            "query": query,
                            "fields": [
                                "filename^3",
                                "original_url^2",
                                "structure_metadata.at_section_l1^2",
                                "structure_metadata.at_section_l2",
                                "file_metadata.title^2",
                                "file_metadata.keywords",
                            ],
                            "type": "best_fields",
                            "fuzziness": "AUTO",
                        }
                    }
                ],
                "filter": [
                    {"term": {"collection_id": collection_id}}
                ],
            }
        },
        "size": max_results,
        "_source": [
            "original_url", "archive_url", "filename", "extension",
            "structure_metadata", "file_metadata", "http_metadata",
        ],
    }

    result = await es.search(index="url-entries", body=body)
    sources = []

    for hit in result["hits"]["hits"]:
        src = hit["_source"]
        sources.append({
            "url": src.get("original_url", ""),
            "archive_url": src.get("archive_url"),
            "filename": src.get("filename", ""),
            "extension": src.get("extension", ""),
            "section": (src.get("structure_metadata") or {}).get("at_section_l1"),
            "subsection": (src.get("structure_metadata") or {}).get("at_section_l2"),
            "title": (src.get("file_metadata") or {}).get("title"),
            "score": hit.get("_score", 0),
        })

    return sources


def _build_context(sources: list[dict]) -> str:
    """Costruisce testo contesto dai documenti recuperati."""
    lines = []
    for i, s in enumerate(sources, 1):
        section = s.get("section") or "Non classificato"
        subsection = s.get("subsection") or ""
        title = s.get("title") or s.get("filename", "")
        line = f"{i}. [{section}{'/' + subsection if subsection else ''}] {title} ({s.get('extension', '?')}) - {s['url']}"
        lines.append(line)
    return "\n".join(lines)


def _build_system_prompt(context: str) -> str:
    return f"""Sei un assistente esperto di trasparenza amministrativa italiana (d.lgs. 33/2013).
Rispondi alle domande basandoti ESCLUSIVAMENTE sul contesto fornito.
Se non trovi l'informazione nel contesto, dillo chiaramente.
Cita sempre le fonti (documenti/URL) a supporto della risposta.

CONTESTO DOCUMENTI:
{context}

ISTRUZIONI:
- Rispondi in italiano
- Sii preciso e conciso
- Cita i numeri dei documenti dal contesto
- Se la domanda non è correlata ai documenti, suggerisci come riformularla"""


async def _stream_response(messages: list[dict], sources: list[dict]) -> AsyncGenerator:
    """Streaming SSE della risposta LLM."""
    # Invia prima le fonti
    yield {
        "event": "sources",
        "data": json.dumps({"sources": [{"url": s["url"], "filename": s["filename"]} for s in sources]}),
    }

    # Stream dalla LLM (se Ollama supporta streaming)
    try:
        async with http_client.stream(
            "POST",
            f"{LLM_GATEWAY_URL}/api/llm/chat",
            json={
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.5,
                "stream": True,
            },
        ) as resp:
            async for line in resp.aiter_lines():
                if line.strip():
                    yield {"event": "token", "data": line}
    except Exception as e:
        yield {"event": "error", "data": json.dumps({"error": str(e)})}

    yield {"event": "done", "data": "{}"}
