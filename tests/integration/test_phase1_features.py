import pytest
from pathlib import Path
from web_agent.browser.browser_manager import BrowserManager
from web_agent.extraction.element_extractor import extract_elements
from web_agent.extraction.form_extractor import extract_forms


@pytest.mark.asyncio
async def test_password_custom_hidden_and_duplicate_ids():
    fixture = Path("tests/fixtures/sample_pages/phase1_features.html").resolve().as_uri()
    async with BrowserManager() as manager:
        await manager.page.goto(fixture)
        elements = await extract_elements(manager.page)
        forms = await extract_forms(manager.page)

    password = next(element for element in elements if element.tag == "input"
                    and element.element_type == "password")
    assert password.text == ""
    assert password.attributes["value"] == "[REDACTED]"
    assert password.state["password"] is True
    assert forms[0]["fields"][0]["value"] == "[REDACTED]"

    assert any(element.role == "button" and element.accessible_name == "Custom action"
               for element in elements)
    assert any(element.role == "tab" for element in elements)
    assert any(element.state["hidden"] for element in elements)

    duplicate = [element for element in elements
                 if element.attributes.get("id") == "duplicate-id"]
    assert len(duplicate) == 2
    assert all(candidate.match_count == 2
               for element in duplicate for candidate in element.locator_candidates
               if candidate.strategy == "css")


@pytest.mark.asyncio
async def test_dynamic_element_is_detected():
    fixture = Path("tests/fixtures/sample_pages/dynamic_elements.html").resolve().as_uri()
    async with BrowserManager() as manager:
        await manager.page.goto(fixture)
        await manager.page.wait_for_timeout(350)
        elements = await extract_elements(manager.page)

    assert any(element.tag == "button" and element.text == "Loaded later"
               for element in elements)
