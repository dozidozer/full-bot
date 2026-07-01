from telegram import ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup

def main_menu_keyboard(lang: str) -> ReplyKeyboardMarkup:
    keys = {
        "fa": [["⬇️ دانلود", "🔍 جست‌وجو"], ["📰 اخبار", "⚙️ تنظیمات"]],
        "en": [["⬇️ Download", "🔍 Search"], ["📰 News", "⚙️ Settings"]],
    }.get(lang, [["⬇️", "🔍"], ["📰", "⚙️"]])
    return ReplyKeyboardMarkup(keys, resize_keyboard=True)
