from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError

async def navigate(page: Page, url: str, timeout_ms: int) -> list[str]:
    warnings = []
    response = None
    last_error = None
    for attempt in range(3):
        try:
            response = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            last_error = None
            break
        except PlaywrightTimeoutError as exc:
            last_error = exc
            warnings.append("Navigation timed out; inspecting the page that loaded so far.")
            break
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                await page.wait_for_timeout(150 * (attempt + 1))
                continue
            warnings.append(f"Navigation failed after retries: {type(exc).__name__}: {exc}")
    if response and response.status >= 400:
        warnings.append(f"Navigation returned HTTP status {response.status}")
    try:
        await page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 5000))
    except PlaywrightTimeoutError:
        warnings.append("Network did not become idle; continuing with current DOM.")
    return warnings
