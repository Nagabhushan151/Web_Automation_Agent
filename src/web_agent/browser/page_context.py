from playwright.async_api import Page, Error as PlaywrightError
import asyncio

async def get_page_context(page: Page) -> dict:
    script = """() => ({
      url: location.href,
      title: document.title || '',
      viewport: { width: window.innerWidth, height: window.innerHeight },
      document: {
        width: document.documentElement.scrollWidth,
        height: document.documentElement.scrollHeight
      }
    })"""
    last_error = None
    for attempt in range(3):
        try:
            return await page.evaluate(script)
        except PlaywrightError as exc:
            last_error = exc
            if attempt < 2:
                await asyncio.sleep(0.1 * (attempt + 1))
                continue
            raise RuntimeError(f"Page metadata became unavailable after retries: {exc}") from exc
    raise RuntimeError(f"Unable to extract page metadata: {last_error}")
