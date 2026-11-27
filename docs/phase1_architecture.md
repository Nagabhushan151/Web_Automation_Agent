# Phase 1 Architecture

URL -> BrowserManager -> Navigation -> PageExplorer
     -> Retryable metadata/stabilization + Screenshot
     -> ElementExtractor + locator validation + FormExtractor
     -> Visible/hidden partitions + quality report + Pydantic InspectionResult
     -> JSON artifact

Observation only. No element actions are executed in Phase 1.
