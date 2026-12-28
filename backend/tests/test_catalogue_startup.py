"""UC-09 "Load the recipe catalogue" (system-started): IT-13 ... IT-15.

The real TheMealDB download is replaced by a stub so the test does not need the network.
"""
from sqlalchemy import func, select

from app import startup_data
from app.database import SessionLocal
from app.models import Recipe


def _count() -> int:
    with SessionLocal() as db:
        return db.scalar(select(func.count()).select_from(Recipe))


def test_it13_dataset_unreachable_falls_back_to_sample_recipes(client, monkeypatch):
    """UC-09 A2: TheMealDB cannot be reached -> the 8 sample recipes are loaded, app keeps running."""
    from scripts import import_themealdb

    def unreachable():
        raise ConnectionError("TheMealDB unreachable")

    monkeypatch.setattr(import_themealdb, "main", unreachable)
    assert _count() == 0
    startup_data._load()
    assert _count() == 8
    assert client.get("/api/health").json() == {"status": "ok"}


def test_it14_catalogue_not_loaded_again_when_recipes_exist(client, sample_recipes, monkeypatch):
    """UC-09 pre-condition: the loader only runs when the recipe table is empty (no duplicates)."""
    from scripts import import_themealdb

    calls = []
    monkeypatch.setattr(import_themealdb, "main", lambda: calls.append(1))
    startup_data._load()
    assert calls == [] and _count() == 3


def test_it15_total_failure_is_reported_and_app_keeps_running(client, monkeypatch):
    """UC-09 E1: dataset and sample both fail -> the background loader stops with an error report,
    the server keeps answering (the loader runs in its own thread, as on Render)."""
    import threading

    from scripts import import_themealdb, seed_sample

    def fail():
        raise ConnectionError("down")

    monkeypatch.setattr(import_themealdb, "main", fail)
    monkeypatch.setattr(seed_sample, "main", fail)
    reported = []
    monkeypatch.setattr(threading, "excepthook", lambda args: reported.append(args.exc_type))
    t = threading.Thread(target=startup_data._load)
    t.start()
    t.join(timeout=10)
    assert reported == [ConnectionError]
    assert client.get("/api/health").json() == {"status": "ok"}
    assert _count() == 0
