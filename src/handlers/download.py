import logging
from telegram import Update
from telegram.constants import ChatAction, ParseMode
from telegram.ext import MessageHandler, filters, ContextTypes
from src.services.detector import detect_platform, extract_url
from src.keyboards.quality import quality_keyboard
from src.utils.rate_limit import rate_limited
from src.utils.formatters import human_size

log = logging.getLogger(__name__)

@rate_limited
async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    db = ctx.application.bot_data["db"]
    if await db.is_banned(update.effective_user.id): return
    text = update.message.text or ""
    url = extract_url(text)
    if not url: return
    platform = detect_platform(url) or "Unknown"
    lang = await db.get_lang(update.effective_user.id)
    i18n = ctx.application.bot_data["i18n"]

    ctx.user_data["pending_url"] = url
    await update.message.reply_text(
        i18n.t(lang, "link_detected", platform=platform) + "\n\n" + i18n.t(lang, "choose_quality"),
        reply_markup=quality_keyboard(url, lang),
        parse_mode="Markdown",
    )

async def perform_download(update, ctx, url: str, quality: str):
    db = ctx.application.bot_data["db"]
    lang = await db.get_lang(update.effective_user.id)
    i18n = ctx.application.bot_data["i18n"]
    cleaner = ctx.application.bot_data["cleanup"]
    downloader = ctx.application.bot_data["downloader"]

    status = await ctx.bot.send_message(chat_id=update.effective_chat.id, text=i18n.t(lang, "downloading"))
    await ctx.bot.send_chat_action(update.effective_chat.id, ChatAction.UPLOAD_VIDEO)

    result = await downloader.download(url, quality)
    if not result.success:
        await status.edit_text(i18n.t(lang, "download_failed", error=result.error))
        return

    if result.filesize > 50 * 1024 * 1024:
        await status.edit_text(i18n.t(lang, "too_large", size=result.filesize // (1024*1024)))
        cleaner.schedule_deletion(result.file_path, delay=5)
        return

    await status.edit_text(i18n.t(lang, "uploading"))
    caption = f"🎬 <b>{result.title}</b>\n👤 {result.uploader}\n📦 {human_size(result.filesize)} • {quality}"
    try:
        if result.is_audio or result.file_path.endswith((".m4a", ".mp3", ".opus")):
            await ctx.bot.send_audio(chat_id=update.effective_chat.id, audio=open(result.file_path, "rb"), caption=caption, parse_mode=ParseMode.HTML)
        else:
            await ctx.bot.send_video(chat_id=update.effective_chat.id, video=open(result.file_path, "rb"), caption=caption, parse_mode=ParseMode.HTML, supports_streaming=True, duration=result.duration)
    except Exception as e:
        await status.edit_text(i18n.t(lang, "download_failed", error=str(e)[:200]))
        cleaner.schedule_deletion(result.file_path, delay=5)
        return

    await status.delete()
    await ctx.bot.send_message(update.effective_chat.id, i18n.t(lang, "sent_delete_notice"))
    cleaner.schedule_deletion(result.file_path, delay=60)
    await db.incr_downloads(update.effective_user.id)
    await db.bump("downloads_total")

download_handlers = [ MessageHandler(filters.TEXT & ~filters.COMMAND, on_text) ]
