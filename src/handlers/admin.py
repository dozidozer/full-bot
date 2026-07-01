import asyncio, platform, shutil
import psutil
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import CommandHandler, ContextTypes
from config import ADMIN_IDS

def is_admin(uid: int) -> bool: return uid in ADMIN_IDS

async def admin_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Stats", callback_data="a:stats"), InlineKeyboardButton("📡 Broadcast",callback_data="a:bc")],
        [InlineKeyboardButton("🖥 System", callback_data="a:sys"), InlineKeyboardButton("🧹 Cleanup", callback_data="a:clean")],
    ])
    await update.message.reply_text("🛠 Admin Panel", reply_markup=kb)

async def handle_admin_cb(update: Update, ctx: ContextTypes.DEFAULT_TYPE, action: str):
    if not is_admin(update.effective_user.id): return
    db = ctx.application.bot_data["db"]
    if action == "stats":
        total = await db.total_users()
        dn = await db.stat("downloads_total")
        await update.callback_query.message.reply_text(f"📊 <b>Stats</b>\nUsers: {total}\nDownloads: {dn}", parse_mode="HTML")
    elif action == "sys":
        cpu = psutil.cpu_percent()
        mem = psutil.virtual_memory().percent
        disk = shutil.disk_usage("/")
        await update.callback_query.message.reply_text(f"🖥 <b>System</b>\nCPU: {cpu}%\nRAM: {mem}%\nDisk: {disk.used//(1024**3)}/{disk.total//(1024**3)} GB", parse_mode="HTML")
    elif action == "clean":
        n = ctx.application.bot_data["downloader"].purge_old(max_age_seconds=0)
        await update.callback_query.message.reply_text(f"🧹 Deleted {n} files.")

admin_handlers = [ CommandHandler("admin", admin_cmd) ]
