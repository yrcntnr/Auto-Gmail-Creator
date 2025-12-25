import asyncio
import os
import random
from datetime import datetime, time as dtime
import pytz
from .utils import get_random_video

class Scheduler:
    def __init__(self, uploader, config, accounts, logger):
        self.uploader = uploader
        self.config = config
        self.accounts = accounts
        self.logger = logger
        # Use absolute path
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.video_dir = os.path.join(base_dir, 'videos', 'ready')
        self.running = False

        # Track daily uploads: { "username": { "date": "YYYY-MM-DD", "count": 0 } }
        self.daily_uploads = {}

    async def job(self, account):
        username = account['username']
        today = datetime.now().strftime("%Y-%m-%d")

        # Initialize or reset counter if day changed
        if username not in self.daily_uploads or self.daily_uploads[username]['date'] != today:
            self.daily_uploads[username] = {"date": today, "count": 0}

        # Check limit
        max_uploads = self.config.get('max_uploads_per_account_day', 5)
        if self.daily_uploads[username]['count'] >= max_uploads:
            self.logger.info(f"Account {username} reached daily limit of {max_uploads} uploads. Skipping.")
            return

        self.logger.info(f"Starting scheduled job for {username}")
        video_path = get_random_video(self.video_dir)
        if not video_path:
            self.logger.warning("No videos found in ready folder.")
            return

        # Uploader is async, so we await it directly
        success = await self.uploader.upload_video(account, video_path)

        if success:
            self.daily_uploads[username]['count'] += 1
            self.logger.info(f"Account {username} uploaded {self.daily_uploads[username]['count']}/{max_uploads} today.")

    def is_within_schedule(self):
        start_str = self.config.get('start_time', "00:00")
        end_str = self.config.get('end_time', "23:59")
        timezone_str = self.config.get('timezone', "UTC")

        try:
            tz = pytz.timezone(timezone_str)
            now = datetime.now(tz).time()

            start_time = datetime.strptime(start_str, "%H:%M").time()
            end_time = datetime.strptime(end_str, "%H:%M").time()

            if start_time <= end_time:
                return start_time <= now <= end_time
            else: # Crosses midnight
                return now >= start_time or now <= end_time
        except Exception as e:
            self.logger.error(f"Error parsing schedule time: {e}. Defaulting to True.")
            return True

    async def start(self):
        self.running = True
        self.logger.info("Scheduler started.")

        # Create a task for each account
        tasks = []
        for account in self.accounts:
            tasks.append(asyncio.create_task(self.run_account_loop(account)))

        await asyncio.gather(*tasks)

    async def run_account_loop(self, account):
        while self.running:
            if not self.is_within_schedule():
                self.logger.info(f"Outside configured schedule ({self.config.get('start_time')} - {self.config.get('end_time')}). Waiting...")
                await asyncio.sleep(60 * 10) # Wait 10 minutes before checking again
                continue

            # Calculate next run time
            minutes = random.randint(
                self.config['upload_delay_range_minutes'][0],
                self.config['upload_delay_range_minutes'][1]
            )
            delay_seconds = minutes * 60
            self.logger.info(f"Account {account['username']} will run next in {minutes} minutes.")

            await asyncio.sleep(delay_seconds)

            # Double check schedule before running
            if self.is_within_schedule():
                await self.job(account)
