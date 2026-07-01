import asyncio, logging, time, shutil
from pathlib import Path
from dataclasses import dataclass
from typing import Optional
import yt_dlp

log = logging.getLogger(__name__)

QUALITY_FORMATS = {
    "4k":    "bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=2160]+bestaudio/best[height<=2160]/best",
    "1080p": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]/best",
    "720p":  "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best[height<=720]/best",
    "480p":  "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best[height<=480]/best",
    "360p":  "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=360]+bestaudio/best[height<=360]/best",
    "audio": "bestaudio[ext=m4a]/bestaudio/best",
}

COOKIE_MAP = {
    "instagram": "instagram_cookies.txt", "tiktok": "tiktok_cookies.txt",
    "youtu":     "youtube_cookies.txt", "twitter": "twitter_cookies.txt",
    "x.com":     "twitter_cookies.txt", "facebook": "facebook_cookies.txt"
}

@dataclass
class DownloadResult:
    success: bool
    file_path: Optional[str] = None
    title: str = ""
    uploader: str = ""
    duration: int = 0
    thumbnail_url: Optional[str] = None
    filesize: int = 0
    is_audio: bool = False
    error: str = ""
    webpage_url: str = ""

class Downloader:
    def __init__(self, download_dir: str, cookies_dir: str):
        self.download_dir = Path(download_dir)
        self.cookies_dir  = Path(cookies_dir)
        self.download_dir.mkdir(parents=True, exist_ok=True)

    def _cookie_for(self, url: str) -> Optional[str]:
        u = url.lower()
        for key, fname in COOKIE_MAP.items():
            if key in u:
                p = self.cookies_dir / fname
                if p.exists() and p.stat().st_size > 0: return str(p)
        return None

    def _ydl_opts(self, url: str, quality: str, job_id: str) -> dict:
        fmt = QUALITY_FORMATS.get(quality, QUALITY_FORMATS["720p"])
        opts = {
            "format": fmt,
            "outtmpl": str(self.download_dir / f"{job_id}.%(ext)s"),
            "merge_output_format": None if quality == "audio" else "mp4",
            "noplaylist": True, "quiet": True, "no_warnings": True, "noprogress": True,
            "retries": 10, "fragment_retries": 10, "concurrent_fragment_downloads": 4,
            "socket_timeout": 30, "ignoreerrors": False, "nocheckcertificate": True,
            "prefer_ffmpeg": True, "ffmpeg_location": shutil.which("ffmpeg") or "ffmpeg",
            "extractor_args": {"youtube": {"player_client": ["android", "web", "ios"]}}
        }
        cf = self._cookie_for(url)
        if cf:
            opts["cookiefile"] = cf
            log.info("Using cookies: %s", cf)
        return opts

    def _extract_sync(self, url: str, opts: dict):
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=True)

    async def download(self, url: str, quality: str = "720p") -> DownloadResult:
        job_id = f"{int(time.time()*1000)}_{abs(hash(url))%10**8}"
        opts = self._ydl_opts(url, quality, job_id)
        loop = asyncio.get_running_loop()
        try:
            info = await loop.run_in_executor(None, self._extract_sync, url, opts)
        except Exception as e:
            log.warning("yt-dlp failed: %s | trying fallback", e)
            opts["format"] = "best"
            opts.pop("merge_output_format", None)
            try:
                info = await loop.run_in_executor(None, self._extract_sync, url, opts)
            except Exception as e2:
                return DownloadResult(success=False, error=str(e2)[:400])

        candidates = sorted(self.download_dir.glob(f"{job_id}.*"), key=lambda p: p.stat().st_size, reverse=True)
        if not candidates:
            return DownloadResult(success=False, error="Output file not found.")

        file_path = candidates[0]
        return DownloadResult(
            success=True, file_path=str(file_path), title=info.get("title", "video"),
            uploader=info.get("uploader") or "", duration=int(info.get("duration") or 0),
            filesize=file_path.stat().st_size, is_audio=(quality == "audio"), webpage_url=url
        )

    def purge_old(self, max_age_seconds: int = 600) -> int:
        now = time.time()
        n = 0
        for p in self.download_dir.glob("*"):
            try:
                if now - p.stat().st_mtime > max_age_seconds:
                    p.unlink(missing_ok=True); n += 1
            except Exception: pass
        return n
