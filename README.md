# Task API — CI/CD Labs

A small Flask task-management API used as the application for the **AI-Driven Software
Development CI/CD Labs (GitHub Actions)**.

**Student:** Muhammad Wahib Ali — Roll No. 45438

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health probe; reports environment name and whether an API key is configured |
| GET | `/version` | Version of the running image |
| GET | `/tasks` | List all tasks (optional `?priority=low\|medium\|high` filter) |
| POST | `/tasks` | Create a task (`title` required; optional `priority`: low/medium/high; optional `done`) |
| GET | `/tasks/<id>` | Get one task |
| PATCH | `/tasks/<id>` | Update title, priority or done |
| DELETE | `/tasks/<id>` | Delete a task |
| GET | `/tasks/search?q=...` | Case-insensitive title search |
| GET | `/tasks/stats` | Aggregate statistics |

Write endpoints require the `X-API-Key` header only when the `APP_API_KEY` environment
variable is set. The key is never returned in a response or printed in logs.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open <http://127.0.0.1:8000/health>.

Environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `APP_ENV` | `development` | Environment name reported by `/health` |
| `APP_API_KEY` | empty (auth off) | If set, write endpoints require `X-API-Key` |
| `APP_VERSION` | `dev` | Value reported by `/version` |
| `SEED_TASKS` | `0` | Number of sample tasks created at startup (used by load tests) |

## Tests and code quality

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

[![CI](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml)

The CI workflow in `.github/workflows/ci.yml` runs on every push to `main` and every pull
request targeting `main`. It has three jobs:

- `lint` — ruff lint and formatting check on Python 3.12.
- `test (3.11)` and `test (3.12)` — a matrix that installs dependencies with pip caching and
  runs `pytest --cov=app --cov-fail-under=80`. Each job uploads its `coverage.xml` as an artifact.
- `coverage summary` — runs only after all test jobs pass, downloads both coverage artifacts
  and prints the coverage rates.

## Roadmap
- Next: add labels, due dates and reminders to the Task API.
