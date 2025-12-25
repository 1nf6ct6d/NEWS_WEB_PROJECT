import os
import uuid
import pytest
import httpx
from httpx import AsyncClient
from sqlalchemy import text
from app.main import app
from app.core.db import Base, engine, SessionLocal
from app.models import User
from app.models.user import UserRole
import sys
import subprocess
import time

@pytest.fixture(scope="session", autouse=True)
def _reset_db_schema():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

@pytest.fixture()
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
async def async_client(monkeypatch):
    try:
        from app.tasks import notifications
        monkeypatch.setattr(notifications.send_new_news_notifications, "delay", lambda *a, **kw: None)
    except Exception:
        pass

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture()
async def test_user(async_client, db_session):
    email = f"tester_{uuid.uuid4().hex[:8]}@example.com"
    password = "Qwerty123!"
    name = "Tester"

    r = await async_client.post(
        "/auth/register",
        json={"email": email, "password": password, "name": name},
    )
    assert r.status_code in (200, 201), r.text

    user = db_session.query(User).filter(User.email == email.lower()).one()
    user.is_verified_author = True
    db_session.commit()

    r = await async_client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert r.status_code == 200, r.text
    data = r.json()

    return {
        "email": email,
        "password": password,
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "token_type": data.get("token_type", "bearer"),
        "user_id": data.get("user_id"),
    }


@pytest.fixture()
def auth_headers(test_user):
    return {"Authorization": f"Bearer {test_user['access_token']}"}


@pytest.fixture(scope="session")
def run_server(free_tcp_port_factory):

    port = free_tcp_port_factory()
    base_url = f"http://127.0.0.1:{port}"

    env = os.environ.copy()

    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        str(port),
        "--log-level",
        "warning",
    ]

    proc = subprocess.Popen(
        cmd,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
    )

    deadline = time.time() + 25
    last_err = None
    while time.time() < deadline:
        try:
            r = httpx.get(f"{base_url}/", timeout=1.0)
            if r.status_code < 500:
                break
        except Exception as e:
            last_err = e
        time.sleep(0.3)
    else:
        out = ""
        try:
            if proc.stdout:
                out = proc.stdout.read()[-4000:]
        except Exception:
            pass
        proc.terminate()
        raise RuntimeError(f"Uvicorn не поднялся на {base_url}. last_err={last_err}\n--- last logs ---\n{out}")

    yield base_url

    proc.terminate()
    try:
        proc.wait(timeout=10)
    except Exception:
        proc.kill()
