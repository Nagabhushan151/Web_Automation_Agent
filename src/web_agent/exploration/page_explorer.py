from pathlib import Path
from uuid import uuid4
from playwright.async_api import Page
from web_agent.config import settings
from web_agent.browser.navigation import navigate
from web_agent.exploration.page_metadata import extract_page_metadata
from web_agent.exploration.screenshot_capture import capture_screenshot
from web_agent.extraction.element_extractor import extract_elements
from web_agent.extraction.form_extractor import extract_forms
from web_agent.schemas.page_schema import InspectionResult, PageInfo

class PageExplorer:
    def __init__(self, page: Page):
        self.page = page

    async def explore(self, url: str) -> InspectionResult:
        warnings = await navigate(self.page, url, settings.browser_timeout_ms)
        try:
            meta = await extract_page_metadata(self.page)
        except Exception as exc:
            warnings.append(f"Metadata extraction failed after retries: {type(exc).__name__}: {exc}")
            meta = {
                "url": self.page.url,
                "title": "",
                "viewport": {"width": settings.viewport_width, "height": settings.viewport_height},
            }
        stabilized = await stabilize_dom(self.page, settings.dom_stabilization_ms)
        if stabilized:
            warnings.append("Page DOM may still be changing after the stabilization period.")
        inspection_id = f"inspection_{uuid4().hex[:8]}"
        screenshot_path = settings.artifacts_dir / "screenshots" / f"{inspection_id}.png"
        try:
            await capture_screenshot(self.page, screenshot_path)
        except Exception as exc:
            warnings.append(f"Screenshot failed: {type(exc).__name__}: {exc}")
            screenshot_path = None

        try:
            elements = await extract_elements(self.page)
        except Exception as exc:
            warnings.append(f"Element extraction failed: {type(exc).__name__}: {exc}")
            elements = []
        try:
            forms = await extract_forms(self.page)
        except Exception as exc:
            warnings.append(f"Form extraction failed: {type(exc).__name__}: {exc}")
            forms = []
        visible = [element for element in elements if element.state.get("visible")]
        hidden = [element for element in elements if not element.state.get("visible")]
        id_values = [element.attributes.get("id") for element in elements if element.attributes.get("id")]
        duplicate_ids = len(id_values) - len(set(id_values))
        candidates = [candidate for element in elements for candidate in element.locator_candidates]
        ambiguous = sum(1 for candidate in candidates if candidate.ambiguous)
        validated = sum(
            1 for element in elements
            if any(candidate.reliable for candidate in element.locator_candidates)
        )
        unsupported = []
        if await self.page.locator("iframe").count():
            unsupported.append("iframe content is not automatically traversed")
        if await self.page.evaluate("document.querySelector('*')?.shadowRoot != null"):
            unsupported.append("shadow DOM content is not guaranteed to be included")
        counts = {
            "total_elements": len(elements),
            "visible_elements": len(visible),
            "hidden_elements": len(hidden),
            "inputs": sum(e.tag == "input" for e in elements),
            "buttons": sum(e.tag == "button" or e.role == "button" for e in elements),
            "links": sum(e.tag == "a" or e.role == "link" for e in elements),
            "selects": sum(e.tag == "select" for e in elements),
            "textareas": sum(e.tag == "textarea" for e in elements)
        }
        quality = {
            "total_elements": len(elements),
            "visible_elements": len(visible),
            "hidden_elements": len(hidden),
            "elements_with_accessible_names": sum(
                1 for element in elements if element.accessible_name
            ),
            "elements_with_validated_locators": validated,
            "elements_without_reliable_locators": len(elements) - validated,
            "ambiguous_locators": ambiguous,
            "duplicate_elements": duplicate_ids,
            "extraction_warnings": warnings,
        }
        return InspectionResult(
            inspection_id=inspection_id,
            page=PageInfo(url=meta["url"], title=meta["title"], viewport=meta["viewport"]),
            screenshot=str(screenshot_path) if screenshot_path else None,
            forms=forms,
            elements=elements,
            visible_elements=visible,
            hidden_elements=hidden,
            quality_report=quality,
            unsupported_features=unsupported,
            summary=counts,
            warnings=warnings
        )


async def stabilize_dom(page: Page, timeout_ms: int) -> bool:
    deadline_ms = max(300, timeout_ms)
    interval_ms = 200
    elapsed = 0
    previous = None
    stable_reads = 0
    while elapsed < deadline_ms:
        try:
            signature = await page.evaluate(
                "() => document.querySelectorAll('*').length + ':' + document.body?.innerText.length"
            )
        except Exception:
            await page.wait_for_timeout(interval_ms)
            elapsed += interval_ms
            continue
        if signature == previous:
            stable_reads += 1
        else:
            stable_reads = 0
            previous = signature
        if stable_reads >= 2:
            return False
        await page.wait_for_timeout(interval_ms)
        elapsed += interval_ms
    return True
