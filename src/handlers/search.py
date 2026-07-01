import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CommandHandler, ContextTypes
from src.services.searcher import Searcher
from src.utils.rate_limit import rate_limited
from src.utils.formatters import human_duration

log = logging.getLogger(__name__)

@rate_limited
async def search_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("🎬 YouTube", callback_data="s:yt"), InlineKeyboardButton("🌐 All", callback_data="s:all")],
        [InlineKeyboardButton("🎮 Gaming", callback_data="s:gaming")],
    ])
    await update.message.reply_text("🔍 Choose a category:", reply_markup=kb)

search_handlers = [ CommandHandler("search", search_cmd) ]
