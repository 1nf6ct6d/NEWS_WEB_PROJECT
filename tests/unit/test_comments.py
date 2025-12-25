import pytest


@pytest.mark.asyncio
async def test_comments_crud(async_client, auth_headers):
    r = await async_client.post(
        "/news/",
        headers=auth_headers,
        json={"title": "NewsForComments", "content": {"body": "Body"}, "cover_url": None},
    )
    assert r.status_code == 201, r.text
    news_id = r.json()["id"]

    r = await async_client.post(
        "/comments/",
        headers=auth_headers,
        json={"news_id": news_id, "text": "Nice!"},
    )
    assert r.status_code in (200, 201), r.text
    comment = r.json()
    comment_id = comment["id"]
    assert comment["news_id"] == news_id
    assert comment["text"] == "Nice!"

    r = await async_client.put(
        f"/comments/{comment_id}",
        headers=auth_headers,
        json={"text": "Updated"},
    )
    assert r.status_code == 200, r.text
    updated = r.json()
    assert updated["id"] == comment_id
    assert updated["text"] == "Updated"

    r = await async_client.delete(f"/comments/{comment_id}", headers=auth_headers)
    assert r.status_code in (200, 204), r.text

    r = await async_client.delete(f"/news/{news_id}", headers=auth_headers)
    assert r.status_code in (200, 204), r.text
