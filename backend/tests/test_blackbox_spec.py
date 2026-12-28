"""Black-box tests from the equivalence classes of the Test Specification (BB-01 ... BB-30).

The tests only use the public HTTP API (as a browser would) and know nothing about
the code inside. Each test uses one value per class; when one input is invalid,
the other inputs stay valid. IDs: EC-xx = equivalence class in Section 2.3.1.
"""
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.config import settings
from app.database import SessionLocal
from app.models import User

PNG = b"\x89PNG\r\n\x1a\n"
MB10 = 10 * 1024 * 1024


def _id(value):
    """Show only the BB-xx ID in the pytest output."""
    return value if isinstance(value, str) and value.startswith("BB-") else "-"


def _reg(client, email, password="secret123"):
    return client.post("/api/auth/register", json={"email": email, "password": password})


def _login(client, email, password="secret123"):
    return client.post("/api/auth/login", data={"username": email, "password": password})


# --- UC-01 Register: e-mail (EC-01..EC-05), password (EC-06..EC-09) ----------

@pytest.mark.parametrize(
    "bb_id,email,password,expected",
    [
        ("BB-01", "new.user@test.com", "secret123", 201),   # EC-01 valid new e-mail, EC-07 valid password
        ("BB-02", "no-at-sign.test.com", "secret123", 422),  # EC-02 wrong format
        ("BB-03", "", "secret123", 422),                     # EC-03 missing
        ("BB-04", "a" * 250 + "@t.com", "secret123", 422),  # EC-04 longer than 255
        ("BB-05", "edge@test.com", "12345", 422),            # EC-06 5 chars (boundary - 1)
        ("BB-06", "edge6@test.com", "123456", 201),          # EC-07 6 chars (boundary)
        ("BB-07", "edge128@test.com", "p" * 128, 201),      # EC-07 128 chars (upper boundary)
        ("BB-08", "edge129@test.com", "p" * 129, 422),      # EC-08 129 chars
        ("BB-09", "nopass@test.com", "", 422),               # EC-09 missing password
    ], ids=_id)
def test_register_classes(client, bb_id, email, password, expected):
    assert _reg(client, email, password).status_code == expected, bb_id


def test_bb10_register_used_email_any_case_is_409(client):
    assert _reg(client, "dup@test.com").status_code == 201
    r = _reg(client, "DUP@Test.com")  # EC-05 already registered (case-insensitive)
    assert r.status_code == 409 and "kayıtlı" in r.json()["detail"]


def test_bb11_register_logs_in_and_stores_no_plain_password(client):
    _reg(client, "hash@test.com", "secret123")
    with SessionLocal() as db:
        u = db.query(User).filter(User.email == "hash@test.com").one()
        assert u.password_hash != "secret123" and u.password_hash.startswith("$2") and u.is_admin is False


# --- UC-02 Log in (EC-10..EC-12) and token (EC-13..EC-17) --------------------

def test_bb12_login_correct_credentials_any_case(client):
    _reg(client, "login@test.com")
    r = _login(client, "Login@Test.com")  # EC-10
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"


def test_bb13_login_wrong_password_and_unknown_email_same_message(client):
    _reg(client, "login2@test.com")
    wrong = _login(client, "login2@test.com", "wrongpass")  # EC-11
    unknown = _login(client, "nobody@test.com")             # EC-12
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json()["detail"] == unknown.json()["detail"]  # does not say which one is wrong


@pytest.mark.parametrize("bb_id,header", [
    ("BB-14", None),                                # EC-14 no token
    ("BB-15", "Bearer not-a-jwt"),                  # EC-15 malformed
], ids=_id)
def test_protected_endpoint_without_valid_token(client, bb_id, header):
    headers = {"Authorization": header} if header else {}
    assert client.get("/api/auth/me", headers=headers).status_code == 401, bb_id


def test_bb16_expired_token_is_refused(client, user_headers):
    expired = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
                         settings.jwt_secret, algorithm="HS256")
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_bb17_token_signed_with_other_secret_is_refused(client, user_headers):
    forged = jwt.encode({"sub": "1", "exp": datetime.now(timezone.utc) + timedelta(hours=1)},
                        "attacker-secret", algorithm="HS256")
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


# --- UC-03 Analyse photo: type (EC-18..EC-19), size (EC-20..EC-23) ------------

@pytest.mark.parametrize("bb_id,name,data,ctype,expected", [
    ("BB-18", "a.jpg", b"\xff\xd8\xff", "image/jpeg", 200),  # EC-18 JPEG
    ("BB-19", "a.pdf", b"%PDF-1.4", "application/pdf", 415),  # EC-19 other type
    ("BB-20", "a.png", b"", "image/png", 400),                # EC-20 empty (0 bytes)
    ("BB-21", "a.png", b"\x89", "image/png", 200),            # EC-21 1 byte (lower boundary)
    ("BB-22", "a.png", PNG + b"0" * (MB10 - len(PNG)), "image/png", 200),  # EC-21 exactly 10 MB
], ids=_id)
def test_photo_classes(client, user_headers, bb_id, name, data, ctype, expected):
    r = client.post("/api/recognize", headers=user_headers, files={"photo": (name, data, ctype)})
    assert r.status_code == expected, bb_id


def test_bb23_vision_failure_gives_502_with_manual_hint(client, user_headers, monkeypatch):
    from app.routers import ingredients
    from app.services.vision import VisionError

    class Broken:
        is_demo = False

        def recognize(self, *_):
            raise VisionError("Yapay zekâ zamanında cevap vermedi.")

    monkeypatch.setattr(ingredients, "get_provider", lambda: Broken())
    r = client.post("/api/recognize", headers=user_headers, files={"photo": ("a.png", PNG, "image/png")})
    assert r.status_code == 502 and "elle" in r.json()["detail"]


