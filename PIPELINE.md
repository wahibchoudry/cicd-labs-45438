# Pipeline: from `git push` to production

**App:** Task API — a small Flask REST API (tasks CRUD, search, stats, toggle) with 61 pytest tests.
**Repository:** <https://github.com/wahibchoudry/cicd-labs-45438>
**Image registry:** `ghcr.io/wahibchoudry/cicd-labs-45438` (tags: `latest` and the full commit SHA)

## Diagram

```mermaid
flowchart TD
    A["Developer pushes a branch<br/>or opens a pull request"] --> B["CI workflow<br/>ci.yml"]
    A2["Pull request opened/updated<br/>targeting main"] --> B

    subgraph CI["CI workflow (every push + every PR to main)"]
        B --> L["lint<br/>ruff check + ruff format --check"]
        B --> T["test matrix<br/>Python 3.11 and 3.12<br/>pytest + coverage >= 80%<br/>upload coverage artifacts"]
        T --> CS["coverage summary<br/>download both artifacts, print line-rate"]
        T --> D["docker build and smoke test<br/>build image, run container,<br/>/health /version /tasks, non-root check,<br/>layer-cache rebuild"]
        T --> LT["load test (k6)<br/>container with SEED_TASKS=250<br/>15 VUs for 30 s, p95 < 500 ms,<br/>errors < 1%, checks > 99%<br/>upload loadtest-results artifact"]
        B --> SA["dependency audit<br/>pip-audit -r requirements.txt"]
    end

    L --> M{"Branch protection on main<br/>required checks: lint,<br/>test (3.11), test (3.12)<br/>+ pull request required"}
    T --> M
    D --> M
    LT --> M
    CS --> M
    SA --> M
    M -->|"all checks green + approved PR"| MG["Merge PR into main"]

    MG --> P["Publish Docker image<br/>publish.yml (push to main only)"]
    P --> P1["log in to ghcr.io with GITHUB_TOKEN<br/>permissions: contents read, packages write"]
    P1 --> P2["build and push<br/>:latest and :SHA"]
    P2 --> P3["pull :SHA from registry<br/>and run smoke test"]

    P3 -->|"workflow_run completed<br/>(success only)"| DPL["Deploy workflow<br/>deploy.yml"]
    DPL --> S["deploy to staging<br/>environment: staging<br/>secrets.APP_API_KEY (staging value)<br/>vars.APP_ENV = staging"]
    S --> S1["pull image, start container,<br/>smoke tests: /health, /version == SHA,<br/>POST /tasks 401 without key, 201 with key"]
    S1 --> GATE{"production environment<br/>requires reviewer approval<br/>(wahibchoudry)"}
    GATE -->|"approved in GitHub UI/API"| PR["deploy to production<br/>environment: production<br/>secrets.APP_API_KEY (production value)<br/>vars.APP_ENV = production"]
    PR --> PR1["pull image, start container,<br/>same smoke tests, expect<br/>environment == production"]
    PR1 --> DONE["Deployment complete<br/>(simulated locally on the runner;<br/>container is stopped afterwards)"]

    RB["Manual rollback:<br/>Deploy workflow_dispatch<br/>image_tag = previous good SHA"] --> S
```

## Stage-by-stage

