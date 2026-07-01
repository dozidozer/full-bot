import asyncio, logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from src.services.downloader import Downloader

log = logging.getLogger(__name__)

class CleanupService:
    def __init__(self, downloader: Downloader):
        self.dl = downloader
        self.scheduler = AsyncIOScheduler()
        self.pending = set()

    def start(self):
        self.scheduler.add_job(self._periodic, "interval", minutes=15, id="purge")
        self.scheduler.start()

    def stop(self):
        try: self.scheduler.shutdown(wait=False)
        except: pass

    async def _periodic(self):
        n = self.dl.purge_old(max_age_seconds=900)
        if n: log.info("Purged %d stale files", n)

    def schedule_deletion(self, path: str, delay: int = 60):
        task = asyncio.create_task(self._delayed_delete(path, delay))
        self.pending.add(task)
        task.add_done_callback(self.pending.discard)

    async def _delayed_delete(self, path: str, delay: int):
        await asyncio.sleep(delay)
        try:
            from pathlib import Path
            p = Path(path)
            if p.exists(): p.unlink(missing_ok=True)
        except: pass
