# TikTok Automated Upload Bot

A fully automated TikTok bot for uploading videos with multi-account support, scheduling, proxy management, and anti-ban features.

## Features

- **Multi-Account Support**: Manage unlimited accounts with session persistence (cookies).
- **Proxy Support**: Assign unique proxies to each account.
- **Bulk Upload**: Uploads videos from a local folder.
- **Duplicate Prevention**: Automatically moves uploaded videos to an `uploaded/` folder.
- **Scheduling**: Define daily operating windows (e.g., 08:00 - 22:00) and random intervals between uploads.
- **Caption Spinning**: Randomize captions with emojis and hashtags to avoid detection.
- **Anti-Ban**: Human-like mouse movements, random delays, and browser fingerprint management.

## Installation

1. **Clone the repository** (if you haven't already).

2. **Install dependencies**:
   ```bash
   pip install -r tiktok_bot/requirements.txt
   playwright install chromium
   ```

3. **Prepare Accounts**:
   - Copy `tiktok_bot/accounts/accounts.example.json` to `tiktok_bot/accounts/accounts.json`.
   - Edit `tiktok_bot/accounts/accounts.json` with your TikTok credentials and proxies.
     ```json
     [
       {
         "username": "myuser",
         "password": "mypassword",
         "proxy": "http://user:pass@ip:port",
         "cookies": null
       }
     ]
     ```
   - *Note*: If `cookies` is `null`, the bot will attempt to log in. Ideally, you should perform a manual login once (using headful mode) or paste valid cookies.

4. **Prepare Content**:
   - Place your video files (`.mp4`, `.mov`) in `tiktok_bot/videos/ready/`.
   - Edit `tiktok_bot/captions/templates.txt` with your desired captions.

5. **Configuration**:
   - Edit `tiktok_bot/config.yaml` to adjust scheduling hours, delays, and headless mode.

## Usage

Run the bot from the root directory as a module:

```bash
python -m tiktok_bot.main
```

### Headless vs Headful
- By default, `headless` is set to `false` in `config.yaml` to allow you to see what the bot is doing and handle manual logins if necessary.
- For server deployment, set `headless: true`.

## Directory Structure
- `tiktok_bot/accounts/`: JSON file for account credentials.
- `tiktok_bot/videos/ready/`: Put videos here.
- `tiktok_bot/videos/uploaded/`: Videos are moved here after upload.
- `tiktok_bot/logs/`: Application logs and error screenshots.
- `tiktok_bot/proxies/`: Proxy list (optional reference).

## Disclaimer
This tool is for educational purposes only. Automated uploading may violate TikTok's Terms of Service. Use at your own risk.
