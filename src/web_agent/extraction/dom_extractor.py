from playwright.async_api import Page

async def extract_dom_snapshot(page: Page) -> str:
    return await page.locator("body").inner_text()
