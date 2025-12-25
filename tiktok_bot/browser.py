import asyncio
from playwright.async_api import async_playwright
from fake_useragent import UserAgent

class BrowserManager:
    def __init__(self, config):
        self.headless = config.get('headless', False)
        self.user_agent_rotate = config.get('user_agent_rotate', True)
        self.playwright = None
        self.browser = None

    async def init_browser(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=["--disable-blink-features=AutomationControlled"]
        )

    async def create_context(self, proxy=None, cookies=None):
        user_agent = UserAgent().random if self.user_agent_rotate else None

        context_options = {
            "viewport": {"width": 1280, "height": 720},
            "user_agent": user_agent,
            "permissions": ["geolocation"],
            "geolocation": {"latitude": 37.7749, "longitude": -122.4194},
            "locale": "en-US",
            "timezone_id": "America/Los_Angeles"
        }

        if proxy:
            # Parse proxy string http://user:pass@ip:port or http://ip:port
            if '@' in proxy:
                creds, server = proxy.split('@')
                user, password = creds.split('://')[1].split(':')
                context_options["proxy"] = {
                    "server": f"{creds.split('://')[0]}://{server}",
                    "username": user,
                    "password": password
                }
            else:
                context_options["proxy"] = {"server": proxy}

        context = await self.browser.new_context(**context_options)

        if cookies:
            await context.add_cookies(cookies)

        return context

    async def close(self):
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
