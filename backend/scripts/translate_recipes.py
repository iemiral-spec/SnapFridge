"""Çevrilmemiş tüm tarifleri Türkçeye çevirir. Yarıda kesilirse tekrar çalıştırın, kaldığı yerden sürer.

Kullanım (backend/ klasöründe, .env içinde gerçek bir VISION_PROVIDER ile): python -m scripts.translate_recipes
"""
from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Recipe
from app.services.translation import translate_recipe
from app.services.vision import VisionError


def main() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        todo = db.scalars(select(Recipe).where(Recipe.source == "themealdb", ~Recipe.translation.has())).all()
        failed_in_a_row = 0
        for n, recipe in enumerate(todo, 1):
            try:
                translate_recipe(db, recipe)
                failed_in_a_row = 0
                print(f"{n}/{len(todo)} {recipe.display_title}")
            except VisionError as exc:
                failed_in_a_row += 1
                print(f"{n}/{len(todo)} {recipe.title}: {exc}")
                if failed_in_a_row == 3:  # büyük olasılıkla kota doldu
                    raise SystemExit("Üst üste 3 hata, duruldu. Daha sonra tekrar çalıştırın.")


if __name__ == "__main__":
    main()
