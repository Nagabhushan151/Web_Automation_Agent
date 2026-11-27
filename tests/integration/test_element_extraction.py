import pytest
from pathlib import Path
from web_agent.browser.browser_manager import BrowserManager
from web_agent.extraction.element_extractor import extract_elements

@pytest.mark.asyncio
async def test_extracts_local_fixture():
    fixture = Path("tests/fixtures/sample_pages/simple_form.html").resolve().as_uri()
    async with BrowserManager() as manager:
        await manager.page.goto(fixture)
        elements = await extract_elements(manager.page)
    assert any(e.tag == "input" for e in elements)
    assert any(e.tag == "button" for e in elements)
    assert any(e.tag == "select" for e in elements)
