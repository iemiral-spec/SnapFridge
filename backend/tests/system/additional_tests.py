"""Additional tests: security (SEC), performance (PERF) and load/stress (LOAD).

usage: additional_tests.py OUTDIR
Local server: http://localhost:8001 (PostgreSQL, mock vision). Live: https://snapfridge.onrender.com
(read-only requests only: health, page load, match, recipe detail; no account is created there).
"""
import asyncio
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import httpx

LOCAL, LIVE = "http://localhost:8001", "https://snapfridge.onrender.com"
OUT = Path(sys.argv[1])
res = {}


def timed(fn):
    t = time.perf_counter()
    r = fn()
    return r, (time.perf_counter() - t) * 1000


# ---------------- Security ----------------
def security():
    s = {}
    c = httpx.Client(base_url=LOCAL, timeout=20)
    c.post("/api/auth/register", json={"email": "sec@test.com", "password": "secret123"})
    # SEC-02 SQL-like input in login and search
    r1 = c.post("/api/auth/login", data={"username": "' OR '1'='1", "password": "' OR '1'='1"})
    r2 = c.get("/api/ingredients/search", params={"q": "%' OR 1=1 --"})
    s["SEC-02"] = {"login_status": r1.status_code, "search_status": r2.status_code, "search_body": r2.json()}
    # SEC-03 mass assignment: is_admin in the register body is ignored
    r = c.post("/api/auth/register", json={"email": "evil@test.com", "password": "secret123", "is_admin": True})
    tok = c.post("/api/auth/login", data={"username": "evil@test.com", "password": "secret123"}).json()["access_token"]
    h = {"Authorization": f"Bearer {tok}"}
    s["SEC-03"] = {"register": r.status_code, "is_admin_after": r.json().get("is_admin"),
                   "admin_post": c.post("/api/admin/recipes", headers=h,
                                        json={"title": "x", "ingredients": [{"name": "egg"}]}).status_code}
    # SEC-04 uploaded photo is not stored: count files under backend/ and rows before/after
    backend = Path("/tmp/ts/fork/backend")
    before = {p for p in backend.rglob("*") if p.is_file()}
    payload = b"\xff\xd8\xff" + os.urandom(200_000)
    r = c.post("/api/recognize", headers=h, files={"photo": ("fridge.jpg", payload, "image/jpeg")})
    after = {p for p in backend.rglob("*") if p.is_file()}
    new = [str(p) for p in after - before if "__pycache__" not in str(p)]
    db_hit = subprocess.run(["su", "postgres", "-c",
                             "psql -d snapfridge_sys -tA -c \"select count(*) from information_schema.columns "
                             "where table_schema='public' and data_type in ('bytea')\""],
                            capture_output=True, text=True).stdout.strip()
    s["SEC-04"] = {"recognize_status": r.status_code, "new_files": new, "binary_columns_in_db": db_hit}
    # SEC-05 live site: HTTPS redirect and headers (read-only)
    try:
        plain = httpx.get(LIVE.replace("https", "http") + "/api/health", follow_redirects=False, timeout=60)
        sec = httpx.get(LIVE + "/api/health", timeout=60)
        docs = httpx.get(LIVE + "/docs", timeout=60)
        s["SEC-05"] = {"http_status": plain.status_code, "http_location": plain.headers.get("location"),
                       "https_status": sec.status_code,
                       "hsts": sec.headers.get("strict-transport-security"),
                       "docs_status": docs.status_code, "docs_is_swagger": "swagger" in docs.text.lower()}
    except Exception as e:  # noqa: BLE001
        s["SEC-05"] = {"error": repr(e)}
    return s


# ---------------- Performance (live, NFR-04) ----------------
def performance():
    p = {}
    c = httpx.Client(base_url=LIVE, timeout=90)
    _, cold = timed(lambda: c.get("/api/health"))
    p["first_request_ms"] = round(cold)
    match_body = {"ingredients": ["egg", "tomato", "onion", "cheese", "milk"]}
    rows = {}
    rid = c.post("/api/recipes/match", json=match_body).json()[0]["id"]
    for name, fn in [("GET /api/health", lambda: c.get("/api/health")),
                     ("POST /api/recipes/match (5 ingredients)", lambda: c.post("/api/recipes/match", json=match_body)),
                     (f"GET /api/recipes/{{id}}", lambda: c.get(f"/api/recipes/{rid}")),
                     ("GET /api/ingredients/common", lambda: c.get("/api/ingredients/common"))]:
        times = []
        for _ in range(5):
            r, ms = timed(fn)
            assert r.status_code == 200, (name, r.status_code)
            times.append(ms)
        rows[name] = {"avg_ms": round(statistics.mean(times)), "max_ms": round(max(times)),
                      "all_ms": [round(t) for t in times]}
    p["api"] = rows
    n = len(c.post("/api/recipes/match", json={"ingredients": ["egg"]}).json())
    p["match_results_for_egg"] = n
    return p


def page_load():
    from playwright.sync_api import sync_playwright
    out = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        times = []
        for _ in range(5):
            ctx = b.new_context()
            pg = ctx.new_page()
            t = time.perf_counter()
            pg.goto(LIVE + "/login")
            pg.get_by_placeholder("E-posta").wait_for()
            times.append((time.perf_counter() - t) * 1000)
            ctx.close()
        out["login_page_visible_ms"] = {"avg_ms": round(statistics.mean(times)), "max_ms": round(max(times)),
                                        "all_ms": [round(x) for x in times]}
        b.close()
    return out


# ---------------- Load / stress (local) ----------------
async def burst(users, per_user, body):
    lat, errors = [], 0
    async with httpx.AsyncClient(base_url=LOCAL, timeout=30,
                                 limits=httpx.Limits(max_connections=users)) as c:
        async def one():
            nonlocal errors
            for _ in range(per_user):
                t = time.perf_counter()
                try:
                    r = await c.post("/api/recipes/match", json=body)
                    if r.status_code != 200:
                        errors += 1
                except Exception:  # noqa: BLE001
                    errors += 1
                lat.append((time.perf_counter() - t) * 1000)
        t0 = time.perf_counter()
        await asyncio.gather(*(one() for _ in range(users)))
        wall = time.perf_counter() - t0
    lat.sort()
    return {"users": users, "requests": len(lat), "errors": errors,
            "p50_ms": round(lat[len(lat) // 2]), "p95_ms": round(lat[int(len(lat) * 0.95) - 1]),
            "max_ms": round(lat[-1]), "throughput_rps": round(len(lat) / wall, 1)}


def load():
    body = {"ingredients": ["egg", "tomato", "onion", "cheese", "milk"]}
    out = []
    for users, per_user in ((1, 10), (5, 10), (10, 10), (25, 10), (50, 10), (100, 5)):
        out.append(asyncio.run(burst(users, per_user, body)))
        print("LOAD", out[-1], flush=True)
    return out


if __name__ == "__main__":
    which = sys.argv[2:] or ["security", "performance", "page", "load"]
    if "security" in which:
        res["security"] = security(); print(json.dumps(res["security"], indent=1))
    if "performance" in which:
        res["performance"] = performance(); print(json.dumps(res["performance"], indent=1))
    if "page" in which:
        res["page_load"] = page_load(); print(res["page_load"])
    if "load" in which:
        res["load"] = load()
    res["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (OUT / ("additional_" + "_".join(which) + ".json")).write_text(json.dumps(res, indent=1, ensure_ascii=False))
