"""Tarif eşleştirme ve detay. Sahibi: İdil (WBS-4.1)."""
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Ingredient, Recipe, RecipeIngredient, RecipeTranslation, User
from ..schemas import MatchIn, RecipeDetail, RecipeMatch
from ..security import get_current_user
from ..services.matching import RecipeLike, match_recipes
from ..services.quota import count_ai_call
from ..services.recipes import to_detail
from ..services.translation import translate_recipe
from ..services.vision import VisionError

router = APIRouter(prefix="/api/recipes", tags=["recipes"])


@router.post("/match", response_model=list[RecipeMatch])
def match(body: MatchIn, db: Session = Depends(get_db)):
    # ORM nesnesi kurmadan sadece gereken sütunlar okunur (tüm tarifleri nesne olarak yüklemek yavaştı).
    # shortcut: her istekte bütün tarifler okunur, birkaç bin tarifi geçince SQL'de ön filtre gerekir.
    names = defaultdict(list)
    for recipe_id, name in db.execute(
        select(RecipeIngredient.recipe_id, Ingredient.name).join(Ingredient).order_by(RecipeIngredient.id)
    ):
        names[recipe_id].append(name)
    rows = db.execute(
        select(Recipe.id, func.coalesce(RecipeTranslation.title, Recipe.title), Recipe.image_url)
        .outerjoin(RecipeTranslation, RecipeTranslation.recipe_id == Recipe.id)
    )
    candidates = [RecipeLike(rid, title, names[rid], image_url) for rid, title, image_url in rows]
    return [RecipeMatch(**m.__dict__) for m in match_recipes(body.ingredients, candidates, limit=40)]


@router.get("/{recipe_id}", response_model=RecipeDetail)
def detail(recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(404, "Tarif bulunamadı.")
    return to_detail(recipe)


@router.post("/{recipe_id}/translate", response_model=RecipeDetail)
def translate(recipe_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Tarifi Türkçeye çevirir ve kaydeder; sonraki herkes kayıtlı çeviriyi görür."""
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(404, "Tarif bulunamadı.")
    if recipe.translation is None:
        count_ai_call(db, user)
        try:
            translate_recipe(db, recipe)
        except VisionError as exc:
            raise HTTPException(502, f"Tarif çevrilemedi. {exc}")
    return to_detail(recipe)
