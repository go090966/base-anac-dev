from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


def auth_enabled() -> bool:
    v = (os.environ.get("TREE_AUTH_ENABLED", "true") or "").strip().lower()
    return v not in {"0", "false", "no", "off"}


def jwt_secret() -> str:
    secret = os.environ.get("TREE_JWT_SECRET", "")
    if not secret:
        return "dev-secret"
    return secret


def issue_token(subject: str, expires_in_sec: int = 3600) -> str:
    now = datetime.now(timezone.utc)
    payload: Dict[str, Any] = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=expires_in_sec)).timestamp()),
    }
    return jwt.encode(payload, jwt_secret(), algorithm="HS256")


def verify_token(token: str) -> Dict[str, Any]:
    try:
        return jwt.decode(token, jwt_secret(), algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="unauthorized")


_bearer = HTTPBearer(auto_error=False)


def require_auth(creds: Optional[HTTPAuthorizationCredentials] = Depends(_bearer)) -> Dict[str, Any]:
    if not auth_enabled():
        return {"sub": "anonymous"}
    if not creds or not creds.credentials:
        raise HTTPException(status_code=401, detail="unauthorized")
    return verify_token(creds.credentials)
