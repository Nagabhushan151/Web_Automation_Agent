from playwright.async_api import Page, Error as PlaywrightError
from web_agent.schemas.element_schema import ElementRecord, BoundingBox, LocatorCandidate
from web_agent.extraction.locator_builder import build_locator_candidates


EXTRACT_SCRIPT = r'''() => {
  const uidPrefix = 'weae';
  const meaningfulRoles = new Set([
    'button','link','checkbox','radio','combobox','textbox','searchbox','menuitem',
    'menuitemcheckbox','menuitemradio','tab','switch','slider','spinbutton','option',
    'treeitem','gridcell','dialog'
  ]);
  const selector = [
    'a[href]','button','input','select','textarea','summary',
    '[role]','[contenteditable="true"]','[tabindex]','[onclick]',
    '[aria-haspopup],[aria-expanded],[aria-pressed],[aria-selected]'
  ].join(',');
  const nodes = Array.from(document.querySelectorAll(selector));
  const seen = new Set();
  const normalizedText = value => (value || '').replace(/\s+/g,' ').trim().slice(0,500);
  const visible = el => {
    const style = getComputedStyle(el);
    const rect = el.getBoundingClientRect();
    return style.display !== 'none' && style.visibility !== 'hidden'
      && style.opacity !== '0' && rect.width > 0 && rect.height > 0;
  };
  const roleFor = el => {
    const explicit = el.getAttribute('role');
    if (explicit) return explicit.toLowerCase();
    const tag = el.tagName.toLowerCase();
    if (tag === 'button') return 'button';
    if (tag === 'a' && el.hasAttribute('href')) return 'link';
    if (tag === 'textarea') return 'textbox';
    if (tag === 'select') return 'combobox';
    if (tag === 'input') {
      const type = (el.getAttribute('type') || 'text').toLowerCase();
      if (type === 'checkbox') return 'checkbox';
      if (type === 'radio') return 'radio';
      if (type === 'submit' || type === 'button' || type === 'reset') return 'button';
      return type === 'search' ? 'searchbox' : 'textbox';
    }
    return explicit || null;
  };
  const labelFor = el => {
    if (el.labels && el.labels.length) {
      return normalizedText(Array.from(el.labels).map(x => x.innerText).join(' ')) || null;
    }
    const ariaLabelledBy = el.getAttribute('aria-labelledby');
    if (ariaLabelledBy) {
      const text = ariaLabelledBy.split(/\s+/).map(id => document.getElementById(id)?.innerText || '').join(' ');
      if (normalizedText(text)) return normalizedText(text);
    }
    if (el.getAttribute('aria-label')) return normalizedText(el.getAttribute('aria-label'));
    if (el.tagName.toLowerCase() === 'button') return normalizedText(el.innerText);
    if (el.tagName.toLowerCase() === 'img') return normalizedText(el.getAttribute('alt'));
    return null;
  };
  const accessibleName = el => {
    const label = labelFor(el);
    if (label) return label;
    const aria = el.getAttribute('aria-label');
    if (aria) return normalizedText(aria);
    const title = el.getAttribute('title');
    if (title) return normalizedText(title);
    const alt = el.getAttribute('alt');
    if (alt) return normalizedText(alt);
    const placeholder = el.getAttribute('placeholder');
    if (placeholder) return normalizedText(placeholder);
    return normalizedText(el.innerText || el.value || el.textContent);
  };
  const items = [];
  for (const el of nodes) {
    const tag = el.tagName.toLowerCase();
    const role = roleFor(el);
    const tabIndex = el.tabIndex;
    const interactive = ['a','button','input','select','textarea','summary'].includes(tag)
      || (role && meaningfulRoles.has(role))
      || el.isContentEditable
      || el.hasAttribute('onclick')
      || (tabIndex >= 0 && el.hasAttribute('tabindex'))
      || ['menuitem','menuitemcheckbox','menuitemradio','tab','switch','slider','spinbutton','option'].includes(role);
    if (!interactive || seen.has(el)) continue;
    seen.add(el);
    const uid = `${uidPrefix}_${items.length + 1}`;
    el.setAttribute('data-web-agent-extract-id', uid);
    const rect = el.getBoundingClientRect();
    const type = el.getAttribute('type') || (tag === 'select' ? 'select' : null);
    const password = tag === 'input' && (type || '').toLowerCase() === 'password';
    const attrs = {};
    for (const name of [
      'id','name','type','required','disabled','checked','href','title','data-testid',
      'aria-label','aria-labelledby','aria-required','aria-checked','aria-selected',
      'aria-expanded','aria-haspopup','aria-pressed','tabindex','contenteditable',
      'autocomplete','for','placeholder','alt','value'
    ]) {
      if (!el.hasAttribute(name)) continue;
      if (password && name === 'value') attrs[name] = '[REDACTED]';
      else attrs[name] = el.getAttribute(name);
    }
    if (password) attrs['value'] = '[REDACTED]';
    const form = el.closest('form');
    const options = tag === 'select'
      ? Array.from(el.options).map(o => ({label:o.text, value:o.value, selected:o.selected}))
      : [];
    items.push({
      index:items.length,
      uid,
      tag,
      role,
      accessibleName:accessibleName(el),
      type,
      text:password ? '' : normalizedText(el.innerText || el.value || el.textContent),
      label:labelFor(el),
      placeholder:el.getAttribute('placeholder'),
      attrs,
      password,
      visible:visible(el),
      enabled:!el.disabled && el.getAttribute('aria-disabled') !== 'true',
      checked:typeof el.checked === 'boolean' ? !!el.checked : (
        el.hasAttribute('aria-checked') ? el.getAttribute('aria-checked') : null),
      selected:typeof el.selected === 'boolean' ? !!el.selected : (
        el.hasAttribute('aria-selected') ? el.getAttribute('aria-selected') : null),
      rect:{x:rect.x,y:rect.y,width:rect.width,height:rect.height},
      formId:form ? (form.id || form.getAttribute('name') || `form_${Array.from(document.forms).indexOf(form)+1}`) : null,
      options
    });
  }
  return items;
}'''


