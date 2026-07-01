import asyncio
import logging
from src.utils.logger import setup_logging
from src.database import Database
from src.i18n import I18n
from src.services.downloader import Downloader
from src.services.cleanup import CleanupService
from src.services.searcher import Searcher
from src.handlers.start import start_handlers
from src.handlers.download import download_handlers
from src.handlers.search import search_handlers
from src.handlers.news import news_handlers
from src.handlers.admin import admin_handlers
from src.handlers.callbacks import build_callback_handler

from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, filters,
)
from config import BOT_TOKEN

setup_logging()
log = logging.getLogger("gamevault")

async def post_init(app: Application) -> None:
    db: Database = app.bot_data["db"]
    await db.init()
    cleaner = app.bot_data["cleanup"]
    cleaner.start()
    i18n: I18n = app.bot_data["i18n"]
    await i18n.load()
    me = await app.bot.get_me()
    log.info("Bot online: @%s", me.username)

async def post_shutdown(app: Application) -> None:
    app.bot_data["cleanup"].stop()
    await app.bot_data["db"].close()

def build_app() -> Application:
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .concurrent_updates(True)
        .build()
    )

    db = Database()
    i18n = I18n()
    from config import DOWNLOAD_DIR, COOKIES_DIR
    downloader = Downloader(str(DOWNLOAD_DIR), str(COOKIES_DIR))
    cleaner = CleanupService(downloader)
    searcher = Searcher()

    app.bot_data.update({
        "db": db, "i18n": i18n, "downloader": downloader,
        "cleanup": cleaner, "searcher": searcher,
    })

    for h in start_handlers:        app.add_handler(h)
    for h in download_handlers:     app.add_handler(h)
    for h in search_handlers:       app.add_handler(h)
    for h in news_handlers:         app.add_handler(h)
    for h in admin_handlers:        app.add_handler(h)
    app.add_handler(build_callback_handler(app.bot_data))

    return app

def main() -> None:
    app = build_app()
    log.info("Starting GameVault Bot…")
    app.run_polling(allowed_updates=["message", "callback_query", "chat_member"])

if __name__ == "__main__":
    main()
