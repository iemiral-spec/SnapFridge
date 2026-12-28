"""Tarif kayıt yardımcıları (içe aktarma, admin ve API ortak kullanır). Sahibi: İdil."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..ingredients_list import COMMON_INGREDIENTS, canonical, normalize
from ..models import Ingredient, Recipe, RecipeIngredient
from ..schemas import RecipeDetail, RecipeIngredientOut, RecipeIn


def get_or_create_ingredient(db: Session, name: str) -> Ingredient:
    name = canonical(name)
    ing = db.scalar(select(Ingredient).where(Ingredient.name == name))
    if ing is None:
        ing = Ingredient(name=name, is_common=name in COMMON_INGREDIENTS)
        db.add(ing)
        db.flush()
    return ing


def seed_common_ingredients(db: Session) -> None:
    for name in COMMON_INGREDIENTS:
        get_or_create_ingredient(db, name)
    db.commit()


def apply_recipe_data(db: Session, recipe: Recipe, data: RecipeIn) -> Recipe:
    recipe.title = data.title
    recipe.instructions = data.instructions
    recipe.image_url = data.image_url
    recipe.ingredients.clear()
    recipe.translation = None  # metin değişti, eski çeviri geçersiz
    db.flush()
    seen: dict[int, RecipeIngredient] = {}
    for item in data.ingredients:
        ing = get_or_create_ingredient(db, item.name)
        label = normalize(item.label or item.name)
        if ing.id in seen:  # "egg yolks" + "egg white" -> tek "egg" satırı, iki ölçü de görünür
            row = seen[ing.id]
            row.label = f"{row.label or ing.name} + {label}"[:100]
            row.measure = " + ".join(m for m in (row.measure, item.measure) if m)[:100]
            continue
        row = RecipeIngredient(ingredient=ing, measure=item.measure, label=label if label != ing.name else "")
        seen[ing.id] = row
        recipe.ingredients.append(row)
    return recipe


def to_detail(recipe: Recipe) -> RecipeDetail:
    tr = recipe.translation
    measures = tr.measures if tr else [ri.measure for ri in recipe.ingredients]
    return RecipeDetail(
        id=recipe.id,
        title=recipe.display_title,
        image_url=recipe.image_url,
        instructions=tr.instructions if tr else recipe.instructions,
        source=recipe.source,
        ingredients=[
            RecipeIngredientOut.model_construct(name=canonical(ri.ingredient.name), measure=m, label=ri.label)
            for ri, m in zip(recipe.ingredients, measures)
        ],
        can_translate=tr is None and recipe.source == "themealdb" and settings.vision_provider.lower() != "mock",
    )
