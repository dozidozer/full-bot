from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def quality_keyboard(url: str, lang: str = "fa") -> InlineKeyboardMarkup:
    labels = {
        "fa": ["۳۶۰p", "۴۸۰p", "۷۲۰p", "۱۰۸۰p", "۴K", "🎵 فقط صدا"],
        "en": ["360p", "480p", "720p", "1080p", "4K", "🎵 Audio Only"],
    }[lang]
    keys = ["360p","480p","720p","1080p","4k","audio"]
    rows = [[InlineKeyboardButton(labels[i], callback_data=f"q:{keys[i]}:0") for i in range(j, j+3)] for j in range(0, 6, 3)]
    return InlineKeyboardMarkup(rows)
