# GameVault Bot
## Setup
1. `cp .env.example .env`  # fill BOT_TOKEN, ADMIN_IDS
2. `pip install -r requirements.txt`
3. (optional) Put cookies/instagram_cookies.txt etc. (Netscape format)
4. `python bot.py`

## Notes
- ffmpeg required (Dockerfile installs it).
- Telegram cloud cap: 50MB/file. For larger, run telegram-bot-api locally.
