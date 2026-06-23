import asyncio
from typing import Any, Dict, Optional

from core.redis_bus import MessageBus
from core.utils import logger


class WebAutomation:
    """U46 – Web Automation / Scraping.

    Uses Selenium Firefox headless.
    If selenium/geckodriver isn't installed, unit answers in degraded mode.
    """

    def __init__(self) -> None:
        self.bus = MessageBus(use_redis=True)
        self.driver = None
        self.available = True

        try:
            from selenium import webdriver  # noqa: F401
        except Exception as exc:
            logger.warning("U46: selenium not available: %s", exc)
            self.available = False

    async def start_browser(self) -> str:
        if not self.available:
            return "Selenium not available in this environment."

        try:
            from selenium import webdriver

            options = webdriver.FirefoxOptions()
            options.add_argument("--headless")
            self.driver = webdriver.Firefox(options=options)
            return "Browser started (headless)."
        except Exception as exc:
            logger.error("U46: Browser init failed: %s", exc)
            self.driver = None
            return f"Could not start browser: {exc}"

    async def navigate(self, url: str) -> str:
        if not self.driver:
            return "Browser not started. Use start_browser first."

        try:
            self.driver.get(url)
            return f"Navigated to {url}. Title: {self.driver.title}"
        except Exception as exc:
            return f"Navigation error: {exc}"

    async def extract_text(self, limit: int = 1000) -> str:
        if not self.driver:
            return "Browser not started."

        try:
            from selenium.webdriver.common.by import By

            text = self.driver.find_element(By.TAG_NAME, "body").text or ""
            return text[: max(0, int(limit))]
        except Exception as exc:
            return f"Extraction error: {exc}"

    async def handle_command(self, action: str, params: Dict[str, Any]) -> str:
        if action == "start_browser":
            return await self.start_browser()
        if action == "navigate":
            return await self.navigate(params.get("url") or "https://example.com")
        if action == "extract_text":
            return await self.extract_text(limit=int(params.get("limit") or 1000))
        return "Unknown web command. Use start_browser/navigate/extract_text."


async def run_forever() -> None:
    unit = WebAutomation()

    async def cmd_handler(data: Dict[str, Any]) -> None:
        try:
            action = data.get("action")
            params = data.get("params") or {}
            if not action:
                return
            result = await unit.handle_command(action, params)
            await unit.bus.publish("speak", {"text": result, "lang": data.get("lang", "en")})
        except Exception as exc:
            logger.error("U46 command handler error: %s", exc)

    await unit.bus.subscribe("web_automation_command", cmd_handler)
    while True:
        await asyncio.sleep(3600)

