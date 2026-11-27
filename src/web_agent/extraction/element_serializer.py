import json
from pathlib import Path
from web_agent.schemas.page_schema import InspectionResult

def save_inspection(result: InspectionResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result.model_dump(mode="json"), indent=2, ensure_ascii=False), encoding="utf-8")
