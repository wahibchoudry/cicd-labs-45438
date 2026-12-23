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
| POST | `/tasks/<id>/toggle` | Flip a task's `done` flag (returns the updated task) |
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

## Run with Docker

```bash
docker build -t task-api:local --build-arg APP_VERSION=dev .
docker run --rm -p 8000:8000 -e APP_API_KEY=local-secret task-api:local
curl http://127.0.0.1:8000/health
```

The image is based on `python:3.12-slim`. Dependencies are installed before `app.py` is
copied, so editing source code reuses the cached dependency layer. The container runs as
the non-root user `appuser` (uid 10001) and has a `HEALTHCHECK` on `/health`.

`latest` and `<commit-sha>` images are published to GitHub Container Registry by
`.github/workflows/publish.yml` on every push to `main`:

```bash
docker pull ghcr.io/wahibchoudry/cicd-labs-45438:latest
docker run --rm -p 8000:8000 ghcr.io/wahibchoudry/cicd-labs-45438:latest
```

## Load testing

Load tests are written with [k6](https://k6.io/) and live in `loadtest/`:

- `loadtest/k6.js` — mixed workload calling `/health`, `/tasks`, `/tasks/search` and
  `/tasks/stats`. Configured with `VUS`, `DURATION` and `GOALS` environment variables.
- `loadtest/spike.js` — sudden jump from 5 to 60 virtual users and back.
- `loadtest/summarize.py` — turns k6 summary JSON files into a table.

Performance goals (enforced as k6 thresholds in `loadtest/k6.js`, so the pipeline fails
when they are missed):

- 95% of requests finish in under 500 ms (`p(95) < 500`)
- error rate below 1% (`http_req_failed rate < 0.01`)
- at least 99% of checks pass (`checks rate > 0.99`)

The `load-test` job in CI builds the Docker image, starts it with `SEED_TASKS=250`, waits
for `/health`, runs a short 30-second load test (`VUS=15`), uploads the k6 summary as the
`loadtest-results` artifact and fails the pipeline if a goal is missed.

`.github/workflows/loadtest-manual.yml` is a manual (`workflow_dispatch`) heavy suite that
runs the 30-second baseline, stepped stress test (10/25/50/100 VUs), spike test and a
4-minute soak test against the Docker container. It is not triggered automatically because
heavy load tests should not run on every push.

## Secrets, environments and deployment

- `APP_API_KEY` is read from an environment variable; when it is set, write endpoints
  (`POST`, `PATCH`, `DELETE`) require the `X-API-Key` header. Local example:

  ```powershell
  $env:APP_API_KEY = "local-secret"
  python app.py
  ```

- Repository secret `DEMO_SECRET` and repository variable `APP_ENV_NAME` are used in the
  deploy workflow to show that secrets are masked as `***` in logs while variables are
  shown as plain text.
- Two environments exist: `staging` and `production`. Each has its own `APP_API_KEY`
  secret (same name, different value) and `APP_ENV` variable. `production` requires a
  reviewer approval before any job can run.
- `.github/workflows/deploy.yml` runs after **Publish Docker image** succeeds on `main`
  (or manually via `workflow_dispatch` with an `image_tag`). It deploys to `staging`
  automatically, then `deploy-production` waits for approval. Each deploy pulls the
  GHCR image, starts the container with `APP_API_KEY`, `APP_ENV` and `APP_VERSION`, and
  runs smoke tests against `/health`, `/version` (must equal the image tag), `POST /tasks`
  without a key (401) and with the secret key (201).
- Rollback: run the Deploy workflow manually with `image_tag` set to the full commit SHA
  of the previous working image.
- Secret scan: `python scripts/scan_secrets.py` checks the working tree and full git
  history for common credential patterns.

## Tests and code quality

```bash
pip install -r requirements-dev.txt
ruff check .
ruff format --check .
pytest
```

[![CI](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml)

The CI workflow in `.github/workflows/ci.yml` runs on every push to `main` and every pull
request targeting `main`. Its jobs are:

- `lint` — ruff lint and formatting check on Python 3.12.
- `test (3.11)` and `test (3.12)` — a matrix that installs dependencies with pip caching and
  runs `pytest --cov=app --cov-fail-under=80`. Each job uploads its `coverage.xml` as an artifact.
- `coverage summary` — runs only after all test jobs pass, downloads both coverage artifacts
  and prints the coverage rates.
- `docker build and smoke test` — runs after lint and tests pass, builds the image, starts a
  container, checks `/health`, `/version` and `/tasks`, inspects it with `docker ps/images/logs/exec`,
  verifies the non-root user, and rebuilds after a source change to show cached layers.
- `load test (k6)` — builds and starts the container with `SEED_TASKS=250`, then runs
  `loadtest/k6.js` for 30 seconds with 15 virtual users; fails if p95 ≥ 500 ms, error rate
  ≥ 1% or checks ≤ 99%, and uploads `loadtest-results` as an artifact.
- `dependency audit (pip-audit)` — checks `requirements.txt` for known vulnerable packages.

## Roadmap
- Next: add labels, due dates and reminders to the Task API.
