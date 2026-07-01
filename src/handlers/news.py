import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CommandHandler, ContextTypes
from src.services.news import fetch_news, format_news
from src.utils.rate_limit import rate_limited

log = logging.getLogger(__name__)

@rate_limited
async def news_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 Gaming", callback_data="news:gaming"), InlineKeyboardButton("💻 Tech", callback_data="news:tech")],
        [InlineKeyboardButton("🎬 Movies", callback_data="news:movies")]
    ])
    await update.message.reply_text("📰 Choose category:", reply_markup=kb)

async def send_news(update: Update, ctx: ContextTypes.DEFAULT_TYPE, cat: str):
    msg = await update.callback_query.message.reply_text("⏳ Fetching latest news…")
    items = await fetch_news(cat, limit=4)
    await msg.delete()
    if not items:
        await update.effective_message.reply_text("No news found.")
        return
    await update.effective_message.reply_text(format_news(items), parse_mode="HTML", disable_web_page_preview=True)

news_handlers = [ CommandHandler("news", news_cmd) ]
