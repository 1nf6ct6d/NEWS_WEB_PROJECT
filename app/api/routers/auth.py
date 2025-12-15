from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
import os
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from fastapi_sso.sso.github import GithubSSO

from app.core.db import get_session, settings
from app.core.security import (
    hash_password,
    verify_password,
    issue_access_token,
    issue_refresh_token,
    decode_token,
)
from app.models.user import User, UserRole
from app.core.auth_deps import get_current_user

from app.core.cache import set_json, get_json, delete, sadd, srem, smembers
from app.observability.metrics import USERS_REGISTERED_TOTAL



router = APIRouter(prefix="/auth", tags=["auth"])

class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    name: str | None = None

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class RefreshIn(BaseModel):
    refresh_token: str

class LogoutIn(BaseModel):
    refresh_token: str

@router.post("/register")
def register(payload: RegisterIn, session: Session = Depends(get_session)):
    email = payload.email.lower()
    if session.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        email=email,
        name=payload.name or email.split("@")[0],
        password_hash=hash_password(payload.password),
        role=UserRole.user,
    )
    session.add(user)
    session.commit()
    USERS_REGISTERED_TOTAL.inc()
    return {"id": user.id, "email": user.email}

@router.post("/login")
def login(payload: LoginIn, request: Request, session: Session = Depends(get_session)):
    email = payload.email.lower()
    user = session.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    now = datetime.now(timezone.utc)
    ttl_seconds = int(settings.refresh_ttl_days) * 24 * 60 * 60
    sid = str(uuid.uuid4())

    sess_key = f"session:{sid}"
    sess_payload = {
        "user_id": user.id,
        "user_agent": request.headers.get("User-Agent"),
        "ip": request.client.host if request.client else None,
        "created_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=ttl_seconds)).isoformat(),
    }
    set_json(sess_key, sess_payload, ttl_seconds=ttl_seconds)
    sadd(f"user_sessions:{user.id}", sid)

    access = issue_access_token(user.id, user.role.value)
    refresh = issue_refresh_token(sid, user.id)
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

@router.post("/refresh")
def refresh(payload: RefreshIn, session: Session = Depends(get_session)):
    
    try:
        data = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    if data.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Not a refresh token")

    sid = data.get("sid")
    user_id = int(data.get("sub") or 0)
    if not sid or not user_id:
        raise HTTPException(status_code=401, detail="Bad refresh token payload")

    sess_key = f"session:{sid}"
    sess = get_json(sess_key)
    if sess is None:
        raise HTTPException(status_code=401, detail="Session expired or not found")


    now = datetime.now(timezone.utc)
    ttl_seconds = int(settings.refresh_ttl_days) * 24 * 60 * 60
    sess["expires_at"] = (now + timedelta(seconds=ttl_seconds)).isoformat()
    set_json(sess_key, sess, ttl_seconds=ttl_seconds)

    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    role = user.role.value if user.role else "user"
    access = issue_access_token(user_id, role)
    new_refresh = issue_refresh_token(sid, user_id)

    return {"access_token": access, "refresh_token": new_refresh, "token_type": "bearer"}


@router.post("/logout")
def logout(payload: LogoutIn, session: Session = Depends(get_session)):
    try:
        data = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    sid = data.get("sid")
    user_id = int(data.get("sub") or 0)
    if not sid or not user_id:
        raise HTTPException(status_code=401, detail="Bad refresh token")

    delete(f"session:{sid}")
    srem(f"user_sessions:{user_id}", sid)
    return {"ok": True}


@router.get("/sessions")
def my_sessions(user: User = Depends(get_current_user)):
    ids = smembers(f"user_sessions:{user.id}")
    result = []
    for sid in sorted(ids):
        if not sid:
            continue
        s = get_json(f"session:{sid}")
        if s is None:
            srem(f"user_sessions:{user.id}", sid)
            continue
        result.append({
            "id": sid,
            "user_agent": s.get("user_agent"),
            "ip": s.get("ip"),
            "created_at": s.get("created_at"),
            "expires_at": s.get("expires_at"),
        })

    return result

github_sso = GithubSSO(
    client_id=settings.github_client_id or "dummy",
    client_secret=settings.github_client_secret or "dummy",
    redirect_uri=settings.github_redirect_url or "http://localhost:8000/auth/github/callback",
)

@router.get("/github/login")
async def github_login():
    return await github_sso.get_login_redirect()

@router.get("/github/callback")
async def github_callback(request: Request, session: Session = Depends(get_session)):
    async with github_sso:
        userinfo = await github_sso.verify_and_process(request)

    email = (userinfo.email or "").lower()
    name = userinfo.display_name or (email.split("@")[0] if email else f"github_user_{userinfo.id}")

    user = session.query(User).filter(User.email == email).first() if email else None
    if not user:
        user = User(email=email or f"gh_{userinfo.id}@example.local", name=name, role=UserRole.user)
        session.add(user)
        session.commit()

    now = datetime.now(timezone.utc)
    ttl_seconds = int(settings.refresh_ttl_days) * 24 * 60 * 60
    sid = str(uuid.uuid4())

    sess_key = f"session:{sid}"
    sess_payload = {
        "user_id": user.id,
        "user_agent": request.headers.get("User-Agent"),
        "ip": request.client.host if request.client else None,
        "created_at": now.isoformat(),
        "expires_at": (now + timedelta(seconds=ttl_seconds)).isoformat(),
    }
    set_json(sess_key, sess_payload, ttl_seconds=ttl_seconds)
    sadd(f"user_sessions:{user.id}", sid)

    access = issue_access_token(user.id, user.role.value)
    refresh = issue_refresh_token(sid, user.id)
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

