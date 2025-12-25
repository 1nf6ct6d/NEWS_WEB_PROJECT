import uuid
import pytest


@pytest.mark.asyncio
async def test_register_login_refresh_logout_flow(async_client):
    email = f"auth_{uuid.uuid4().hex[:8]}@example.com"
    password = "Qwerty123!"
    name = "AuthUser"

    r = await async_client.post("/auth/register", json={"email": email, "password": password, "name": name})
    assert r.status_code in (200, 201), r.text

    r = await async_client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    tokens = r.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens

    access = tokens["access_token"]
    refresh = tokens["refresh_token"]

    r = await async_client.get("/auth/sessions", headers={"Authorization": f"Bearer {access}"})
    assert r.status_code == 200, r.text
    sessions = r.json()
    assert isinstance(sessions, list)
    assert len(sessions) >= 1

    r = await async_client.post("/auth/refresh", json={"refresh_token": refresh})
    assert r.status_code == 200, r.text
    new_tokens = r.json()
    assert "access_token" in new_tokens
    assert "refresh_token" in new_tokens

    r = await async_client.post("/auth/logout", json={"refresh_token": new_tokens["refresh_token"]})
    assert r.status_code == 200, r.text

    r = await async_client.post("/auth/refresh", json={"refresh_token": new_tokens["refresh_token"]})
    assert r.status_code in (401, 403), r.text
