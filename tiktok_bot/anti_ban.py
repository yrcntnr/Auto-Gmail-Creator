import random
import time
import asyncio
from playwright.async_api import Page, Locator

class AntiBan:
    def __init__(self, config):
        self.min_delay = config.get('min_delay_seconds', 2)
        self.max_delay = config.get('max_delay_seconds', 10)
        self.mouse_movements = config.get('mouse_movements', True)

    async def random_sleep(self, min_time=None, max_time=None):
        if min_time is None:
            min_time = self.min_delay
        if max_time is None:
            max_time = self.max_delay

        sleep_time = random.uniform(min_time, max_time)
        await asyncio.sleep(sleep_time)

    async def human_mouse_move(self, page: Page):
        if not self.mouse_movements:
            return

        width = page.viewport_size['width']
        height = page.viewport_size['height']

        for _ in range(random.randint(2, 5)):
            x = random.randint(0, width)
            y = random.randint(0, height)
            await page.mouse.move(x, y, steps=random.randint(5, 10))
            await self.random_sleep(0.1, 0.5)

    async def random_scroll(self, page: Page):
        await page.mouse.wheel(0, random.randint(100, 500))
        await self.random_sleep(1, 3)

    async def type_humanlike(self, target, text: str, selector: str = None):
        """
        Types text in a human-like manner.
        :param target: Page or Locator object
        :param text: Text to type
        :param selector: CSS selector (required if target is Page)
        """
        if selector:
            # Target is Page
            await target.focus(selector)
        else:
            # Target is Locator
            await target.focus()

        for char in text:
            # Use appropriate method to type
            if selector:
                await target.keyboard.type(char)
            else:
                # If it's a locator, we still use page.keyboard usually,
                # but locator.type is deprecated in favor of locator.fill or page.keyboard.type.
                # Playwright Locator objects facilitate focusing.
                # After focus, we can use the page's keyboard if we had access to page,
                # or just use locator.press(char) which is tedious.
                # Actually, locator.type() exists but is deprecated.
                # Better approach: locator.press_sequentially(text, delay=...)
                # But we want custom delay variance.

                # If target is locator, we can access its page
                if hasattr(target, 'page'):
                    await target.page.keyboard.type(char)
                else:
                    # Fallback
                    pass

            await self.random_sleep(0.05, 0.2)
