import pytest


@pytest.mark.asyncio
async def test_news_crud(async_client, auth_headers):
    r = await async_client.post(
        "/news/",
        headers=auth_headers,
        json={"title": "T1", "content": {"body": "C1"}, "cover_url": None},
    )
    assert r.status_code == 201, r.text
    created = r.json()
    news_id = created["id"]

    r = await async_client.get(f"/news/{news_id}", headers=auth_headers)
    assert r.status_code == 200, r.text
    item = r.json()
    assert item["id"] == news_id
    assert item["title"] == "T1"
    assert item["content"]["body"] == "C1"

    r = await async_client.put(
        f"/news/{news_id}",
        headers=auth_headers,
        json={"title": "T2", "content": {"body": "C2"}},
    )
    assert r.status_code == 200, r.text

    r = await async_client.get(f"/news/{news_id}", headers=auth_headers)
    assert r.status_code == 200
    item = r.json()
    assert item["title"] == "T2"
    assert item["content"]["body"] == "C2"

    r = await async_client.delete(f"/news/{news_id}", headers=auth_headers)
    assert r.status_code in (200, 204), r.text

    r = await async_client.get(f"/news/{news_id}", headers=auth_headers)
    assert r.status_code == 404, r.text


@pytest.mark.asyncio
async def test_news_create_validation(async_client, auth_headers):
    r = await async_client.post("/news/", headers=auth_headers, json={"title": "OnlyTitle"})
    assert r.status_code == 422, r.text


@pytest.mark.asyncio
async def test_news_not_found(async_client, auth_headers):
    r = await async_client.get("/news/999999", headers=auth_headers)
    assert r.status_code == 404, r.text
