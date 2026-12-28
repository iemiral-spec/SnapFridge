"""System tests (ST-01 ... ST-16) through the real web interface with headless Chrome.

Server under test: local build of deploy/arkadaslar + test branch, React build served by FastAPI,
PostgreSQL 16, 8 sample recipes, VISION_PROVIDER=mock (port 8001) and a broken provider (port 8002).
Writes results to results.json and screenshots to shots/.
"""
import json
import sys
import time
import traceback
from pathlib import Path

import httpx
from playwright.sync_api import expect, sync_playwright

BASE, BROKEN = "http://localhost:8001", "http://localhost:8002"
OUT = Path(sys.argv[1])
SHOTS = OUT / "shots"
SHOTS.mkdir(parents=True, exist_ok=True)
PHOTO = sys.argv[2]
EMAIL = f"st{int(time.time())}@test.com"
PW = "secret123"
results = []


def run(test_id, title, fn, page):
    t0 = time.time()
    try:
        actual = fn(page)
        status = "Passed"
    except AssertionError as e:
        actual, status = f"Assertion failed: {e}", "Failed"
    except Exception as e:  # noqa: BLE001
        actual, status = f"{type(e).__name__}: {str(e).splitlines()[0][:200]}", "Failed"
        traceback.print_exc()
    shot = SHOTS / f"{test_id}.png"
    try:
        page.screenshot(path=str(shot), full_page=False)
    except Exception:  # noqa: BLE001
        shot = None
    results.append({"id": test_id, "title": title, "status": status, "actual": actual,
                    "seconds": round(time.time() - t0, 2), "screenshot": shot.name if shot else ""})
    print(test_id, status, actual)


def tag(page, label):
    return page.get_by_role("button", name=label, exact=True)


def st01(p):
    p.goto(BASE + "/login")
    p.get_by_role("button", name="Hesabın yok mu? Kayıt ol").click()
    p.get_by_placeholder("E-posta").fill(EMAIL)
    p.get_by_placeholder("Şifre (en az 6)").fill(PW)
    p.get_by_role("button", name="Kayıt ol", exact=True).click()
    expect(p.get_by_role("heading", name="Buzdolabında ne var?")).to_be_visible()
    return "Account created; user logged in automatically and the photo/ingredient page (UI-03) opened."


def st02(p):
    p.get_by_role("button", name="Çıkış").click()
    expect(p).to_have_url(BASE + "/login")
    p.goto(BASE + "/favorites")
    expect(p).to_have_url(BASE + "/login")
    p.get_by_placeholder("E-posta").fill(EMAIL)
    p.get_by_placeholder("Şifre (en az 6)").fill(PW)
    p.get_by_role("button", name="Giriş", exact=True).click()
    expect(p.get_by_role("heading", name="Buzdolabında ne var?")).to_be_visible()
    return "After logout /favorites redirected to /login; logging in again opened UI-03."


def st03(p):
    ctx = p.context.browser.new_context()
    q = ctx.new_page()
    q.goto(BASE + "/login")
    q.get_by_placeholder("E-posta").fill(EMAIL)
    q.get_by_placeholder("Şifre (en az 6)").fill("wrongpass")
    q.get_by_role("button", name="Giriş", exact=True).click()
    expect(q.get_by_text("E-posta veya şifre hatalı.")).to_be_visible()
    q.screenshot(path=str(SHOTS / "ST-03.png"))
    ctx.close()
    return "Message 'E-posta veya şifre hatalı.' shown; user stayed on the login page."


def st04(p):
    p.goto(BASE + "/")
    p.locator("input[type=file]").set_input_files(PHOTO)
    expect(p.get_by_text("Demo modu:")).to_be_visible()
    for name in ("✓ yumurta", "✓ süt", "✓ domates"):
        expect(tag(p, name).first).to_be_visible()
    expect(p.get_by_text("Emin değiliz, var mı?")).to_be_visible()
    expect(p.get_by_role("heading", name="Emin değiliz, var mı? (dokunup ekleyin)").locator("xpath=..").get_by_role("button", name="peynir", exact=True)).to_be_visible()
    return "Demo notice shown; 'sure' items egg, milk, tomato pre-selected; 'not sure' item cheese in a separate section, not selected."


