from __future__ import annotations

import os
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict

import jwt
from argon2 import PasswordHasher
from pydantic import BaseModel

from app.core.db import settings

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(password: str, password_hash: str | None) -> bool:
    if not password_hash:
        return False
    try:
        return ph.verify(password_hash, password)
    except Exception:
        return False

JWT_SECRET = settings.jwt_secret
JWT_ALG = settings.jwt_alg
ACCESS_TTL_MIN = settings.access_ttl_min
REFRESH_TTL_DAYS = settings.refresh_ttl_days

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

def _encode(payload: Dict[str, Any]) -> str:
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def _decode(token: str) -> Dict[str, Any]:
    return jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])

def issue_access_token(user_id: int, role: str) -> str:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(minutes=ACCESS_TTL_MIN)
    payload = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return _encode(payload)

def issue_refresh_token(session_id: str, user_id: int) -> str:
    now = datetime.now(timezone.utc)
    exp = now + timedelta(days=REFRESH_TTL_DAYS)
    payload = {
        "sub": str(user_id),
        "sid": session_id,  
        "type": "refresh",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": str(uuid.uuid4()),
    }
    return _encode(payload)

def decode_token(token: str) -> Dict[str, Any]:
    return _decode(token)
