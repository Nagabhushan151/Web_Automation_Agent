# Web Automation Agent — Phase 1

Website exploration and interactive element extraction engine.

## Setup (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
python -m playwright install chromium
Copy-Item .env.example .env
```

If virtual-environment activation is blocked, use `.venv\Scripts\python.exe` instead of `python`.

## Run an inspection

```powershell
python -m web_agent.main https://example.com
```

Or inspect the included local demo:

```powershell
python -m web_agent.main http://127.0.0.1:8000
```

In a second terminal, serve the demo fixture:

```powershell
python -m http.server 8000 --directory tests/fixtures/sample_pages
```

Results are written to `artifacts/inspections/` and screenshots to `artifacts/screenshots/`.

## Run tests

```powershell
pytest -v
```

## Phase 1 scope

Phase 1 observes pages and produces a structured, validated inspection. It separates visible and hidden elements, redacts password values, validates locator candidates against the original DOM element, stabilizes dynamic DOM changes, and records extraction quality metrics.

The engine does not click, fill, submit, or execute transactions. Browser inspection is best-effort; shadow DOM, iframe internals, canvas controls, bot protection, and complex custom widgets remain limitations.
