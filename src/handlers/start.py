from telegram import Update
from telegram.ext import CommandHandler, ContextTypes
from src.keyboards.main import main_menu_keyboard
from src.utils.rate_limit import rate_limited

async def start_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    db = ctx.application.bot_data["db"]
    user = update.effective_user
    await db.ensure_user(user.id, user.username or "")
    if await db.is_banned(user.id): return
    lang = await db.get_lang(user.id)
    i18n = ctx.application.bot_data["i18n"]
    text = i18n.t(lang, "welcome") + "\n\n" + i18n.t(lang, "menu")
    await update.message.reply_text(text, reply_markup=main_menu_keyboard(lang), parse_mode="Markdown")

@rate_limited
async def menu_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    db = ctx.application.bot_data["db"]
    lang = await db.get_lang(update.effective_user.id)
    i18n = ctx.application.bot_data["i18n"]
    await update.message.reply_text(i18n.t(lang, "menu"), reply_markup=main_menu_keyboard(lang), parse_mode="Markdown")

start_handlers = [
    CommandHandler("start", start_cmd),
    CommandHandler("menu", menu_cmd),
]
