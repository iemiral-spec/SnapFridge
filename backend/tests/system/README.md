# System and additional tests (Test Specification, Sections 3 and 4)

Not collected by `pytest` (no `test_` prefix). They need a running server:

1. Build the frontend (`npm ci && npm run build` in `frontend/`) and copy `frontend/dist` to `backend/static`.
2. Load the sample recipes: `python -m scripts.seed_sample`; register `admin@snapfridge.test` / `secret123` and run `python -m scripts.make_admin admin@snapfridge.test`.
3. Start `VISION_PROVIDER=mock uvicorn app.main:app --port 8001` and a second server with a failing provider:
   `VISION_PROVIDER=gemini GEMINI_API_KEY= uvicorn app.main:app --port 8002`.
4. `pip install playwright httpx` and run:
   - `python tests/system/system_tests.py OUTDIR PHOTO.png` (ST-01 … ST-16, headless Chrome)
   - `python tests/system/additional_tests.py OUTDIR security performance page load` (SEC, PERF, LOAD)

`performance` and `page` only send read-only requests to the live app (no account is created there).
