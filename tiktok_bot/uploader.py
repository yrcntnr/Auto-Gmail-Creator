import os
import shutil
import asyncio
import json
from playwright.async_api import Page
from .anti_ban import AntiBan
from .caption_spinner import CaptionSpinner
from .utils import save_json
import logging

class Uploader:
    def __init__(self, browser_manager, config, logger):
        self.browser_manager = browser_manager
        self.config = config
        self.logger = logger
        self.anti_ban = AntiBan(config)
        # Use absolute path for templates
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.caption_spinner = CaptionSpinner(os.path.join(base_dir, 'captions', 'templates.txt'))

    async def upload_video(self, account, video_path):
        context = await self.browser_manager.create_context(
            proxy=account.get('proxy'),
            cookies=account.get('cookies')
        )
        page = await context.new_page()

        try:
            # Login check or Session Restore
            await page.goto("https://www.tiktok.com/upload?lang=en")
            await self.anti_ban.random_sleep(3, 5)

            # Check if login is required
            # Simple check: if URL redirects to login or "Log in" button is prominent
            # This selector strategy might need adjustment based on actual TikTok DOM
            if "/login" in page.url or await page.query_selector('button:has-text("Log in")'):
                self.logger.info(f"Account {account['username']} needs login.")

                if not self.config.get('headless', False):
                    self.logger.info("Headless mode is OFF. Waiting 60s for manual login...")
                    # Give user time to log in
                    for i in range(60):
                        if i % 10 == 0:
                            self.logger.info(f"Waiting for login... {60-i}s remaining")
                        await asyncio.sleep(1)

                        # Check if logged in (url changed back to upload)
                        if "/upload" in page.url and "/login" not in page.url:
                            self.logger.info("Login detected!")
                            # Save cookies immediately
                            new_cookies = await context.cookies()
                            account['cookies'] = new_cookies
                            self._save_cookies_to_disk(account)
                            break
                    else:
                        self.logger.warning("Login timeout. Proceeding (might fail)...")
                else:
                    self.logger.warning("Headless mode is ON. Cannot perform manual login. Skipping.")
                    return False

            # Handle file upload
            self.logger.info(f"Uploading {video_path} for {account['username']}")

            # Select file
            # Use a broad strategy to find the upload input
            async with page.expect_file_chooser() as fc_info:
                # Wait a bit for UI to settle
                await asyncio.sleep(2)

                # Check if we are in iframe or main page (TikTok changes this often)
                upload_frame = page.frame_locator('iframe[src*="upload"]')

                # Try to locate inside iframe first
                iframe_selector = 'text=Select file'
                main_selector = 'div[class*="upload"] button, div[class*="upload"] input[type="file"]'

                try:
                    # Check if iframe exists and has the element
                    # We use a short timeout to check for visibility
                    if await upload_frame.owner.count() > 0:
                        try:
                            await upload_frame.locator(iframe_selector).wait_for(state='visible', timeout=3000)
                            await upload_frame.locator(iframe_selector).click()
                        except:
                            # If waiting/clicking in iframe failed, try main page
                            await page.click(main_selector)
                    else:
                        await page.click(main_selector)
                except Exception as e:
                    self.logger.warning(f"Could not click select file normally, trying generic fallback: {e}")
                    # Last resort fallback
                    await page.click('button')


            file_chooser = await fc_info.value
            await file_chooser.set_files(video_path)

            await self.anti_ban.random_sleep(5, 10)

            # Wait for upload to complete
            # TikTok usually shows a preview or progress bar.
            # We wait for the "Post" button to become enabled or specific text "Uploaded"
            # This is a heuristic delay + check.
            self.logger.info("Waiting for upload processing...")
            await asyncio.sleep(10) # Initial wait

            # Set Caption
            caption = self.caption_spinner.get_caption()
            self.logger.info(f"Setting caption: {caption}")

            # Type caption
            # Need to find the editor.
            # Strategy: Find the contenteditable div
            editor_selector = 'div[contenteditable="true"]'

            # Check if inside iframe
            is_iframe = False
            if await upload_frame.owner.count() > 0:
                if await upload_frame.locator(editor_selector).count() > 0:
                    is_iframe = True

            if is_iframe:
                # Updated call to type_humanlike with Locator
                await self.anti_ban.type_humanlike(upload_frame.locator(editor_selector), caption)
            else:
                # Updated call to type_humanlike with Page
                # Check if editor exists on main page first
                if await page.locator(editor_selector).count() > 0:
                    await self.anti_ban.type_humanlike(page, caption, selector=editor_selector)
                else:
                    self.logger.warning("Could not find caption editor!")

            await self.anti_ban.random_sleep(2, 4)

            # Post
            post_button_selector = 'button:has-text("Post")'
            if is_iframe:
                await upload_frame.locator(post_button_selector).click()
            else:
                 await page.click(post_button_selector)

            self.logger.info("Clicked Post. Waiting for confirmation...")
            await self.anti_ban.random_sleep(5, 10)

            # Verify success (URL change or 'Manage your posts' text)
            # For now, we assume success if no error appeared

            # Save cookies after successful session (to persist new tokens)
            new_cookies = await context.cookies()
            account['cookies'] = new_cookies
            self._save_cookies_to_disk(account)

            # Move video to uploaded folder to prevent duplicate uploads
            try:
                uploaded_dir = os.path.join(os.path.dirname(os.path.dirname(video_path)), 'uploaded')
                if not os.path.exists(uploaded_dir):
                    os.makedirs(uploaded_dir)

                filename = os.path.basename(video_path)
                destination = os.path.join(uploaded_dir, filename)
                shutil.move(video_path, destination)
                self.logger.info(f"Moved video to {destination}")
            except Exception as move_err:
                self.logger.error(f"Failed to move uploaded video: {move_err}")

            self.logger.info(f"Upload successful for {account['username']}")
            return True

        except Exception as e:
            self.logger.error(f"Error uploading for {account['username']}: {str(e)}")
            try:
                await page.screenshot(path=f"tiktok_bot/logs/error_{account['username']}.png")
            except:
                pass
            return False
        finally:
            await context.close()

    def _save_cookies_to_disk(self, updated_account):
        # Load current accounts
        base_dir = os.path.dirname(os.path.abspath(__file__))
        accounts_path = os.path.join(base_dir, 'accounts', 'accounts.json')
        if os.path.exists(accounts_path):
            with open(accounts_path, 'r') as f:
                accounts = json.load(f)

            # Update specific account
            for acc in accounts:
                if acc['username'] == updated_account['username']:
                    acc['cookies'] = updated_account['cookies']
                    break

            save_json(accounts_path, accounts)
