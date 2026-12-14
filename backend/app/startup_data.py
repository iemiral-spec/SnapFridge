"""Canlı sunucuda tarif tablosu boşsa tarifleri otomatik yükler (paylaşım/deploy için).

Önce TheMealDB'den 790 tarifi çekmeyi dener; olmazsa küçük örnek listeyi yükler.
Arka planda çalışır ki sunucu hemen açılsın.
"""
import logging
import threading

from sqlalchemy import func, select

from .database import SessionLocal
from .models import Recipe

log = logging.getLogger("snapfridge.startup")


def _load() -> None:
    with SessionLocal() as db:
        if db.scalar(select(func.count()).select_from(Recipe)):
            return
    try:
        from scripts import import_themealdb
        import_themealdb.main()
    except Exception:  # internet/servis sorunu: örnek tariflerle devam et
        log.exception("TheMealDB yüklenemedi, örnek tarifler yükleniyor")
        from scripts import seed_sample
        seed_sample.main()


def ensure_recipes_in_background() -> None:
    threading.Thread(target=_load, daemon=True).start()
