# app/api/routers/auth.py
from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
import os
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
from app.models.refresh_session import RefreshSession
from app.core.auth_deps import get_current_user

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
    return {"id": user.id, "email": user.email}

@router.post("/login")
def login(payload: LoginIn, request: Request, session: Session = Depends(get_session)):
    email = payload.email.lower()
    user = session.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=settings.refresh_ttl_days)
    rs = RefreshSession(
        id=str(uuid.uuid4()),
        user_id=user.id,
        user_agent=request.headers.get("User-Agent"),
        ip=request.client.host if request.client else None,
        created_at=now,
        expires_at=expires,
    )
    session.add(rs)
    session.commit()

    access = issue_access_token(user.id, user.role.value)
    refresh = issue_refresh_token(rs.id, user.id)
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
    user_id = int(data.get("sub"))
    rs = session.get(RefreshSession, sid)
    if not rs or rs.revoked_at or rs.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Refresh session invalid")

    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    access = issue_access_token(user.id, user.role.value)
    return {"access_token": access, "refresh_token": payload.refresh_token, "token_type": "bearer"}

@router.post("/logout")
def logout(payload: LogoutIn, session: Session = Depends(get_session)):
    try:
        data = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    sid = data.get("sid")
    rs = session.get(RefreshSession, sid)
    if rs and not rs.revoked_at:
        rs.revoked_at = datetime.now(timezone.utc)
        session.commit()
    return {"ok": True}

@router.get("/sessions")
def my_sessions(user: User = Depends(get_current_user), session: Session = Depends(get_session)):
    sessions = (
        session.query(RefreshSession)
        .filter(RefreshSession.user_id == user.id, RefreshSession.revoked_at.is_(None))
        .all()
    )
    return [
        {
            "id": s.id,
            "user_agent": s.user_agent,
            "ip": s.ip,
            "created_at": s.created_at,
            "expires_at": s.expires_at,
        }
        for s in sessions
    ]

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
    expires = now + timedelta(days=settings.refresh_ttl_days)
    rs = RefreshSession(
        id=str(uuid.uuid4()),
        user_id=user.id,
        user_agent=request.headers.get("User-Agent"),
        ip=request.client.host if request.client else None,
        created_at=now,
        expires_at=expires,
    )
    session.add(rs)
    session.commit()

    access = issue_access_token(user.id, user.role.value)
    refresh = issue_refresh_token(rs.id, user.id)
    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}
