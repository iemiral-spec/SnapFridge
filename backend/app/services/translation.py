"""Tarifleri Türkçeye çevirir (veri seti İngilizce). Fotoğraf tanımayla aynı sağlayıcıyı kullanır."""
import json

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models import Recipe, RecipeTranslation
from .vision import VisionError, get_provider

SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "instructions": {"type": "string"},
        "measures": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "instructions", "measures"],
    "additionalProperties": False,
}


def translate_recipe(db: Session, recipe: Recipe) -> None:
    source = {
        "title": recipe.title,
        "instructions": recipe.instructions,
        "measures": [ri.measure for ri in recipe.ingredients],
    }
    prompt = (
        "Translate this recipe into natural Turkish, as in a Turkish cookbook. Keep well-known dish names if they "
        "have no Turkish name. Put every cooking step on its own line in \"instructions\", without step numbers. "
        "Keep all amounts, times and temperatures; convert Fahrenheit to Celsius. \"measures\" must have exactly "
        f"{len(source['measures'])} items in the same order; keep empty items empty.\n"
        + json.dumps(source, ensure_ascii=False)
    )
    # Uzun tarif metni, fotoğraf tanımadan daha uzun sürebilir.
    answer = get_provider(timeout=60).ask(prompt, SCHEMA)
    try:
        data = json.loads(answer)
        title, instructions, measures = data["title"].strip(), data["instructions"].strip(), data["measures"]
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise VisionError("Yapay zekâ cevabı okunamadı.") from exc
    if not title or (recipe.instructions and not instructions) or len(measures) != len(source["measures"]):
        raise VisionError("Yapay zekâ eksik cevap verdi.")
    recipe.translation = RecipeTranslation(title=title[:255], instructions=instructions, measures=measures)
    try:
        db.commit()
    except IntegrityError:  # aynı tarifi aynı anda başkası çevirdi: onunki kullanılır
        db.rollback()
        db.refresh(recipe)
