import logging
from telegram import Update
from telegram.ext import CallbackQueryHandler, ContextTypes

log = logging.getLogger(__name__)

def build_callback_handler(bot_data) -> CallbackQueryHandler:
    async def cb(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        q = update.callback_query
        await q.answer()
        data = q.data or ""
        try:
            if data.startswith("lang:"):
                lang = data[5:]
                db = ctx.application.bot_data["db"]
                await db.set_lang(q.from_user.id, lang)
                from src.keyboards.main import main_menu_keyboard
                i18n = ctx.application.bot_data["i18n"]
                await q.message.edit_text(i18n.t(lang, "lang_set") + "\n\n" + i18n.t(lang, "menu"), reply_markup=main_menu_keyboard(lang), parse_mode="Markdown")
            elif data.startswith("q:"):
                _, quality, idx = data.split(":", 2)
                url = ctx.user_data.get("pending_url")
                if not url:
                    await q.message.reply_text("⚠️ Session expired. Send the link again.")
                    return
                await q.message.delete()
                from src.handlers.download import perform_download
                await perform_download(update, ctx, url, quality)
            elif data.startswith("s:"):
                await q.message.reply_text("🔎 Send search keyword now.")
            elif data.startswith("r:"):
                idx = int(data[2:])
                results = ctx.user_data.get("search_results", [])
                if 0 <= idx < len(results):
                    url = results[idx].url
                    ctx.user_data["pending_url"] = url
                    from src.keyboards.quality import quality_keyboard
                    db = ctx.application.bot_data["db"]
                    lang = await db.get_lang(q.from_user.id)
                    i18n = ctx.application.bot_data["i18n"]
                    await q.message.reply_text(i18n.t(lang, "choose_quality"), reply_markup=quality_keyboard(url, lang), parse_mode="Markdown")
            elif data.startswith("news:"):
                cat = data[5:]
                from src.handlers.news import send_news
                await send_news(update, ctx, cat)
            elif data.startswith("a:"):
                from src.handlers.admin import handle_admin_cb
                await handle_admin_cb(update, ctx, data[2:])
        except Exception as e:
            log.exception("callback error")
    return CallbackQueryHandler(cb)
