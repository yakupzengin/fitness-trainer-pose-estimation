# Developer environment

## Python (recommended: uv)

```bash
uv sync --locked --group dev
uv run pytest tests/
uv run ruff check .
uv run ruff format --check .
uv run mypy src/kinetiq
uv run coach probe
```

## Run v2 API + UI (local)

**Terminal 1 — API (loopback):**

```powershell
cd D:\fitness-trainer-pose-estimation
uv run coach serve
```

Default: `http://127.0.0.1:8765` (health: `/healthz`, catalog: `/api/v1/exercises`).

**Terminal 2 — Vite dev UI (proxies `/api` to 8765):**

```powershell
cd D:\fitness-trainer-pose-estimation\frontend
npm install
npm run dev
```

Open the URL Vite prints (usually `http://127.0.0.1:5173`).

**One-process option (built UI only):** `npm run build` in `frontend/`, then only `uv run coach serve` serves `frontend/dist/` at `/`.

If `coach serve` fails with `table workouts already exists`, run `git pull` (empty `alembic_version` is auto-stamped) or delete `src/instance/kinetiq.db` and restart.

Legacy app (pre-migration) remains at repo root (`app.py`). New code lives under `src/kinetiq/`.

## Node

```bash
npm --prefix frontend ci
npm --prefix frontend run lint
```

Frontend scaffolding is expanded in milestone U-01.