def st05(p):
    tag(p, "✓ süt").first.click()
    expect(p.get_by_text("Seçili malzemeler (2)")).to_be_visible()
    p.get_by_placeholder("ör. pancar, tahini, kekik…").fill("mercimek")
    tag(p, "mercimek").first.click()
    expect(p.get_by_text("Seçili malzemeler (3)")).to_be_visible()
    return "Removing milk gave 2 selected; searching 'mercimek' and tapping the result gave 3 selected (egg, tomato, lentils)."


def st06(p):
    p.get_by_role("button", name="3 malzemeyle tarif bul").click()
    expect(p.get_by_role("heading", name="Önerilen tarifler")).to_be_visible()
    first = p.locator("a[href^='/recipes/']").first
    expect(first).to_contain_text("Menemen")
    expect(first).to_contain_text("Eksik:")
    n = p.locator("a[href^='/recipes/']").count()
    return f"{n} recipes listed; first is Menemen with matched (✓) and missing ('Eksik:') ingredients."


def st07(p):
    p.locator("a[href^='/recipes/']").first.click()
    expect(p.get_by_role("heading", name="Menemen")).to_be_visible()
    expect(p.get_by_role("heading", name="Malzemeler")).to_be_visible()
    expect(p.get_by_role("heading", name="Yapılışı")).to_be_visible()
    items = p.locator("ul li").count()
    return f"Detail page shows title, {items} ingredients with measures and numbered instructions."


def st08(p):
    p.get_by_role("button", name="☆ Favorile").click()
    expect(p.get_by_role("button", name="★ Favoride")).to_be_visible()
    url = p.url
    p.get_by_role("link", name="Favoriler").click()
    expect(p.get_by_role("link", name="Menemen")).to_be_visible()
    p.goto(url)
    p.get_by_role("button", name="★ Favoride").click()
    expect(p.get_by_role("button", name="☆ Favorile")).to_be_visible()
    p.get_by_role("link", name="Favoriler").click()
    expect(p.get_by_text("Henüz favori tarifiniz yok.")).to_be_visible()
    return "Favorite added on UI-08 and listed on UI-09; removed with the ★ button; list shows the empty-state text."


def st09(p):
    rid = p.evaluate("fetch('/api/recipes/match',{method:'POST',headers:{'Content-Type':'application/json'},"
                     "body:JSON.stringify({ingredients:['egg']})}).then(r=>r.json()).then(d=>d[0].id)")
    p.evaluate(f"fetch('/api/favorites/{rid}',{{method:'PUT',headers:{{Authorization:'Bearer '+localStorage.getItem('token')}}}})")
    p.goto(BASE + "/favorites")
    expect(p.get_by_role("heading", name="Favorilerim")).to_be_visible()
    main = p.locator("main")
    n = sum(main.get_by_role("button", name=t, exact=True).count() for t in ("Kaldır", "Sil", "Favorilerden çıkar"))
    n += main.get_by_role("button").filter(has_text="Kaldır").count()
    assert n > 0, "no remove button on the Favorites page (gap G-02)"
    return "Remove button found."


def st10(p):
    p.evaluate("sessionStorage.setItem('snapfridge:selected', JSON.stringify(['shrimp']))")
    p.goto(BASE + "/results")
    expect(p.get_by_text("Bu malzemelerle eşleşen tarif bulamadık.")).to_be_visible()
    expect(p.get_by_role("link", name="Malzeme ekleyin")).to_be_visible()
    return "'No recipe found' message with a link back to the ingredient page."


def st11(p):
    p.goto(BASE + "/recipes/999999")
    expect(p.get_by_text("Tarif bulunamadı.")).to_be_visible()
    return "Unknown recipe ID shows 'Tarif bulunamadı.'"


def st12(p):
    token = p.evaluate("localStorage.getItem('token')")
    ctx = p.context.browser.new_context()
    q = ctx.new_page()
    q.goto(BROKEN + "/login")
    q.evaluate(f"localStorage.setItem('token', '{token}')")
    q.evaluate("localStorage.setItem('snapfridge:guide-done', '1')")  # guide is tested in ST-17 ... ST-19
    q.goto(BROKEN + "/")
    q.locator("input[type=file]").set_input_files(PHOTO)
    expect(q.get_by_text("Malzemeleri listeden elle seçebilirsiniz.")).to_be_visible()
    tag(q, "yumurta").first.click()
    q.get_by_role("button", name="1 malzemeyle tarif bul").click()
    expect(q.get_by_role("heading", name="Önerilen tarifler")).to_be_visible()
    q.screenshot(path=str(SHOTS / "ST-12.png"))
    ctx.close()
    return "With the AI provider failing, an error message was shown; manual selection of egg still gave recipe results."


