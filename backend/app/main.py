"""SnapFridge API giriş noktası. Çalıştırma: `uvicorn app.main:app --reload` (backend/ klasöründe)."""
import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from .config import settings
from .database import Base, SessionLocal, engine
from .routers import admin, auth, favorites, ingredients, recipes
from .services.recipes import seed_common_ingredients


@asynccontextmanager
async def lifespan(app: FastAPI):
    # İlk sürümde tablolar otomatik oluşturulur. Şema değişmeye başlayınca
    # Alembic migration'a geçilmesi önerilir (İdil / Ahmet İlker).
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_common_ingredients(db)
    if os.getenv("AUTO_LOAD_RECIPES") == "1":  # canlı sunucuda (Render) açık
        from .startup_data import ensure_recipes_in_background
        ensure_recipes_in_background()
    yield


app = FastAPI(title="SnapFridge API", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for r in (auth, ingredients, recipes, favorites, admin):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


# Tek servis yayını: frontend'in derlenmiş hali (Dockerfile -> backend/static) varsa
# aynı adresten sunulur, böylece arkadaşlar tek linkle açar.
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
if STATIC_DIR.is_dir():

    @app.get("/{full_path:path}", include_in_schema=False)
    def spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404)
        file = (STATIC_DIR / full_path).resolve()
        if full_path and file.is_file() and STATIC_DIR in file.parents:
            return FileResponse(file)
        return FileResponse(STATIC_DIR / "index.html")