async def extract_elements(page: Page) -> list[ElementRecord]:
    last_error = None
    raw_items = None
    for attempt in range(3):
        try:
            raw_items = await page.evaluate(EXTRACT_SCRIPT)
            break
        except PlaywrightError as exc:
            last_error = exc
            if attempt < 2:
                await page.wait_for_timeout(200 * (attempt + 1))
                continue
            raise RuntimeError(f"Element extraction failed after retries: {exc}") from exc
    records: list[ElementRecord] = []
    for item in raw_items:
        attrs = item["attrs"]
        candidates = build_locator_candidates(
            item["tag"], attrs, item["role"], item["label"],
            item["placeholder"], item["text"] or item["accessibleName"]
        )
        validated = await validate_locator_candidates(page, item["uid"], item, candidates)
        records.append(ElementRecord(
            element_id=f"el_{item['index']+1:04d}",
            tag=item["tag"],
            role=item["role"],
            accessible_name=item["accessibleName"],
            element_type=item["type"],
            text=item["text"],
            label=item["label"],
            placeholder=item["placeholder"],
            attributes=attrs,
            state={
                "visible": item["visible"],
                "hidden": not item["visible"],
                "enabled": item["enabled"],
                "checked": item["checked"],
                "selected": item["selected"],
                "password": item["password"]
            },
            bounding_box=BoundingBox(**item["rect"]),
            locator_candidates=[LocatorCandidate(**c) for c in validated],
            form_id=item["formId"],
            options=item["options"]
        ))
    return records


async def validate_locator_candidates(
    page: Page, uid: str, item: dict, candidates: list[dict[str, str]]
) -> list[dict]:
    role_name = item["accessibleName"] or item["label"] or item["text"]
    validated = []
    for candidate in candidates:
        strategy = candidate["strategy"]
        value = candidate["value"]
        locator = None
        try:
            if strategy == "role":
                role_value, name = value.split("::", 1)
                locator = page.get_by_role(role_value, name=name, exact=False)
            elif strategy == "label":
                locator = page.get_by_label(value, exact=False)
            elif strategy == "placeholder":
                locator = page.get_by_placeholder(value, exact=True)
            elif strategy == "test_id":
                locator = page.get_by_test_id(value)
            elif strategy == "name":
                locator = page.locator(f'[name="{value.replace(chr(34), chr(92)+chr(34))}"]')
            elif strategy == "css":
                locator = page.locator(value)
            elif strategy == "href":
                locator = page.locator(f'a[href="{value.replace(chr(34), chr(92)+chr(34))}"]')
            else:
                continue
            match_count = await locator.count()
            identifies = False
            visible = False
            enabled = True
            if match_count == 1:
                handle = await locator.element_handle()
                if handle:
                    identifies = await handle.evaluate(
                        "(node, uid) => node.getAttribute('data-web-agent-extract-id') === uid",
                        uid
                    )
                    visible = await handle.is_visible()
                    enabled = await handle.is_enabled()
                    await handle.dispose()
            ambiguous = match_count != 1
            validated.append({
                **candidate,
                "match_count": match_count,
                "identifies_original": bool(identifies),
                "visible": bool(visible),
                "enabled": bool(enabled),
                "ambiguous": ambiguous,
                "reliable": match_count == 1 and identifies,
            })
        except (PlaywrightError, Exception) as exc:
            validated.append({
                **candidate,
                "match_count": 0,
                "identifies_original": False,
                "visible": False,
                "enabled": True,
                "ambiguous": True,
                "reliable": False,
                "error": f"{type(exc).__name__}: {exc}",
            })
    return validated
