from playwright.async_api import Page
from web_agent.browser.page_context import get_page_context

async def extract_page_metadata(page: Page) -> dict:
    return await get_page_context(page)