| # | Stage | File / trigger | What happens | Gate |
|---|---|---|---|---|
| 1 | Branch + PR | GitHub | Feature branches (`feature/...`, `fix/...`, `perf/...`, `docs/...`, `test/...`, `ci/...`) are pushed and opened as PRs into `main`. Direct pushes to `main` are blocked. | Branch protection: PR required, required checks `lint`, `test (3.11)`, `test (3.12)`, `enforce_admins: true`, no force pushes, no deletions. |
| 2 | CI | `.github/workflows/ci.yml` on `push` to `main` and `pull_request` targeting `main` | `lint`, `test (3.11)`, `test (3.12)` run in parallel. After tests pass: `coverage summary`, `docker build and smoke test`, `load test (k6)`. `dependency audit (pip-audit)` runs independently. | Coverage < 80% fails; k6 thresholds fail the job; ruff errors fail lint. |
| 3 | Merge | GitHub PR | PR is merged only when required checks are green. | Branch protection. |
| 4 | Publish | `.github/workflows/publish.yml` on `push` to `main` | Logs in to GHCR with the automatic `GITHUB_TOKEN`, builds the Docker image, pushes `:latest` and `:<full commit SHA>`, then pulls the SHA tag and smoke-tests it. | Only runs on `main`; permissions limited to `contents: read` and `packages: write`. |
| 5 | Deploy staging | `.github/workflows/deploy.yml` triggered by `workflow_run` of **Publish Docker image** (completed, `main`, conclusion `success`) | `deploy-staging` runs automatically in the `staging` environment. It pulls the image at the published commit SHA, starts it with staging `APP_API_KEY` and `APP_ENV=staging`, and runs smoke tests. | Fails if `/health` is not ok, `/version` does not match the image SHA, `POST /tasks` without a key is not 401, or with the key is not 201. |
| 6 | Approval | GitHub Environments | The `production` environment has a required reviewer (`wahibchoudry`). The `deploy to production` job stops at "Waiting" until the reviewer approves it. | Manual approval. |
| 7 | Deploy production | same workflow, job `deploy-production` (`needs: deploy-staging`) | Pulls the same image tag, starts it with the production `APP_API_KEY` and `APP_ENV=production`, runs the same smoke tests, then stops the container. | `deploy-staging` must succeed and a reviewer must approve. |
| 8 | Rollback | Deploy workflow → **Run workflow** with `image_tag` = full SHA of the previous good image | The same staging → approval → production path runs with the old image tag. `/version` in the smoke test proves the rolled-back version is running. | Same as a normal deploy. |

## Where secrets fit

| Name | Type | Scope | Used by | Notes |
|---|---|---|---|---|
| `GITHUB_TOKEN` | automatic | per run | `publish.yml`, `deploy.yml` | No manual creation; permissions are narrowed in the workflow. |
| `DEMO_SECRET` | repository secret | all workflows in the repo | `deploy.yml` → `deploy to staging` step "Show repository variable and masked secret" | Dummy value, only to demonstrate masking (`***`). Never used by the app. |
| `APP_ENV_NAME` | repository variable | all workflows | `deploy.yml` → same demo step | Non-sensitive (`staging`). |
| `APP_API_KEY` | environment secret | `staging` | `deploy-staging` | Different value from production. |
| `APP_API_KEY` | environment secret | `production` | `deploy-production` | Same name, different value; only readable by jobs in the `production` environment after approval. |
| `APP_ENV` | environment variable | `staging` = `staging`, `production` = `production` | `deploy.yml` | Passed to the container so `/health` reports the environment. |

Secrets are never written in code, never committed, and never printed on purpose (the one
deliberate echo of `DEMO_SECRET` is a lab demonstration using a dummy value). `scripts/scan_secrets.py`
scanned the working tree and the full history before Lab 6 was finished.

## Permissions used

- `ci.yml`: `contents: read` only.
- `publish.yml`: `contents: read`, `packages: write`.
- `deploy.yml`: `contents: read`, `packages: read`, `actions: read`.
- `loadtest-manual.yml`: `contents: read`.

## Pull request from a fork

`pull_request` workflows from a fork do not receive repository secrets or environment secrets
and the `GITHUB_TOKEN` is read-only. Pushes from the same repository behave normally. This is
GitHub's protection against strangers reading secrets by opening a PR. (We could not execute a
real fork test because that needs a second GitHub account; the behaviour is documented by GitHub.)

## Reproducing the pipeline

1. Push a branch and open a PR: `.github/workflows/ci.yml` runs lint, tests, coverage, Docker smoke test, k6 load test and pip-audit.
2. Merge when green: `.github/workflows/publish.yml` builds and pushes `ghcr.io/wahibchoudry/cicd-labs-45438:latest` and `:<SHA>`, then smoke-tests the pushed image.
3. `Deploy` starts automatically: staging deploys and is smoke-tested.
4. Approve the `production` environment deployment in the Actions run page.
5. Production deploys and is smoke-tested.
6. To roll back, run `Deploy` manually with the previous full commit SHA as `image_tag`, then approve production.