def st13(p):
    p.goto(BASE + "/admin")
    p.wait_for_load_state("networkidle")
    time.sleep(1)
    home = p.get_by_role("heading", name="Buzdolabında ne var?").is_visible()
    assert not home and "/admin" in p.url, f"/admin showed the ingredient page instead (url {p.url}); admin page not implemented, gap G-01"
    return "Admin page opened."


def st14(p):
    out = []
    for w, h in ((412, 915), (1280, 800)):
        p.set_viewport_size({"width": w, "height": h})
        for path in ("/", "/favorites"):
            p.goto(BASE + path)
            p.wait_for_load_state("networkidle")
            sw = p.evaluate("document.documentElement.scrollWidth")
            assert sw <= w, f"horizontal scroll at {w}px on {path} (scrollWidth {sw})"
            out.append(f"{w}px {path}: ok")
    p.set_viewport_size({"width": 412, "height": 915})
    return "No horizontal scrolling: " + "; ".join(out)


def st15(p):
    # A recipe with an image is needed; the sample recipes have none, so one is added through the admin API.
    p.evaluate("sessionStorage.setItem('snapfridge:selected', JSON.stringify(['leek']))")
    p.goto(BASE + "/results")
    p.wait_for_load_state("networkidle")
    imgs = p.locator("main img")
    n = imgs.count()
    assert n > 0, "no recipe image on the results page"
    empty = [imgs.nth(i).get_attribute("alt") for i in range(n)]
    assert all(a for a in empty), f"{empty.count('')} of {n} recipe images have alt='' (gap G-05)"
    return "All recipe images have alt text."


def st16(p):
    p.goto(BASE + "/")
    p.evaluate("sessionStorage.clear()")
    p.reload()
    p.locator("input[type=file]").set_input_files(PHOTO)
    expect(p.get_by_text("Demo modu:")).to_be_visible()
    p.get_by_role("button", name="3 malzemeyle tarif bul").click()
    p.locator("a[href^='/recipes/']").first.click()
    expect(p.get_by_role("heading", name="Yapılışı")).to_be_visible()
    return "Photo → selection → results → detail completed in one continuous flow."


GUIDE = "snapfridge:guide-done"


def dialog(p):
    return p.get_by_role("dialog")


def st17(p):
    # Continues right after ST-01: first visit of a new user to UI-03.
    expect(dialog(p)).to_be_visible()
    expect(dialog(p)).to_contain_text("1/3")
    p.get_by_role("button", name="İleri").click()
    expect(dialog(p)).to_contain_text("2/3")
    p.get_by_role("button", name="Geri").click()
    expect(dialog(p)).to_contain_text("1/3")
    p.get_by_role("button", name="İleri").click()
    p.get_by_role("button", name="İleri").click()
    expect(dialog(p)).to_contain_text("3/3")
    p.get_by_role("button", name="Başla").click()
    expect(dialog(p)).to_have_count(0)
    assert p.evaluate(f"localStorage.getItem('{GUIDE}')") == "1"
    return "Guide opened on the first visit (1/3), İleri/Geri moved between cards, Başla on 3/3 closed it and stored the 'done' flag."


def st18(p):
    p.evaluate(f"localStorage.removeItem('{GUIDE}')")
    p.reload()
    expect(dialog(p)).to_contain_text("1/3")
    p.get_by_role("button", name="Atla").click()
    expect(dialog(p)).to_have_count(0)
    p.reload()
    p.wait_for_load_state("networkidle")
    time.sleep(0.5)
    assert dialog(p).count() == 0, "guide shown again after Skip + reload"
    return "Atla on card 1 closed the guide; after reloading UI-03 it did not open again."


def st19(p):
    p.get_by_role("button", name="Nasıl kullanılır?").click()
    expect(dialog(p)).to_contain_text("1/3")
    p.get_by_role("button", name="Atla").click()
    p.goto(BASE + "/favorites")
    p.get_by_role("button", name="Nasıl kullanılır?").click()
    expect(dialog(p)).to_contain_text("1/3")
    expect(p).to_have_url(BASE + "/")
    p.get_by_role("button", name="Atla").click()
    token = p.evaluate("localStorage.getItem('token')")
    ctx = p.context.browser.new_context(viewport={"width": 412, "height": 915})
    q = ctx.new_page()
    q.goto(BASE + "/login")
    q.evaluate(f"localStorage.setItem('token', '{token}')")
    q.goto(BASE + "/")
    expect(q.get_by_role("dialog")).to_contain_text("1/3")
    ctx.close()
    return ("(?) reopened the guide at 1/3 on UI-03 and from /favorites (moved to /); "
            "a new browser (empty storage) showed the guide again on its first visit.")


