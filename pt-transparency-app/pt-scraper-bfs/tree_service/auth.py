from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict

from fastapi import HTTPException, Request


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(raw: str) -> bytes:
    s = (raw or "").strip()
    pad = "=" * ((4 - (len(s) % 4)) % 4)
    return base64.urlsafe_b64decode((s + pad).encode("ascii"))


def _sign_hs256(message: bytes, secret: str) -> bytes:
    return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).digest()


def auth_enabled() -> bool:
    v = (os.environ.get("TREE_AUTH_ENABLED", "false") or "").strip().lower()
    return v in {"1", "true", "yes", "on"}


def jwt_secret() -> str:
    return (os.environ.get("TREE_JWT_SECRET") or "").strip()


def issue_token(username: str) -> str:
    secret = jwt_secret()
    if not secret:
        raise HTTPException(status_code=503, detail="TREE_JWT_SECRET missing")
    now = int(time.time())
    exp = now + int(os.environ.get("TREE_JWT_TTL_SEC", "86400"))
    header_b64 = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps({"sub": username, "iat": now, "exp": exp}, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    sig_b64 = _b64url_encode(_sign_hs256(signing_input, secret))
    return f"{header_b64}.{payload_b64}.{sig_b64}"


def require_auth(req: Request) -> Dict[str, Any]:
    if not auth_enabled():
        return {"sub": "anonymous"}
    secret = jwt_secret()
    if not secret:
        raise HTTPException(status_code=503, detail="TREE_JWT_SECRET missing")
    got = (req.headers.get("authorization") or "").strip()
    if got.lower().startswith("bearer "):
        got = got[7:].strip()
    if not got:
        raise HTTPException(status_code=401, detail="Unauthorized")
    try:
        parts = got.split(".")
        if len(parts) != 3:
            raise ValueError("bad_token")
        header_b64, payload_b64, sig_b64 = parts
        signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
        expected = _b64url_encode(_sign_hs256(signing_input, secret))
        if not hmac.compare_digest(expected, sig_b64):
            raise ValueError("bad_sig")
        payload_raw = _b64url_decode(payload_b64)
        payload = json.loads(payload_raw.decode("utf-8"))
        if isinstance(payload, dict):
            exp = payload.get("exp")
            if isinstance(exp, (int, float)) and int(exp) < int(time.time()):
                raise ValueError("expired")
    except Exception:
        raise HTTPException(status_code=401, detail="Unauthorized")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=401, detail="Unauthorized")
    return payload
