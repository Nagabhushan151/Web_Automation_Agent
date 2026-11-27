from typing import Any
from pydantic import BaseModel, Field

class LocatorCandidate(BaseModel):
    strategy: str
    value: str
    match_count: int = 0
    identifies_original: bool = False
    visible: bool = False
    enabled: bool = True
    ambiguous: bool = True
    reliable: bool = False
    error: str | None = None

class BoundingBox(BaseModel):
    x: float
    y: float
    width: float
    height: float

class ElementRecord(BaseModel):
    element_id: str
    tag: str
    role: str | None = None
    accessible_name: str | None = None
    element_type: str | None = None
    text: str = ""
    label: str | None = None
    placeholder: str | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    state: dict[str, Any] = Field(default_factory=dict)
    bounding_box: BoundingBox | None = None
    locator_candidates: list[LocatorCandidate] = Field(default_factory=list)
    form_id: str | None = None
    options: list[dict[str, Any]] = Field(default_factory=list)
