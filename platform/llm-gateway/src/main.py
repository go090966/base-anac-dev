"""LLM Gateway — router tra Ollama locale e Groq cloud."""
import logging
import os
from contextlib import asynccontextmanager
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

# Modello default
DEFAULT_OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
DEFAULT_GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")

http_client: Optional[httpx.AsyncClient] = None


class GenerateRequest(BaseModel):
    prompt: str
    system: Optional[str] = "Sei un assistente esperto di trasparenza amministrativa italiana."
    max_tokens: int = 1000
    temperature: float = 0.7
    provider: Optional[str] = None  # "ollama" | "groq" | None (auto)
    model: Optional[str] = None
    stream: bool = False


class ChatMessage(BaseModel):
    role: str  # system | user | assistant
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    max_tokens: int = 1000
    temperature: float = 0.7
    provider: Optional[str] = None
    model: Optional[str] = None
    stream: bool = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(timeout=120)
    yield
    await http_client.aclose()


app = FastAPI(
    title="LLM Gateway",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/llm",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/llm/health")
async def health():
    """Health check con verifica disponibilità provider."""
    providers = {}

    # Check Ollama
    try:
        resp = await http_client.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        providers["ollama"] = "ok" if resp.status_code == 200 else "error"
    except Exception:
        providers["ollama"] = "unavailable"

    # Check Groq
    providers["groq"] = "configured" if GROQ_API_KEY else "not_configured"

    return {"status": "ok", "service": "llm-gateway", "providers": providers}


@app.get("/api/llm/models")
async def list_models():
    """Lista modelli disponibili."""
    models = []

    # Ollama models
    try:
        resp = await http_client.get(f"{OLLAMA_URL}/api/tags", timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            for m in data.get("models", []):
                models.append({
                    "name": m["name"],
                    "provider": "ollama",
                    "size": m.get("size", 0),
                })
    except Exception:
        pass

    # Groq models (hardcoded list)
    if GROQ_API_KEY:
        groq_models = [
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma2-9b-it",
        ]
        for m in groq_models:
            models.append({"name": m, "provider": "groq", "size": 0})

    return {"models": models}


@app.post("/api/llm/generate")
async def generate(body: GenerateRequest):
    """Generazione testo singola (prompt → risposta)."""
    provider = _select_provider(body.provider)
    model = body.model

    if provider == "groq":
        return await _groq_generate(body, model or DEFAULT_GROQ_MODEL)
    else:
        return await _ollama_generate(body, model or DEFAULT_OLLAMA_MODEL)


@app.post("/api/llm/chat")
async def chat(body: ChatRequest):
    """Chat multi-turn (messages → risposta)."""
    provider = _select_provider(body.provider)
    model = body.model

    if provider == "groq":
        return await _groq_chat(body, model or DEFAULT_GROQ_MODEL)
    else:
        return await _ollama_chat(body, model or DEFAULT_OLLAMA_MODEL)


# ── Ollama ──────────────────────────────────────────────────────────
async def _ollama_generate(body: GenerateRequest, model: str) -> dict:
    try:
        resp = await http_client.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": model,
                "prompt": body.prompt,
                "system": body.system or "",
                "options": {
                    "num_predict": body.max_tokens,
                    "temperature": body.temperature,
                },
                "stream": False,
            },
        )
        if resp.status_code == 200:
            data = resp.json()
            return {
                "text": data.get("response", ""),
                "model": model,
                "provider": "ollama",
                "tokens": data.get("eval_count", 0),
            }
        raise HTTPException(502, f"Ollama error: {resp.status_code}")
    except httpx.ConnectError:
        raise HTTPException(503, "Ollama non disponibile")


async def _ollama_chat(body: ChatRequest, model: str) -> dict:
    try:
        messages = [{"role": m.role, "content": m.content} for m in body.messages]
        resp = await http_client.post(
            f"{OLLAMA_URL}/api/chat",
            json={
                "model": model,
                "messages": messages,
                "options": {
                    "num_predict": body.max_tokens,
                    "temperature": body.temperature,
                },
                "stream": False,
            },
        )
        if resp.status_code == 200:
            data = resp.json()
            return {
                "message": data.get("message", {}),
                "model": model,
                "provider": "ollama",
                "tokens": data.get("eval_count", 0),
            }
        raise HTTPException(502, f"Ollama error: {resp.status_code}")
    except httpx.ConnectError:
        raise HTTPException(503, "Ollama non disponibile")


# ── Groq ────────────────────────────────────────────────────────────
async def _groq_generate(body: GenerateRequest, model: str) -> dict:
    if not GROQ_API_KEY:
        raise HTTPException(503, "Groq API key non configurata")

    messages = []
    if body.system:
        messages.append({"role": "system", "content": body.system})
    messages.append({"role": "user", "content": body.prompt})

    resp = await http_client.post(
        GROQ_API_URL,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={
            "model": model,
            "messages": messages,
            "max_tokens": body.max_tokens,
            "temperature": body.temperature,
        },
    )

    if resp.status_code == 200:
        data = resp.json()
        choice = data.get("choices", [{}])[0]
        return {
            "text": choice.get("message", {}).get("content", ""),
            "model": model,
            "provider": "groq",
            "tokens": data.get("usage", {}).get("total_tokens", 0),
        }
    raise HTTPException(502, f"Groq error: {resp.status_code} - {resp.text}")


async def _groq_chat(body: ChatRequest, model: str) -> dict:
    if not GROQ_API_KEY:
        raise HTTPException(503, "Groq API key non configurata")

    messages = [{"role": m.role, "content": m.content} for m in body.messages]

    resp = await http_client.post(
        GROQ_API_URL,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={
            "model": model,
            "messages": messages,
            "max_tokens": body.max_tokens,
            "temperature": body.temperature,
        },
    )

    if resp.status_code == 200:
        data = resp.json()
        choice = data.get("choices", [{}])[0]
        return {
            "message": choice.get("message", {}),
            "model": model,
            "provider": "groq",
            "tokens": data.get("usage", {}).get("total_tokens", 0),
        }
    raise HTTPException(502, f"Groq error: {resp.status_code}")


# ── Helpers ─────────────────────────────────────────────────────────
def _select_provider(requested: Optional[str]) -> str:
    """Auto-select provider: Groq se configurato, altrimenti Ollama."""
    if requested:
        return requested
    if GROQ_API_KEY:
        return "groq"
    return "ollama"