ENGLISH = ["egg", "milk", "tomato", "onion", "bell pepper", "olive oil", "cheese", "butter", "salt", "lentils"]


def _english_words(text):
    import re
    low = text.lower()
    return sorted({w for w in ENGLISH if re.search(rf"(?<![a-zçğıöşü]){re.escape(w)}(?![a-zçğıöşü])", low)})


def st20(p):
    found = {}
    p.goto(BASE + "/")
    p.evaluate("sessionStorage.clear()")
    p.reload()
    p.wait_for_load_state("networkidle")
    found["UI-03 tags"] = _english_words(p.locator("main").inner_text())
    p.get_by_placeholder("ör. pancar, tahini, kekik…").fill("domat")
    expect(p.get_by_role("button", name="domates", exact=True).first).to_be_visible()
    found["UI-06 search"] = _english_words(p.locator("main").inner_text())
    for name in ("yumurta", "domates", "soğan"):
        p.get_by_role("button", name=name, exact=True).first.click()
    p.get_by_role("button", name="3 malzemeyle tarif bul").click()
    expect(p.get_by_role("heading", name="Önerilen tarifler")).to_be_visible()
    # Only the ingredient lines (✓ matched / Eksik: missing); recipe titles stay English (G-07).
    lines = p.locator("main a p").all_inner_texts()
    found["UI-07 results"] = _english_words("\n".join(lines))
    p.get_by_role("link").filter(has_text="Menemen").first.click()
    expect(p.get_by_role("heading", name="Malzemeler")).to_be_visible()
    ing = p.locator("article ul").inner_text()
    found["UI-08 ingredients"] = _english_words(ing)
    bad = {k: v for k, v in found.items() if v}
    assert not bad, f"English ingredient names visible: {bad}"
    assert "yumurta" in ing.lower() and "domates" in ing.lower()
    return ("No English ingredient name on UI-03, UI-06 (search 'domat' → domates), UI-07 or UI-08; "
            "detail list shows e.g. yumurta, domates. Recipe instructions stay English (G-07).")


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        ctx = browser.new_context(viewport={"width": 412, "height": 915}, locale="tr-TR")
        page = ctx.new_page()
        page.set_default_timeout(8000)
        cases = [
            ("ST-01", "Register through the UI", st01),
            ("ST-17", "First-use guide on first visit", st17), ("ST-18", "Skip the guide", st18),
            ("ST-19", "Reopen the guide; new browser", st19),
            ("ST-02", "Log out and log in again", st02),
            ("ST-03", "Wrong password message", st03), ("ST-04", "Photo analysis with demo provider", st04),
            ("ST-05", "Correct the selection and search", st05), ("ST-06", "Ranked recipe results", st06),
            ("ST-07", "Recipe details", st07), ("ST-08", "Add and remove a favorite", st08),
            ("ST-09", "Remove button on Favorites page", st09), ("ST-10", "No-result message", st10),
            ("ST-11", "Unknown recipe ID", st11), ("ST-12", "AI failure keeps manual selection", st12),
            ("ST-13", "Admin page", st13), ("ST-14", "Mobile and desktop widths", st14),
            ("ST-15", "Alternative text of recipe images", st15), ("ST-16", "End-to-end photo to recipe", st16),
            ("ST-20", "Turkish ingredient names", st20),
        ]
        # ST-15 needs a recipe with an image (admin API, admin promoted with scripts.make_admin before the run).
        admin = httpx.post(BASE + "/api/auth/login", data={"username": "admin@snapfridge.test", "password": PW}).json()
        httpx.post(BASE + "/api/admin/recipes", headers={"Authorization": f"Bearer {admin['access_token']}"},
                   json={"title": "Leek Soup", "image_url": "/sample-leek.jpg",
                         "ingredients": [{"name": "leek"}, {"name": "potato"}]})
        for tid, title, fn in cases:
            run(tid, title, fn, page)
        browser.close()
    (OUT / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
