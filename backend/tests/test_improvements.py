"""Sunucu kilitlenmesi, günlük sınır, dosya içeriği kontrolü, çeviri ve admin listesi testleri."""
import json
import threading
import time

import pytest

from app.config import settings
from app.database import SessionLocal
from app.models import Recipe
from app.routers import ingredients
from app.schemas import RecipeIn
from app.services import translation
from app.services.recipes import apply_recipe_data
from app.services.vision import VisionError, VisionProvider

PNG = ("a.png", b"\x89PNG\r\n\x1a\n", "image/png")


def _photo(client, headers, photo=PNG):
    return client.post("/api/recognize", headers=headers, files={"photo": photo})


def test_slow_photo_analysis_does_not_block_other_requests(client, user_headers, monkeypatch):
    started, release = threading.Event(), threading.Event()

    class Slow:
        is_demo = True

        def recognize(self, *_):
            started.set()
            release.wait(5)
            return {"sure": [], "unsure": []}

    monkeypatch.setattr(ingredients, "get_provider", lambda: Slow())
    t = threading.Thread(target=_photo, args=(client, user_headers))
    t.start()
    try:
        assert started.wait(5)
        t0 = time.perf_counter()
        assert client.get("/api/health").status_code == 200
        assert time.perf_counter() - t0 < 2
    finally:
        release.set()
        t.join()


def test_file_with_fake_image_type_is_refused(client, user_headers):
    assert _photo(client, user_headers, ("a.jpg", b"not an image", "image/jpeg")).status_code == 415
    assert _photo(client, user_headers, ("a.jpg", PNG[1], "image/jpeg")).status_code == 415


def test_daily_ai_limit_is_per_user(client, user_headers, other_headers, monkeypatch):
    monkeypatch.setattr(settings, "daily_ai_limit", 2)
    assert [_photo(client, user_headers).status_code for _ in range(3)] == [200, 200, 429]
    assert _photo(client, other_headers).status_code == 200


def test_search_treats_percent_as_text(client):
    assert client.get("/api/ingredients/search", params={"q": "%"}).json() == []


def test_two_spellings_of_one_ingredient_keep_both_measures(client, admin_headers):
    body = {"title": "Custard", "ingredients": [{"name": "egg yolks", "measure": "4"}, {"name": "eggs", "measure": "1"}]}
    created = client.post("/api/admin/recipes", headers=admin_headers, json=body).json()
    assert created["ingredients"] == [{"name": "egg", "measure": "4 + 1", "label": "egg yolks + eggs"}]


def test_admin_list_search_and_access(client, sample_recipes, admin_headers, user_headers):
    assert client.get("/api/admin/recipes", headers=user_headers).status_code == 403
    assert [r["title"] for r in client.get("/api/admin/recipes", headers=admin_headers).json()] == [
        "Lentil Soup", "Omelette", "Menemen"]
    found = client.get("/api/admin/recipes", params={"q": "OMEL"}, headers=admin_headers).json()
    assert [r["title"] for r in found] == ["Omelette"]


class _Translator(VisionProvider):
    calls = 0
    answer = {"title": "Sütlü Yumurta", "instructions": "Çırp.\nPişir.", "measures": ["2 adet", "1 bardak"]}

    def ask(self, prompt, schema, image=None, content_type=""):
        _Translator.calls += 1
        return json.dumps(self.answer)


@pytest.fixture()
def english_recipe(client, monkeypatch):
    monkeypatch.setattr(settings, "vision_provider", "gemini")
    monkeypatch.setattr(translation, "get_provider", lambda timeout: _Translator())
    _Translator.calls = 0
    with SessionLocal() as db:
        r = Recipe(source="themealdb", source_id="1")
        db.add(r)
        apply_recipe_data(db, r, RecipeIn(title="Milky Egg", instructions="Whisk.\nCook.", ingredients=[
            {"name": "egg", "measure": "2"}, {"name": "milk", "measure": "1 cup"}]))
        db.commit()
        return r.id


def test_translation_is_saved_and_used_everywhere(client, english_recipe, user_headers, admin_headers):
    url = f"/api/recipes/{english_recipe}"
    assert client.get(url).json()["can_translate"] is True
    assert client.post(f"{url}/translate").status_code == 401
    for _ in range(2):  # ikinci istek kayıtlı çeviriyi kullanır
        assert client.post(f"{url}/translate", headers=user_headers).json()["title"] == "Sütlü Yumurta"
    assert _Translator.calls == 1
    detail = client.get(url).json()
    assert detail["instructions"] == "Çırp.\nPişir." and detail["can_translate"] is False
    assert [i["measure"] for i in detail["ingredients"]] == ["2 adet", "1 bardak"]
    assert client.post("/api/recipes/match", json={"ingredients": ["egg"]}).json()[0]["title"] == "Sütlü Yumurta"
    client.put(f"/api/favorites/{english_recipe}", headers=user_headers)
    assert client.get("/api/favorites", headers=user_headers).json()[0]["title"] == "Sütlü Yumurta"
    # admin düzenleyince eski çeviri kalkar, silince her şey silinir
    body = {"title": "Yeni", "ingredients": [{"name": "egg"}]}
    assert client.put(f"/api/admin/recipes/{english_recipe}", json=body, headers=admin_headers).json()["title"] == "Yeni"
    assert client.get(url).json()["title"] == "Yeni"


def test_translated_recipe_can_be_deleted(client, english_recipe, user_headers, admin_headers):
    client.post(f"/api/recipes/{english_recipe}/translate", headers=user_headers)
    assert client.delete(f"/api/admin/recipes/{english_recipe}", headers=admin_headers).status_code == 204


def test_incomplete_translation_is_not_saved(client, english_recipe, user_headers, monkeypatch):
    monkeypatch.setattr(_Translator, "answer", {"title": "X", "instructions": "Y", "measures": ["tek"]})
    r = client.post(f"/api/recipes/{english_recipe}/translate", headers=user_headers)
    assert r.status_code == 502 and "çevrilemedi" in r.json()["detail"]
    assert client.get(f"/api/recipes/{english_recipe}").json()["title"] == "Milky Egg"


def test_base_provider_ask_raises():
    with pytest.raises(VisionError):
        VisionProvider().ask("x", {})