# --- UC-04 search (EC-24..EC-27) ------------------------------------------------

@pytest.mark.parametrize("bb_id,q,expected", [
    ("BB-24", "t", 200),         # EC-24 1 char (lower boundary)
    ("BB-25", "", 422),          # EC-25 empty
    ("BB-26", "x" * 51, 422),    # EC-26 51 chars
], ids=_id)
def test_search_classes(client, bb_id, q, expected):
    r = client.get("/api/ingredients/search", params={"q": q})
    assert r.status_code == expected, bb_id
    if expected == 200:
        assert len(r.json()) <= 20


def test_bb27_search_with_no_match_and_sql_text_returns_empty_list(client):
    for q in ("zzzz", "' OR 1=1 --"):  # EC-27 no matching name
        r = client.get("/api/ingredients/search", params={"q": q})
        assert r.status_code == 200 and r.json() == []


# --- UC-05 match (EC-28..EC-31) -------------------------------------------------

def test_bb28_match_list_size_boundaries(client, sample_recipes):
    assert client.post("/api/recipes/match", json={"ingredients": []}).status_code == 422             # EC-28
    assert client.post("/api/recipes/match", json={"ingredients": ["egg"]}).status_code == 200        # EC-29 (1)
    assert client.post("/api/recipes/match", json={"ingredients": ["egg"] * 100}).status_code == 200  # EC-29 (100)
    assert client.post("/api/recipes/match", json={"ingredients": ["egg"] * 101}).status_code == 422  # EC-30


def test_bb29_match_with_unknown_ingredient_returns_empty(client, sample_recipes):
    r = client.post("/api/recipes/match", json={"ingredients": ["dragon fruit"]})  # EC-31
    assert r.status_code == 200 and r.json() == []


# --- UC-06 recipe id (EC-32..EC-34) ---------------------------------------------

def test_bb30_recipe_id_classes(client, sample_recipes):
    assert client.get(f"/api/recipes/{sample_recipes[0]}").status_code == 200  # EC-32
    assert client.get("/api/recipes/999999").status_code == 404               # EC-33
    assert client.get("/api/recipes/abc").status_code == 422                  # EC-34


# --- UC-07 favorites (EC-35..EC-37) ---------------------------------------------

def test_bb31_favorite_unknown_recipe_is_404_and_needs_login(client, user_headers):
    assert client.put("/api/favorites/999999", headers=user_headers).status_code == 404  # EC-36
    assert client.put("/api/favorites/1").status_code == 401                            # EC-37
    assert client.get("/api/favorites").status_code == 401


def test_bb32_favorites_newest_first_and_remove_not_saved_is_ok(client, sample_recipes, user_headers):
    a, b = sample_recipes[0], sample_recipes[1]
    client.put(f"/api/favorites/{a}", headers=user_headers)
    client.put(f"/api/favorites/{b}", headers=user_headers)
    ids = [f["id"] for f in client.get("/api/favorites", headers=user_headers).json()]
    assert ids == [b, a]
    assert client.delete(f"/api/favorites/{sample_recipes[2]}", headers=user_headers).status_code == 204


# --- UC-08 admin recipe data (EC-38..EC-43) ------------------------------------

@pytest.mark.parametrize("bb_id,body,expected", [
    ("BB-33", {"title": "T", "ingredients": [{"name": "egg"}]}, 201),          # EC-38 title 1 char, 1 ingredient
    ("BB-34", {"title": "", "ingredients": [{"name": "egg"}]}, 422),           # EC-39 empty title
    ("BB-35", {"title": "x" * 256, "ingredients": [{"name": "egg"}]}, 422),    # EC-40 title 256 chars
    ("BB-36", {"title": "No ingredients", "ingredients": []}, 422),           # EC-41 no ingredient
], ids=_id)
def test_admin_recipe_classes(client, admin_headers, bb_id, body, expected):
    assert client.post("/api/admin/recipes", json=body, headers=admin_headers).status_code == expected, bb_id


def test_bb37_admin_without_token_401_and_unknown_recipe_404(client, admin_headers):
    body = {"title": "Toast", "ingredients": [{"name": "bread"}]}
    assert client.post("/api/admin/recipes", json=body).status_code == 401              # EC-43
    assert client.put("/api/admin/recipes/999999", json=body, headers=admin_headers).status_code == 404
    assert client.delete("/api/admin/recipes/999999", headers=admin_headers).status_code == 404


def test_bb38_new_admin_recipe_appears_in_matching(client, admin_headers):
    body = {"title": "Leek Pie", "ingredients": [{"name": "leek"}, {"name": "flour"}]}
    rid = client.post("/api/admin/recipes", json=body, headers=admin_headers).json()["id"]
    res = client.post("/api/recipes/match", json={"ingredients": ["leek"]}).json()
    assert [r["id"] for r in res] == [rid]


def test_bb39_deleted_recipe_disappears_from_favorites(client, admin_headers, user_headers):
    """FR-24: after an admin deletes a recipe, no favorite points to it."""
    body = {"title": "Soon gone", "ingredients": [{"name": "egg"}]}
    rid = client.post("/api/admin/recipes", json=body, headers=admin_headers).json()["id"]
    assert client.put(f"/api/favorites/{rid}", headers=user_headers).status_code == 204
    assert client.delete(f"/api/admin/recipes/{rid}", headers=admin_headers).status_code == 204
    r = client.get("/api/favorites", headers=user_headers)
    assert r.status_code == 200 and r.json() == []
