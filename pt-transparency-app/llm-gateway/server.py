from __future__ import annotations

import asyncio
import json
import os
import re
import time
import uuid
from dataclasses import dataclass
from typing import Any, AsyncIterator, Dict, Iterable, Optional

import httpx
from httpx import AsyncClient
from fastapi import FastAPI, Header, HTTPException, Request, Response as FastAPIResponse
from fastapi.responses import StreamingResponse


def _now_ms() -> int:
    return int(time.time() * 1000)


def _env_bool(name: str, default: str) -> bool:
    v = (os.environ.get(name, default) or "").strip().lower()
    return v not in {"0", "false", "no", "off"}


def _split_csv(s: str) -> set[str]:
    parts = [p.strip() for p in (s or "").split(",")]
    return {p for p in parts if p}


def _json_log(event: str, payload: Dict[str, Any]) -> None:
    out = {"event": event, **payload}
    print(json.dumps(out, ensure_ascii=False), flush=True)


_EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
_IBAN_RE = re.compile(r"\bIT\d{2}[A-Z]\d{10}[0-9A-Z]{12}\b", re.IGNORECASE)
_CF_RE = re.compile(r"\b[A-Z]{6}\d{2}[A-Z]\d{2}[A-Z]\d{3}[A-Z]\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"\b(?:\+?39)?\s?(?:3\d{2}|0\d{1,3})[\s.-]?\d{5,8}\b")
_E2E_MARKERS = (
    "-----BEGIN PGP MESSAGE-----",
    "BEGIN AGE ENCRYPTED FILE",
    "BEGIN ENCRYPTED MESSAGE",
    "END-TO-END ENCRYPTED",
    "E2EE",
)


def _iter_text_fields(obj: Any) -> Iterable[str]:
    if obj is None:
        return
    if isinstance(obj, str):
        yield obj
        return
    if isinstance(obj, list):
        for x in obj:
            yield from _iter_text_fields(x)
        return
    if isinstance(obj, dict):
        for _, v in obj.items():
            yield from _iter_text_fields(v)


def _contains_sensitive(text: str) -> bool:
    t = (text or "").strip()
    if not t:
        return False
    if any(m in t for m in _E2E_MARKERS):
        return True
    if _EMAIL_RE.search(t):
        return True
    if _IBAN_RE.search(t):
        return True
    if _CF_RE.search(t):
        return True
    if _PHONE_RE.search(t):
        return True
    return False


@dataclass(frozen=True)
class Upstreams:
    ollama_base_url: str
    groq_base_url: str
    groq_api_key: str
    ollama_model: str
    groq_model: str


class RouterState:
    def __init__(self) -> None:
        self.ollama_up: bool = False
        self.groq_up: bool = False
        self.ollama_last_ok_ms: int = 0
        self.groq_last_ok_ms: int = 0
        self.ollama_last_err: str = ""
        self.groq_last_err: str = ""
        self.circuit_open_until_ms: int = 0
        self.metrics: Dict[str, int] = {}

    def inc(self, key: str, n: int = 1) -> None:
        self.metrics[key] = int(self.metrics.get(key, 0)) + int(n)


def _get_upstreams() -> Upstreams:
    ollama_base = (os.environ.get("OLLAMA_API_BASE_URL") or "http://ollama:11434/v1").strip().rstrip("/")
    groq_base = (os.environ.get("GROQ_API_BASE_URL") or "https://api.groq.com/openai/v1").strip().rstrip("/")
    groq_key = (os.environ.get("GROQ_API_KEY") or "").strip()
    ollama_model = (os.environ.get("OLLAMA_CHAT_MODEL") or "llama3.2:latest").strip()
    groq_model = (os.environ.get("GROQ_FALLBACK_MODEL") or "llama-3.3-70b-versatile").strip()
    return Upstreams(
        ollama_base_url=ollama_base,
        groq_base_url=groq_base,
        groq_api_key=groq_key,
        ollama_model=ollama_model,
        groq_model=groq_model,
    )


async def _probe_models(base_url: str, *, timeout_sec: float, headers: Dict[str, str] | None = None) -> None:
    url = f"{base_url}/models"
    async with AsyncClient(timeout=timeout_sec) as client:
        r = await client.get(url, headers=headers)
        r.raise_for_status()


def _prom_line(name: str, value: int, labels: Dict[str, str] | None = None) -> str:
    if labels:
        parts = [f'{k}="{v}"' for k, v in sorted(labels.items())]
        return f"{name}{{{','.join(parts)}}} {int(value)}\n"
    return f"{name} {int(value)}\n"


def create_app() -> FastAPI:
    app = FastAPI(title="LLM Gateway", version="1.0.0")
    state = RouterState()

    health_interval_sec = float(os.environ.get("ROUTER_HEALTH_INTERVAL_SEC") or "5")
    groq_probe_interval_sec = float(os.environ.get("ROUTER_GROQ_HEALTH_INTERVAL_SEC") or "60")
    primary_timeout_sec = float(os.environ.get("ROUTER_OLLAMA_TIMEOUT_SEC") or "30")
    connect_timeout_sec = float(os.environ.get("ROUTER_CONNECT_TIMEOUT_SEC") or "3")
    circuit_open_sec = float(os.environ.get("ROUTER_CIRCUIT_OPEN_SEC") or "20")
    force_ollama_env = _env_bool("ROUTER_FORCE_OLLAMA", "false")
    skip_sensitive = _env_bool("ROUTER_SKIP_SENSITIVE_CHECK", "false")
    prefer_groq = _env_bool("ROUTER_PREFER_GROQ", "true")
    restricted_groups = _split_csv(os.environ.get("ROUTER_RESTRICTED_GROUPS") or "")
    compliance_force = _split_csv(os.environ.get("ROUTER_COMPLIANCE_FORCE") or "")

    async def health_loop() -> None:
        last_groq_probe = 0.0
        while True:
            ups = _get_upstreams()
            try:
                await _probe_models(ups.ollama_base_url, timeout_sec=min(3.0, connect_timeout_sec + 1.0))
                state.ollama_up = True
                state.ollama_last_ok_ms = _now_ms()
                state.ollama_last_err = ""
            except Exception as e:
                state.ollama_up = False
                state.ollama_last_err = str(e)

            now = time.time()
            if now - last_groq_probe >= groq_probe_interval_sec:
                last_groq_probe = now
                if ups.groq_api_key:
                    try:
                        await _probe_models(
                            ups.groq_base_url,
                            timeout_sec=min(4.0, connect_timeout_sec + 2.0),
                            headers={"Authorization": f"Bearer {ups.groq_api_key}"},
                        )
                        state.groq_up = True
                        state.groq_last_ok_ms = _now_ms()
                        state.groq_last_err = ""
                    except Exception as e:
                        state.groq_up = False
                        state.groq_last_err = str(e)
                else:
                    state.groq_up = False
                    state.groq_last_err = "GROQ_API_KEY missing"

            await asyncio.sleep(max(1.0, health_interval_sec))

    @app.on_event("startup")
    async def _startup() -> None:
        if _env_bool("ROUTER_HEALTHCHECK_ENABLED", "true"):
            asyncio.create_task(health_loop())

    @app.get("/health")
    async def health() -> Dict[str, Any]:
        return {
            "status": "ok",
            "ollama": {"up": state.ollama_up, "last_ok_ms": state.ollama_last_ok_ms, "last_err": state.ollama_last_err},
            "groq": {"up": state.groq_up, "last_ok_ms": state.groq_last_ok_ms, "last_err": state.groq_last_err},
        }

    @app.get("/metrics")
    async def metrics() -> FastAPIResponse:
        lines = []
        lines.append(_prom_line("llm_gateway_ollama_up", 1 if state.ollama_up else 0))
        lines.append(_prom_line("llm_gateway_groq_up", 1 if state.groq_up else 0))
        for k, v in sorted(state.metrics.items()):
            if "|" in k:
                name, rest = k.split("|", 1)
                labels = {}
                for part in rest.split(","):
                    if "=" in part:
                        lk, lv = part.split("=", 1)
                        labels[lk] = lv
                lines.append(_prom_line(name, v, labels))
            else:
                lines.append(_prom_line(k, v))
        return FastAPIResponse(content="".join(lines), media_type="text/plain; version=0.0.4")

    def _force_ollama_by_policy(
        texts: list[str],
        *,
        user_group: str | None,
        compliance: str | None,
        e2e: str | None,
    ) -> tuple[bool, str]:
        if e2e and e2e.strip().lower() in {"1", "true", "yes", "on"}:
            return True, "e2e_flag"
        if compliance and compliance.strip() in compliance_force:
            return True, "compliance_force"
        if user_group and user_group.strip() in restricted_groups:
            return True, "restricted_group"
        if not skip_sensitive:
            for t in texts:
                if _contains_sensitive(t):
                    return True, "sensitive_content"
        return False, ""

    async def _call_chat_json(
        *,
        base_url: str,
        api_key: str | None,
        model: str,
        body: Dict[str, Any],
        timeout_sec: float,
    ) -> httpx.Response:
        url = f"{base_url}/chat/completions"
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        payload = dict(body)
        payload["model"] = model
        payload["stream"] = False

        async with AsyncClient(timeout=timeout_sec) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            return r

    async def _call_chat_stream(
        *,
        base_url: str,
        api_key: str | None,
        model: str,
        body: Dict[str, Any],
    ) -> tuple[AsyncClient, Any]:
        url = f"{base_url}/chat/completions"
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"

        payload = dict(body)
        payload["model"] = model
        payload["stream"] = True

        client = AsyncClient(timeout=None)
        stream_ctx = client.stream("POST", url, headers=headers, json=payload)
        return client, stream_ctx

    async def _stream_proxy(client: AsyncClient, stream_ctx: Any) -> AsyncIterator[bytes]:
        try:
            async with stream_ctx as r:
                r.raise_for_status()
                async for chunk in r.aiter_bytes():
                    if chunk:
                        yield chunk
        finally:
            await client.aclose()

    def _should_use_circuit(now_ms: int) -> bool:
        return state.circuit_open_until_ms > now_ms

    def _open_circuit(now_ms: int, reason: str) -> None:
        state.circuit_open_until_ms = now_ms + int(circuit_open_sec * 1000)
        _json_log("router_circuit_open", {"until_ms": state.circuit_open_until_ms, "reason": reason})

    @app.post("/v1/chat/completions")
    async def chat_completions(
        request: Request,
        x_user_group: str | None = Header(default=None),
        x_compliance: str | None = Header(default=None),
        x_e2e_encrypted: str | None = Header(default=None),
    ) -> FastAPIResponse:
        req_id = str(uuid.uuid4())
        body = await request.json()
        if not isinstance(body, dict):
            raise HTTPException(status_code=400, detail="invalid_body")

        stream = bool(body.get("stream"))
        texts = [t for t in _iter_text_fields(body) if isinstance(t, str)]
        force_ollama, force_reason = _force_ollama_by_policy(
            texts,
            user_group=x_user_group,
            compliance=x_compliance,
            e2e=x_e2e_encrypted,
        )
        if force_ollama_env:
            force_ollama = True
            force_reason = "force_env"

        now_ms = _now_ms()
        circuit_open = _should_use_circuit(now_ms)
        ups = _get_upstreams()
        can_fallback = bool(ups.groq_api_key) and not force_ollama

        chosen = "ollama"
        reason = "primary"
        if prefer_groq and bool(ups.groq_api_key) and not force_ollama:
            chosen = "groq"
            reason = "prefer_groq"
        elif circuit_open and can_fallback:
            chosen = "groq"
            reason = "circuit_open"
        if force_ollama:
            chosen = "ollama"
            reason = force_reason

        _json_log(
            "router_decision",
            {
                "request_id": req_id,
                "chosen": chosen,
                "reason": reason,
                "stream": stream,
                "ollama_up": state.ollama_up,
                "groq_up": state.groq_up,
                "user_group": x_user_group or "",
                "compliance": x_compliance or "",
            },
        )

        async def _run_groq_fallback(*, fallback_reason: str) -> FastAPIResponse:
            start = time.time()
            try:
                if stream:
                    client, stream_ctx = await _call_chat_stream(
                        base_url=ups.groq_base_url,
                        api_key=ups.groq_api_key,
                        model=ups.groq_model,
                        body=body,
                    )
                    state.inc("llm_gateway_requests_total|engine=groq,outcome=stream_start")
                    _json_log("router_fallback", {"request_id": req_id, "reason": fallback_reason, "stream": True})
                    return StreamingResponse(_stream_proxy(client, stream_ctx), media_type="text/event-stream")

                r = await _call_chat_json(
                    base_url=ups.groq_base_url,
                    api_key=ups.groq_api_key,
                    model=ups.groq_model,
                    body=body,
                    timeout_sec=max(5.0, primary_timeout_sec),
                )
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=groq,outcome=fallback_success")
                _json_log("router_fallback", {"request_id": req_id, "reason": fallback_reason, "elapsed_sec": round(elapsed, 3)})
                return FastAPIResponse(content=r.content, media_type=r.headers.get("content-type", "application/json"), status_code=r.status_code)
            except Exception as e:
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=groq,outcome=error")
                _json_log("router_upstream_err", {"request_id": req_id, "engine": "groq", "elapsed_sec": round(elapsed, 3), "error": str(e)})
                # If Groq was primary (prefer_groq), fall back to Ollama
                if fallback_reason == "prefer_groq":
                    _json_log("router_fallback", {"request_id": req_id, "reason": "groq_error_fallback_ollama", "error": str(e)[:200]})
                    return await _run_ollama_then_optional_fallback()
                raise HTTPException(status_code=502, detail=f"Groq fallback error: {str(e)}")

        async def _run_ollama_then_optional_fallback() -> FastAPIResponse:
            start = time.time()
            try:
                if stream:
                    client, stream_ctx = await _call_chat_stream(
                        base_url=ups.ollama_base_url,
                        api_key=None,
                        model=ups.ollama_model,
                        body=body,
                    )
                    state.inc("llm_gateway_requests_total|engine=ollama,outcome=stream_start")
                    return StreamingResponse(_stream_proxy(client, stream_ctx), media_type="text/event-stream")

                model_candidates = [ups.ollama_model]
                namespace_fallback = (os.environ.get("OLLAMA_MODEL_NAMESPACE_FALLBACK") or "richardyoung/").strip()
                if namespace_fallback and "/" not in ups.ollama_model:
                    model_candidates.append(namespace_fallback + ups.ollama_model)

                last_model_err: Exception | None = None
                r: httpx.Response | None = None
                for m in model_candidates:
                    try:
                        r = await _call_chat_json(
                            base_url=ups.ollama_base_url,
                            api_key=None,
                            model=m,
                            body=body,
                            timeout_sec=primary_timeout_sec,
                        )
                        last_model_err = None
                        break
                    except httpx.HTTPStatusError as e:
                        if e.response is not None and int(e.response.status_code) == 404:
                            last_model_err = e
                            continue
                        raise
                if r is None and last_model_err is not None:
                    raise last_model_err
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=ollama,outcome=success")
                _json_log("router_upstream_ok", {"request_id": req_id, "engine": "ollama", "elapsed_sec": round(elapsed, 3)})
                return FastAPIResponse(content=r.content, media_type=r.headers.get("content-type", "application/json"), status_code=r.status_code)
            except (httpx.ConnectError, httpx.ConnectTimeout) as e:
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=ollama,outcome=offline")
                _json_log("router_upstream_err", {"request_id": req_id, "engine": "ollama", "elapsed_sec": round(elapsed, 3), "error": str(e)})
                _open_circuit(_now_ms(), "ollama_offline")
                if not can_fallback:
                    raise HTTPException(status_code=503, detail="Ollama unavailable and fallback disabled")
                return await _run_groq_fallback(fallback_reason="ollama_offline")
            except httpx.ReadTimeout as e:
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=ollama,outcome=timeout")
                _json_log("router_upstream_err", {"request_id": req_id, "engine": "ollama", "elapsed_sec": round(elapsed, 3), "error": str(e)})
                _open_circuit(_now_ms(), "ollama_timeout")
                if not can_fallback:
                    raise HTTPException(status_code=504, detail="Ollama timeout and fallback disabled")
                return await _run_groq_fallback(fallback_reason="ollama_timeout")
            except httpx.HTTPStatusError as e:
                elapsed = time.time() - start
                status = int(e.response.status_code) if e.response is not None else 0
                txt = ""
                try:
                    txt = (e.response.text or "") if e.response is not None else ""
                except Exception:
                    txt = ""
                oom_like = "out of memory" in txt.lower() or "cuda" in txt.lower()
                model_missing = status == 404 and ("model" in txt.lower() and ("not found" in txt.lower() or "unknown" in txt.lower()))
                state.inc("llm_gateway_requests_total|engine=ollama,outcome=http_error")
                _json_log("router_upstream_err", {"request_id": req_id, "engine": "ollama", "elapsed_sec": round(elapsed, 3), "status": status})
                if oom_like:
                    _open_circuit(_now_ms(), "ollama_resource_insufficient")
                if not can_fallback:
                    raise HTTPException(status_code=502, detail=f"Ollama error: {status}")
                if status >= 500 or oom_like:
                    return await _run_groq_fallback(fallback_reason="ollama_http_error")
                if status == 404 and can_fallback:
                    _open_circuit(_now_ms(), "ollama_not_found")
                    return await _run_groq_fallback(fallback_reason="ollama_not_found")
                if model_missing:
                    _open_circuit(_now_ms(), "ollama_model_missing")
                    return await _run_groq_fallback(fallback_reason="ollama_model_missing")
                raise HTTPException(status_code=502, detail=f"Ollama error: {status}")
            except Exception as e:
                elapsed = time.time() - start
                state.inc("llm_gateway_requests_total|engine=ollama,outcome=error")
                _json_log("router_upstream_err", {"request_id": req_id, "engine": "ollama", "elapsed_sec": round(elapsed, 3), "error": str(e)})
                if not can_fallback:
                    raise HTTPException(status_code=502, detail=f"Ollama error: {str(e)}")
                return await _run_groq_fallback(fallback_reason="ollama_error")

        if chosen == "groq":
            return await _run_groq_fallback(fallback_reason=reason)
        return await _run_ollama_then_optional_fallback()

    return app


app = create_app()
