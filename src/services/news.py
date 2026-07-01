import asyncio, logging, feedparser
from dataclasses import dataclass
from typing import List
import aiohttp

log = logging.getLogger(__name__)

FEEDS = {
    "gaming": ["https://www.ign.com/articles/feed/rss"],
    "tech": ["https://www.theverge.com/rss/index.xml"],
    "movies": ["https://www.screenrant.com/feed/"]
}

@dataclass
class NewsItem:
    title: str
    link: str
    summary: str

async def fetch_news(category: str, limit: int = 5) -> List[NewsItem]:
    urls = FEEDS.get(category, [])
    if not urls: return []
    loop = asyncio.get_running_loop()
    parsed = await asyncio.gather(*(loop.run_in_executor(None, feedparser.parse, u) for u in urls), return_exceptions=True)
    items = []
    for feed in parsed:
        if isinstance(feed, Exception): continue
        for e in feed.entries[:limit]:
            items.append(NewsItem(title=e.get("title", "—"), link=e.get("link", ""), summary=(e.get("summary") or "")[:300]))
    return items[:limit]

def format_news(items: List[NewsItem]) -> str:
    return "\n\n".join(f"🎬 <b>{i.title}</b>\n{i.summary}\n🔗 <a href=\"{i.link}\">Read more</a>" for i in items)
