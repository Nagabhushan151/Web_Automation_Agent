def build_locator_candidates(tag: str, attrs: dict, role: str | None,
                             label: str | None, placeholder: str | None,
                             text: str) -> list[dict[str, str]]:
    candidates: list[dict[str, str]] = []
    name = label or text or attrs.get("aria-label")
    if role and name:
        candidates.append({"strategy": "role", "value": f"{role}::{name}"})
    if label:
        candidates.append({"strategy": "label", "value": label})
    if placeholder:
        candidates.append({"strategy": "placeholder", "value": placeholder})
    if attrs.get("data-testid"):
        candidates.append({"strategy": "test_id", "value": attrs["data-testid"]})
    if attrs.get("id"):
        candidates.append({"strategy": "css", "value": f"#{attrs['id']}"})
    if attrs.get("name"):
        candidates.append({"strategy": "name", "value": attrs["name"]})
    if tag == "a" and attrs.get("href"):
        candidates.append({"strategy": "href", "value": attrs["href"]})
    return candidates
