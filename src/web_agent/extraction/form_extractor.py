from playwright.async_api import Page, Error as PlaywrightError

async def extract_forms(page: Page) -> list[dict]:
    script = """() => Array.from(document.forms).map((form, i) => {
      const fields = Array.from(form.querySelectorAll('input,select,textarea'))
        .map(field => ({
          name: field.name || null,
          id: field.id || null,
          type: field.type || (field.tagName.toLowerCase() === 'select' ? 'select' : 'textarea'),
          required: field.required === true || field.getAttribute('aria-required') === 'true',
          password: (field.type || '').toLowerCase() === 'password',
          value: (field.type || '').toLowerCase() === 'password' ? '[REDACTED]' : undefined
        }));
      return {
        form_id: form.id || form.getAttribute('name') || `form_${i+1}`,
        action: form.getAttribute('action') || '',
        method: (form.getAttribute('method') || 'get').toLowerCase(),
        field_count: fields.length,
        fields
      };
    })"""
    last_error = None
    for attempt in range(3):
        try:
            return await page.evaluate(script)
        except PlaywrightError as exc:
            last_error = exc
            if attempt < 2:
                await page.wait_for_timeout(200 * (attempt + 1))
                continue
            raise RuntimeError(f"Form extraction failed after retries: {exc}") from exc
