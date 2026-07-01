import json
import logging
from pathlib import Path
from typing import Dict
from config import LOCALES_DIR

log = logging.getLogger(__name__)

class I18n:
    def __init__(self):
        self.strings: Dict[str, dict] = {}

    async def load(self) -> None:
        for f in LOCALES_DIR.glob("*.json"):
            lang = f.stem
            self.strings[lang] = json.loads(f.read_text(encoding="utf-8"))
            log.info("Loaded locale: %s", lang)

    def t(self, lang: str, key: str, **kw) -> str:
        text = self.strings.get(lang, {}).get(key) or self.strings.get("en", {}).get(key) or key
        try:
            return text.format(**kw)
        except Exception:
            return text
