from typing import Any
from pydantic import BaseModel, Field
from .element_schema import ElementRecord

class PageInfo(BaseModel):
    url: str
    title: str
    viewport: dict[str, int]

class InspectionResult(BaseModel):
    inspection_id: str
    page: PageInfo
    screenshot: str | None = None
    forms: list[dict[str, Any]] = Field(default_factory=list)
    elements: list[ElementRecord] = Field(default_factory=list)
    visible_elements: list[ElementRecord] = Field(default_factory=list)
    hidden_elements: list[ElementRecord] = Field(default_factory=list)
    quality_report: dict[str, Any] = Field(default_factory=dict)
    unsupported_features: list[str] = Field(default_factory=list)
    summary: dict[str, int] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
