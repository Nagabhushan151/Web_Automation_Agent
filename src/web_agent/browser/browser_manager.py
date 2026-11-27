from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from web_agent.config import settings

class BrowserManager:
    def __init__(self):
        self._playwright = None
        self.browser: Browser | None = None
        self.context: BrowserContext | None = None
        self.page: Page | None = None

    async def start(self) -> Page:
        self._playwright = await async_playwright().start()
        self.browser = await self._playwright.chromium.launch(headless=settings.headless)
        self.context = await self.browser.new_context(
            viewport={"width": settings.viewport_width, "height": settings.viewport_height}
        )
        self.page = await self.context.new_page()
        self.page.set_default_timeout(settings.browser_timeout_ms)
        return self.page

    async def close(self) -> None:
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self._playwright:
            await self._playwright.stop()

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc, tb):
        await self.close()
