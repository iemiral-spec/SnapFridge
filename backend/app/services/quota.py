"""Kullanıcı başına günlük yapay zekâ çağrısı sınırı."""
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import settings
from ..models import AiCall, User


def count_ai_call(db: Session, user: User) -> None:
    """Sınır dolduysa 429 verir; dolmadıysa çağrıyı kaydeder (çağrıdan önce, başarısız olanlar da sayılır)."""
    since = datetime.now(timezone.utc) - timedelta(days=1)
    used = db.scalar(select(func.count()).select_from(AiCall).where(AiCall.user_id == user.id, AiCall.created_at > since))
    if used >= settings.daily_ai_limit:
        raise HTTPException(429, "Günlük yapay zekâ sınırına ulaştınız. Malzemeleri listeden elle seçebilirsiniz.")
    db.add(AiCall(user_id=user.id))
    db.commit()
