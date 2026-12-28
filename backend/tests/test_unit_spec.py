"""Extra unit tests written for the Test Specification (UNIT-21 ... UNIT-36).

Each test works on one function in isolation; no HTTP and no database.
The vision providers are already covered with fake clients in test_vision.py.
"""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings
from app.database import _normalize
from app.ingredients_list import COMMON_INGREDIENTS, canonical, normalize
from app.security import ALGORITHM, create_access_token, hash_password, verify_password
from app.services import vision
from app.services.matching import RecipeLike, match_recipes
from app.services.vision import MockVisionProvider, VisionError, get_provider, parse_response


# --- ingredients_list (CMP-04) ---------------------------------------------

def test_unit21_normalize_trims_lowercases_and_collapses_spaces():
    assert normalize("  Green   ONION ") == "green onion"


def test_unit22_canonical_uses_alias_table():
    assert canonical("Cherry Tomatoes") == "tomato"
    assert canonical("spring onions") == "green onion"


def test_unit23_canonical_simple_plural_only_for_known_names():
    assert canonical("carrots") == "carrot"
    assert canonical("potatoes") == "potato"
    assert canonical("hummus") == "hummus"  # not a known name + "s": unchanged


def test_unit24_common_list_is_canonical_and_unique():
    assert len(COMMON_INGREDIENTS) == len(set(COMMON_INGREDIENTS))
    assert all(canonical(n) == n for n in COMMON_INGREDIENTS)


# --- matching (CMP-05) ------------------------------------------------------

def test_unit25_matching_respects_limit():
    recipes = [RecipeLike(i, f"R{i:02d}", ["egg", f"x{i}"]) for i in range(60)]
    assert len(match_recipes(["egg"], recipes, limit=40)) == 40


def test_unit26_matching_skips_recipe_with_only_pantry_staples():
    recipes = [RecipeLike(1, "Salt water", ["salt", "water"]), RecipeLike(2, "Boiled egg", ["egg", "water"])]
    assert [r.title for r in match_recipes(["egg", "salt"], recipes)] == ["Boiled egg"]


def test_unit27_matching_ignores_blank_user_items_and_duplicate_recipe_items():
    recipes = [RecipeLike(1, "Egg", ["egg", "Eggs", "milk"])]
    res = match_recipes(["", "   ", "egg"], recipes)
    assert res[0].matched == ["egg"] and res[0].missing == ["milk"] and res[0].score == 0.5


def test_unit28_matching_tie_broken_by_title():
    recipes = [RecipeLike(1, "B dish", ["egg"]), RecipeLike(2, "A dish", ["egg"])]
    assert [r.title for r in match_recipes(["egg"], recipes)] == ["A dish", "B dish"]


# --- security (CMP-03) ------------------------------------------------------

def test_unit29_password_is_stored_as_bcrypt_hash():
    h = hash_password("secret123")
    assert h != "secret123" and h.startswith("$2")
    assert verify_password("secret123", h) and not verify_password("secret124", h)


def test_unit30_token_has_user_id_and_24h_expiry():
    token = create_access_token(7)
    payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    assert payload["sub"] == "7"
    left = datetime.fromtimestamp(payload["exp"], timezone.utc) - datetime.now(timezone.utc)
    assert timedelta(hours=23, minutes=59) < left <= timedelta(hours=24)


# --- vision parsing and provider choice (CMP-04) ----------------------------

def test_unit31_parse_ignores_non_list_and_non_string_items():
    out = parse_response('{"sure": "egg", "unsure": [1, null, "Milk"]}', ["egg", "milk"])
    assert out == {"sure": [], "unsure": ["milk"]}


def test_unit32_parse_removes_item_in_both_groups_from_unsure():
    out = parse_response('{"sure": ["egg"], "unsure": ["egg", "milk"]}', ["egg", "milk"])
    assert out == {"sure": ["egg"], "unsure": ["milk"]}


def test_unit33_mock_provider_is_marked_demo():
    p = MockVisionProvider()
    out = p.recognize(b"anything", "image/png")
    assert p.is_demo is True and out["sure"] and set(out["sure"]).isdisjoint(out["unsure"])


def test_unit34_get_provider_unknown_name_raises(monkeypatch):
    monkeypatch.setattr(vision.settings, "vision_provider", "unknown-ai")
    with pytest.raises(VisionError):
        get_provider()


def test_unit35_get_provider_gemini_without_key_raises(monkeypatch):
    monkeypatch.setattr(vision.settings, "vision_provider", "gemini")
    monkeypatch.setattr(vision.settings, "gemini_api_key", "")
    with pytest.raises(VisionError):
        get_provider()


# --- database URL (CMP-08) --------------------------------------------------

def test_unit36_render_database_url_is_converted_for_psycopg():
    assert _normalize("postgres://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert _normalize("postgresql://u:p@h/db") == "postgresql+psycopg://u:p@h/db"
    assert _normalize("sqlite:///./x.db") == "sqlite:///./x.db"
