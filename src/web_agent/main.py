import argparse
import asyncio
import logging
from pathlib import Path
from web_agent.browser.browser_manager import BrowserManager
from web_agent.config import settings
from web_agent.extraction.element_serializer import save_inspection
from web_agent.exploration.page_explorer import PageExplorer
from web_agent.logging_config import configure_logging

async def run(url: str) -> Path:
    async with BrowserManager() as manager:
        result = await PageExplorer(manager.page).explore(url)
    output = settings.artifacts_dir / "inspections" / f"{result.inspection_id}.json"
    save_inspection(result, output)
    logging.info("Inspection saved: %s", output)
    logging.info("Summary: %s", result.summary)
    return output

def main():
    configure_logging()
    parser = argparse.ArgumentParser(description="Explore a website and extract interactive elements.")
    parser.add_argument("url", help="Full website URL, including https://")
    args = parser.parse_args()
    path = asyncio.run(run(args.url))
    print(f"Saved inspection JSON: {path}")

if __name__ == "__main__":
    main()
