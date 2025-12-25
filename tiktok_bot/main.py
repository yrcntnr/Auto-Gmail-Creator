import asyncio
import yaml
import os
import sys
from .browser import BrowserManager
from .uploader import Uploader
from .utils import setup_logger, load_json, save_json
from .scheduler import Scheduler

def load_config():
    # Use absolute path
    base_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(base_dir, 'config.yaml')
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

async def main():
    # Setup absolute paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    logs_dir = os.path.join(base_dir, 'logs')

    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)

    logger = setup_logger('tiktok_bot', os.path.join(logs_dir, 'bot.log'))
    logger.info("Starting TikTok Bot...")

    config = load_config()

    accounts_path = os.path.join(base_dir, 'accounts', 'accounts.json')
    if not os.path.exists(accounts_path):
        logger.warning(f"Accounts file not found at {accounts_path}")
        logger.warning("Checking for example file...")
        example_path = os.path.join(base_dir, 'accounts', 'accounts.example.json')
        if os.path.exists(example_path):
             logger.info(f"Found {example_path}. Please rename it to accounts.json and add your details.")
        logger.error("Exiting due to missing accounts file.")
        return

    accounts = load_json(accounts_path)

    if not accounts:
        logger.error("No accounts found in accounts/accounts.json")
        return

    browser_manager = BrowserManager(config)
    await browser_manager.init_browser()

    try:
        uploader = Uploader(browser_manager, config, logger)
        scheduler = Scheduler(uploader, config, accounts, logger)

        # Create a dummy video if none exists, just for the 'ready' folder check
        videos_ready_path = os.path.join(base_dir, 'videos', 'ready')
        if not os.path.exists(videos_ready_path):
             os.makedirs(videos_ready_path)

        logger.info("Initializing scheduler...")

        # Start the scheduler loop
        await scheduler.start()

    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await browser_manager.close()
        logger.info("Browser closed.")

if __name__ == "__main__":
    asyncio.run(main())
