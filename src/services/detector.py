import re

PLATFORM_PATTERNS = [
    ("YouTube",     r"(youtube\.com|youtu\.be)"),
    ("TikTok",      r"tiktok\.com"),
    ("Instagram",   r"instagram\.com"),
    ("Twitter/X",   r"(twitter\.com|x\.com)"),
    ("Reddit",      r"reddit\.com"),
    ("Facebook",    r"(facebook\.com|fb\.watch|fb\.com)"),
    ("Vimeo",       r"vimeo\.com"),
    ("Dailymotion", r"dailymotion\.com|dai\.ly"),
    ("Twitch",      r"twitch\.tv"),
]

URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)

def detect_platform(url: str) -> str | None:
    for name, pat in PLATFORM_PATTERNS:
        if re.search(pat, url, re.IGNORECASE): return name
    return None

def extract_url(text: str) -> str | None:
    m = URL_RE.search(text or "")
    return m.group(0) if m else None
