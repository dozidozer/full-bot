import asyncio, logging
from dataclasses import dataclass
from typing import List
import yt_dlp

log = logging.getLogger(__name__)

@dataclass
class SearchResult:
    title: str
    url: str
    duration: int
    is_short: bool = False

class Searcher:
    def __init__(self):
        self.ydl_opts = { "quiet": True, "no_warnings": True, "skip_download": True, "extract_flat": "in_playlist", "default_search": "ytsearch" }

    def _yt_sync(self, query: str, n: int):
        with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
            data = ydl.extract_info(f"ytsearch{n}:{query}", download=False)
            return data.get("entries", []) if data else []

    async def youtube(self, query: str, n: int = 8) -> List[SearchResult]:
        loop = asyncio.get_running_loop()
        try:
            entries = await loop.run_in_executor(None, self._yt_sync, query, n)
        except Exception as e:
            log.warning("YT search failed: %s", e)
            return []
        out = []
        for e in entries:
            if not e: continue
            url = e.get("url") or f"https://www.youtube.com/watch?v={e.get('id')}"
            out.append(SearchResult(title=e.get("title", "—"), url=url, duration=int(e.get("duration") or 0), is_short="/shorts/" in url))
        return out
