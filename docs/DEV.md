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

Legacy app (pre-migration) remains at repo root (`app.py`). New code lives under `src/kinetiq/`.

## Node

```bash
npm --prefix frontend ci
npm --prefix frontend run lint
```

Frontend scaffolding is expanded in milestone U-01.