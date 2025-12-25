import time
import pytest
import httpx
from playwright.async_api import async_playwright


async def _create_user_and_token(base_url: str) -> str:
    async with httpx.AsyncClient(base_url=base_url) as client:
        email = f"e2e_{int(time.time())}@example.com"
        password = "Qwerty123!"
        name = "E2E User"

        await client.post("/auth/register", json={"email": email, "password": password, "name": name})
        r = await client.post("/auth/login", json={"email": email, "password": password})
        r.raise_for_status()
        data = r.json()

        token = data.get("access_token") or data.get("token") or data.get("accessToken")
        if not token:
            raise RuntimeError(f"Не нашёл токен в ответе /auth/login: {data}")

        return token


async def _swagger_authorize(page, token: str) -> None:
    token_value = token.split(" ", 1)[1] if token.lower().startswith("bearer ") else token

    await page.wait_for_selector("div.swagger-ui", timeout=20_000)

    top_auth_btn = page.locator('button:has-text("Authorize")').first
    await top_auth_btn.wait_for(state="visible", timeout=20_000)
    await top_auth_btn.click()

    modal_content = page.locator(".modal-ux-content").first
    await modal_content.wait_for(state="visible", timeout=20_000)

    token_input = modal_content.locator('input[type="text"], input[type="password"]').first
    await token_input.wait_for(state="visible", timeout=20_000)
    await token_input.fill(token_value)

    authorize_btn = modal_content.locator('button:has-text("Authorize")').first
    await authorize_btn.wait_for(state="visible", timeout=20_000)
    await authorize_btn.click()

    close_btn = modal_content.locator('button:has-text("Close")').first
    if await close_btn.count():
        await close_btn.click()
    else:
        await page.keyboard.press("Escape")

    await modal_content.wait_for(state="hidden", timeout=20_000)



@pytest.mark.e2e
@pytest.mark.asyncio
async def test_news_flow_swagger_ui(run_server):
    base_url = run_server
    token = await _create_user_and_token(base_url)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto(f"{base_url}/docs", wait_until="domcontentloaded")
        await page.wait_for_timeout(1000)

        await _swagger_authorize(page, token)


        await browser.close()
