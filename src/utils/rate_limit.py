import time, functools
from collections import defaultdict
from config import RATE_LIMIT_PER_MIN

_bucket = defaultdict(list)

def rate_limited(func):
    @functools.wraps(func)
    async def wrapper(update, ctx, *args, **kwargs):
        uid = update.effective_user.id if update.effective_user else 0
        now = time.time()
        window = [t for t in _bucket[uid] if now - t < 60]
        if len(window) >= RATE_LIMIT_PER_MIN:
            try: await update.effective_message.reply_text("🐢 Slow down!")
            except: pass
            return
        window.append(now); _bucket[uid] = window
        return await func(update, ctx, *args, **kwargs)
    return wrapper
