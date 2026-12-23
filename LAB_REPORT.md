# CI/CD Labs Report — GitHub Actions

**Student:** Muhammad Wahib Ali (Roll No. 45438)
**Course:** AI-Driven Software Development
**Repository:** <https://github.com/wahibchoudry/cicd-labs-45438>
**Application:** Task API — a small Flask REST API for managing tasks (create, list, read, update, toggle, delete, search and statistics) with 61 pytest tests.

All numbers and screenshots in this report come from real runs in the repository's Actions tab. Run links have the form `https://github.com/wahibchoudry/cicd-labs-45438/actions/runs/<RUN_ID>`.

> **Environment note:** Docker and k6 were not installed on the student's laptop. Every Docker build, publish, load test and deployment below was executed on GitHub Actions `ubuntu-latest` runners (which have Docker), and the evidence is taken from those runs. The same commands can be run locally by anyone with Docker installed (see the README).

---

## Lab 1: Git Workflow and Pull Requests

### What was done

1. Created the public repository `cicd-labs-45438` and pushed the starter Task API (Flask) with a README explaining what the app does and how to run it (commit `4b38bec`).
2. Turned on branch protection for `main`: pull request required before merging, required status checks `lint`, `test (3.11)` and `test (3.12)`, stale reviews dismissed, no force pushes, no deletions, and "Do not allow bypassing the above settings" enabled later in Lab 2.
3. Never committed directly to `main` after the starter commit. Every change was made on a short-lived branch, pushed, opened as a pull request with a title, description (what changed, why, how tested), and merged after checks passed.
4. Demonstrations used:

| PR | Branch | Change | Merge method | Result |
|---|---|---|---|---|
| #1 | `feature/add-search` | Add `GET /tasks/search?q=...` | Merge commit (`85dc00a`) | Merged |
| #2 | `feature/add-priority-filter` | Add `?priority=` filter to `GET /tasks` | Squash and merge (`8484e95` — single commit "feat: add priority filter to task list (#2)") | Merged |
| #3 | `fix/handle-bad-json` | Return JSON 400 for malformed request bodies | Rebase and merge (`bfbc431`, linear history, no merge commit) | Merged |
| #4 | `docs/roadmap-a` | Add Roadmap section to README | Merge commit (`0564342`) | Merged |
| #5 | `docs/roadmap-b` | Add a different Roadmap line to README | — | Closed; showed the conflict before it was resolved |
| #6 | `docs/roadmap-b` | Resolve conflict by merging `main` into the branch (`53912f0`) | Merge commit (`13b9f3d`) | Merged |
| #7 | `docs/fix-roadmap-line` | Restore the combined Roadmap bullet after the conflict resolution | Merge commit (`2e9926f`) | Merged |
| #8 | `feature/ci-tests-and-workflow` | Unit tests, lint, CI workflow (Lab 2) | Merge commit (`af6534e`) | Merged |
| #10 | `fix/restore-validation-after-demo` | Restore validation after the blocked-merge demo | Merge commit (`3a5c91b`) | Merged |
| #12 | `feature/stronger-tests-and-matrix` | Lab 3 tests, matrix, coverage | Merge commit (`3cc957a`) | Merged |
| #13 | `feature/docker` | Lab 4 Dockerfile and publish | Merge commit (`7c6fca0`) | Merged |
| #14 | `feature/load-testing` | Lab 5 load tests | Merge commit (`9fa0569`) | Merged |
| #15 | `feature/deploy-environments` | Lab 6 deploy workflow | Merge commit (`e9ee7e9`) | Merged |
| #16 | `perf/fix-stats-scoring` | Lab 5 CI load-test job and performance fix | Merge commit (`0c4d762`) | Merged |
| #17 | `feature/toggle-task-endpoint` | Lab 7 feature + pip-audit job | Merge commit (`ebdab88`) | Merged |

Branch names follow a clear convention (`feature/...`, `fix/...`, `docs/...`, `test/...`, `perf/...`, `ci/...`) and every merged branch was deleted locally and on GitHub.

### Merge conflict

Both `docs/roadmap-a` (PR #4) and `docs/roadmap-b` edited the same line at the end of `README.md` ("## Roadmap" section). PR #4 was merged first. PR #5 then showed the conflict. I resolved it on the branch by merging `main` into `docs/roadmap-b` locally, keeping one combined bullet ("Next: add labels, due dates and reminders to the Task API"), committed the resolution (`53912f0`), pushed and merged PR #6. The first resolution accidentally left the section empty, so PR #7 restored the combined bullet (`cb119a0`).

![Merge conflict on PR #6](screenshots/cicd_conflict_pr6.png)

### History (`git log --oneline --graph --all`)

```text
*   ebdab88 Merge pull request #17 from feature/toggle-task-endpoint
|\
| * 7034a3a docs: describe load-test and dependency audit jobs in README
| * 71fa7b4 Add security audit job to CI workflow
| * fadfbf7 feat: add POST /tasks/<id>/toggle endpoint with tests and docs
|/
*   0c4d762 Merge pull request #16 from perf/fix-stats-scoring
|\
| * 9bd35af perf: compute weighted score with a closed-form O(1) calculation
| * 22a36f2 perf: compute weighted score with a closed-form O(1) calculation
| * cc2095a ci: run the CI load test with 15 virtual users to exercise the slow path
| * 6a9ffda ci: add k6 load-test job with performance goal thresholds and results artifact
|/
*   e9ee7e9 Merge pull request #15 from feature/deploy-environments
|\
| * d18ac6a ci: add deploy workflow with staging and gated production environments
| * 4a7d8e0 feat: document secrets and environments, add credential history scanner
|/
*   9fa0569 Merge pull request #14 from feature/load-testing
|\
| * 5093da3 ci: add manual heavy load test suite workflow (baseline, stress, spike, soak)
| * 92d1e1e test: add k6 load test scripts and performance goals
|/
*   7c6fca0 Merge pull request #13 from feature/docker
|\
| * 4e3123a ci: add GHCR publish workflow with SHA and latest tags
| * 5b90493 ci: add docker build, smoke test and layer cache demo job
| * 449443a build: add Dockerfile, .dockerignore and Docker docs
|/
*   3cc957a Merge pull request #12 from feature/stronger-tests-and-matrix
|\
| * f69a291 docs: describe CI jobs, coverage gate and artifacts in README
| * 5d54dc2 ci: add Python matrix, coverage gate, pip cache and coverage artifacts
| * 9edd996 test: strengthen stats tests with exact golden values and mutation check
|/
*   3a5c91b Merge pull request #10 from wahibchoudry/fix/restore-validation-after-demo
|\
| * fa015fb fix: restore clean app.py bytes after demo branch corruption
| * bbcb6f6 fix: restore title length validation after blocked-merge demo
|/
*   7dec0d3 Merge pull request #9 from wahibchoudry/test/blocked-merge-demo
|\
| * 8c238c5 test: break validation to demonstrate required status check blocks merge
|/
*   af6534e Merge pull request #8 from wahibchoudry/feature/ci-tests-and-workflow
|\
| * 8e3fb8c fix: restore title length validation so tests pass again
| * 82122e5 test: deliberately break title length validation to observe a red run
| * 69e95a2 ci: add GitHub Actions test workflow
| * 279b900 ci: add unit tests and ruff checks
|/
*   2e9926f Merge pull request #7 from wahibchoudry/docs/fix-roadmap-line
|\
| * cb119a0 docs: restore roadmap bullet after conflict resolution
|/
*   13b9f3d Merge pull request #6 from docs/roadmap-b
|\
| *   53912f0 merge: resolve README roadmap conflict with main
| |\
| |/
|/|
* |   0564342 Merge pull request #4 from wahibchoudry/docs/roadmap-a
|\ \
| * | 6e155f5 docs: add roadmap section to README
|/ /
| * 9066376 docs: propose labels and reminders in roadmap
|/
* bfbc431 fix: return JSON 400 for malformed request bodies
* 8484e95 feat: add priority filter to task list (#2)
*   85dc00a Merge pull request #1 from wahibchoudry/feature/add-search
|\
| * 6b607db feat: add task search endpoint
|/
* 4b38bec chore: add starter Task API (Flask) with README
```

### Answers

- **Why is committing directly to `main` a bad idea?** `main` is supposed to always contain working, deployable code. Direct commits skip review and automated checks, can break the build for everyone, make it hard to see what changed and why, and make reverting a bad change harder. With branches and pull requests, every change is isolated, tested by CI, reviewed and recorded as a single auditable merge.
- **Difference between the three merge options, and when to use each:**
  - **Merge commit:** keeps every commit from the branch and creates a merge commit with two parents. Preserves full history; good for long features with meaningful commits and for team branches where traceability matters.
  - **Squash and merge:** combines all branch commits into one new commit on `main` (no merge commit). Gives a clean, linear history of one commit per feature; good for small PRs with messy "fix typo" commits, but loses the individual commit history.
  - **Rebase and merge:** replays each branch commit on top of `main` as if it had been written there; linear history with every individual commit preserved and no merge commit. Good for small, clean branches; must not be used on shared branches because it rewrites commit hashes.

---

## Lab 2: Continuous Integration with GitHub Actions

### What was done

- Wrote unit tests with `pytest` in `tests/test_app.py` covering normal cases, edge cases (empty strings, length limits, invalid priorities, malformed JSON, unknown fields, special characters) and error cases (400/401/404/405), for every endpoint. At the end of Lab 2: **56 tests passing** (coverage was measured starting in Lab 3).
- Added `ruff` lint and format checks (`pyproject.toml`, `requirements-dev.txt`).
- Added `.github/workflows/ci.yml` triggered on `push` to `main` and `pull_request` targeting `main` (plus `workflow_dispatch`). It checks out the code, sets up Python, installs dependencies, runs `ruff check .`, `ruff format --check .` and `pytest`.
- Opened PR #8 and watched the first workflow run: **run `51120300212` — success** (PR head `69e95a2`).
- **Red run on purpose:** commit `82122e5` removed the "at most 120 characters" title check. In **run `51120535421`** the test job failed: `2 failed, 54 passed`, with `FAILED tests/test_app.py::test_create_task_invalid_input[payload5-at most 120 characters]` and the PATCH equivalent returning 201/200 instead of 400. Fixed in commit `8e3fb8c`; **run `51120806937` — success**.

![Red run job](screenshots/cicd_run_red_job.png)

![Green run](screenshots/cicd_run_green.png)

- **Required status check:** the test job was made a required check on `main` with admin enforcement enabled. A pull request with a failing check could then no longer be merged. Screenshot of PR #11 (`run 51121820943` failing) showing GitHub refusing the merge with `405 Required status check "test" is failing`.

![Blocked merge on PR #11](screenshots/cicd_blocked_merge_pr11.png)

  *Transparency note:* an earlier demo PR (#9) was merged by the repository admin before `enforce_admins` was switched on; PR #10 immediately restored the original code, and admin enforcement was enabled so the second demo PR (#11) was properly blocked.
- **CI status badge** added to the README:
  `[![CI](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/wahibchoudry/cicd-labs-45438/actions/workflows/ci.yml)`

### Answers

- **What triggers the workflow?** `push` events on the `main` branch, `pull_request` events whose target branch is `main`, and a manual `workflow_dispatch`.
- **What would happen if the `pull_request` trigger were removed?** CI would only run after changes were already pushed/merged to `main`. PRs from feature branches would show no checks, so branch protection could not block a failing PR, and broken code could reach `main` before anyone saw the failure.
- **Job vs step:** a **job** is a set of steps that runs on a fresh runner virtual machine; jobs run in parallel by default and each has its own workspace. A **step** is one task inside a job — either a shell command (`run:`) or a reusable action (`uses:`). Steps inside a job run sequentially and share the same filesystem and environment.

---

## Lab 3: Improving Tests and the Pipeline

### What was done

- **Coverage gate:** `pytest --cov=app --cov-fail-under=80`; PR #12 (`3cc957a`). Coverage after the improvements: **58 tests, 97.77%** (Lab 3 stage) and **61 tests, 97.22%** (final, with the toggle tests). The `coverage.xml` line-rate reported by the coverage-summary job was `0.9846` at Lab 3 and `0.9808` at the final commit.
- **Failure/error tests:** e.g. invalid JSON body returns 400 with a JSON error, wrong types return 400, missing task returns 404, PATCH with no allowed fields returns 400, unknown API key returns 401, wrong HTTP method returns 405, stats search validation returns 400. These check that the code fails correctly.
- **Build matrix:** `test (3.11)` and `test (3.12)` with `fail-fast: false`, so both Python versions run in parallel and both must pass.
- **Pip caching:** `actions/setup-python` with `cache: pip` and `cache-dependency-path: requirements-dev.txt`.

| Run | What it shows | Duration | Install step |
|---|---|---|---|
| `51120806937` (Lab 2, no cache) | single Python 3.12 test job | 16 s (17:17:30→17:17:46) | 3 s |
| `51122625071` (first run with cache) | cold cache: "pip cache is not found"; cache saved (~15 MB) | 36 s | 6 s (3.11), 5 s (3.12) |
| `51122874351` (second run with cache) | "Cache hit for ... / Cache restored successfully (~15 MB)" | 30 s | 2 s (3.11), 4 s (3.12) |

On this tiny dependency set (Flask + gunicorn + pytest + ruff) the cache saves a few seconds per job; the bigger benefit is that the cached runs stay around 30 s while Lab 3 added a second Python version, coverage and an extra job.

- **Artifact upload/download:** both test jobs upload `coverage.xml` as artifacts `coverage-3.11` and `coverage-3.12`; the `coverage summary` job downloads both with `actions/download-artifact` and prints the line rates (`coverage-reports/coverage-3.11/coverage.xml line-rate= 0.9846`, same for 3.12). Artifacts were also downloaded from the run page and inspected.
- **Second job depending on tests:** `coverage-summary` has `needs: test` and runs only if both test jobs succeed.

![Workflow graph for Lab 3](screenshots/cicd_lab3_run_graph.png)

- **Mutation check:** the original stats tests only checked types (`isinstance(weighted_score, int)`), so when `_weighted_score` was deliberately changed to `return 0`, **all 56 tests still passed**. I added a golden-value test `test_stats_exact_values_for_seeded_tasks` asserting the exact stats dictionary for `SEED_TASKS=5`, including `"weighted_score": 34`. Repeating the same mutation (`return 0`) now **fails 2 tests**: the golden-value test (expected 34, got 0) and the change-detection test (`weighted_score` must change when a task is added).

### Answers

- **Why test on several versions?** Because developers and servers may run different language/runtime versions. A feature that works on 3.12 might break on 3.11 (syntax, standard library changes, dependency behaviour). The matrix catches version-specific failures before deployment and lets the team upgrade versions safely.
- **Cache vs artifact:** a **cache** stores reusable inputs or dependencies (e.g. downloaded pip packages) between runs to make jobs faster; it is managed by the cache action, has a key, and is not meant as build output. An **artifact** is a file produced by a run (e.g. `coverage.xml`, test results, the k6 JSON) that is stored on the run and can be downloaded for inspection or passed to later jobs; it is not used as a cache.
- **Does 100% coverage mean no bugs?** No. Coverage only measures which lines/branches were executed. Tests can assert nothing, use weak assertions, miss edge cases or concurrency, or the code might still not meet requirements. It is a useful minimum bar, not a proof of correctness.

---

## Lab 4: Containers and Docker

### What was done

- **Dockerfile:** base `python:3.12-slim`; `WORKDIR /app`; creates a non-root user `appuser` (uid 10001); installs `requirements.txt` first (before copying `app.py`) to maximise layer caching; copies `app.py`; adds a `HEALTHCHECK` that calls `/health`; starts the app with `gunicorn`. `.dockerignore` excludes `.git`, tests, virtualenvs, caches and local files.
- **Build in CI:** `docker build and smoke test` job in `ci.yml` (`needs: [lint, test]`). On PR #13, **run `51123773609`, job `157876284833`**: it built the image, ran the container, checked `/health`, `/version` and `/tasks`, inspected it with `docker ps`, `docker images`, `docker logs` and `docker exec`, verified the non-root user (`uid=10001(appuser)`, `uid inside container: 10001`), and showed the layer cache: after appending a comment to `app.py` and rebuilding, five layers were reported `CACHED` and the rebuild took about one second compared with 15 s for the first build.

![Docker build and smoke test job](screenshots/cicd_lab4_docker_job.png)

- **Publish to registry:** second workflow `.github/workflows/publish.yml` runs only on `push` to `main`. Permissions are only `contents: read` and `packages: write`. It logs in to `ghcr.io` using `github.actor` and the automatic `GITHUB_TOKEN`, builds and pushes `ghcr.io/wahibchoudry/cicd-labs-45438:latest` and `:7c6fca048266c7b94c22aa87b7bce3563b566f8b` (full commit SHA), then pulls the SHA-tagged image back from the registry, runs it and smoke-tests it. **Run `51124050162` — success**; the package is public on the repository Packages page.

![Publish workflow run](screenshots/cicd_lab4_publish_job.png)

![Published package](screenshots/cicd_lab4_package.png)

- **Pulling locally:** the student's machine has no Docker installed, so `docker pull` / `docker run` was not executed on the laptop. The exact registry pull and run was executed by the publish workflow's "Pull the published image and run it" step on the GitHub runner, and the logs confirm the published `:SHA` image runs and serves `/health`, `/version` and `/tasks` correctly. On a machine with Docker: `docker pull ghcr.io/wahibchoudry/cicd-labs-45438:latest` then `docker run --rm -p 8000:8000 ghcr.io/wahibchoudry/cicd-labs-45438:latest`.

### Answers

- **Image vs container:** an **image** is the read-only, layered template (filesystem + metadata + start command) built from the Dockerfile and stored in a registry; a **container** is a running (or stopped) instance of that image with its own writable layer, network and processes. One image can start many containers.
- **Why tag with the commit SHA instead of only `latest`?** `latest` is a moving tag: every new merge overwrites it, so two deployments at different times can run different code under the same name and rollbacks are unreliable. The full SHA tag uniquely identifies the exact commit and image; it makes every deployment traceable, allows reproducible rollback (`image_tag` = old SHA), and lets several versions coexist in the registry.
- **Where did the token used for logging in come from, and did you have to create it?** It came from the automatically generated `GITHUB_TOKEN` secret (referenced as `secrets.GITHUB_TOKEN`). No, I did not have to create it — GitHub creates a short-lived token for every workflow run, and permissions were limited in the workflow (`contents: read`, `packages: write`).

---

## Lab 5: Load Testing

### What was done

- **Tool:** k6 (installed by `grafana/setup-k6-action@v1` in CI; a temporary copy was also used locally to check scripts).
- **Scripts:** `loadtest/k6.js` calls four endpoints (`/health`, `/tasks`, `/tasks/search`, `/tasks/stats`) with weighted mixed traffic and configurable `VUS`, `DURATION`, `GOALS`; it defines performance goals as thresholds. `loadtest/spike.js` jumps from 5 to 60 virtual users and back. `loadtest/summarize.py` converts the k6 JSON summaries into a table.
- **Performance goals** (in the report and enforced as thresholds):
  - 95% of requests finish in under 500 ms (`p(95) < 500`)
  - error rate below 1% (`http_req_failed rate < 0.01`)
  - more than 99% of checks pass (`checks rate > 0.99`)
- **Heavy manual suite:** `.github/workflows/loadtest-manual.yml` (`workflow_dispatch`, not run on every push): 30 s baseline at 5 VUs, stepped stress at 10/25/50/100 VUs for 15 s each, spike 5→60→5 VUs, 4-minute soak at 10 VUs, all against the Docker container with `SEED_TASKS=250`. Results are uploaded as artifact `loadtest-manual-results`.
- **CI load-test job:** `load-test` in `ci.yml`, after `lint` and `test`: builds the image, starts it with `SEED_TASKS=250`, runs `loadtest/k6.js` for 30 s with 15 VUs, fails the pipeline if a threshold fails, and uploads `loadtest-results`. (First added in PR #16 at 10 VUs; increased to 15 VUs in commit `cc2095a` so the slow path is clearly caught.)

### Before the fix — the performance problem

**Manual suite before fix, run `51126093803`** (commit `9fa0569`, Docker container, `SEED_TASKS=250`):

| Scenario | Avg ms | p95 ms | Max ms | req/s | Error rate | Requests |
|---|---:|---:|---:|---:|---:|---:|
| baseline-5vu | 116.4 | 352.6 | 521.8 | 29.8 | 0.00% | 912 |
| stress-10vu | 279.0 | 652.3 | 1192.8 | 29.4 | 0.00% | 476 |
| stress-25vu | 734.2 | 2102.9 | 3066.7 | 29.2 | 0.00% | 536 |
| stress-50vu | 1397.4 | 5484.8 | 6556.5 | 29.5 | 0.00% | 628 |
| stress-100vu | 2598.7 | 5258.5 | 8147.1 | 29.1 | 0.00% | 820 |
| spike (5→60→5) | 1462.5 | 3151.8 | 3766.1 | 22.1 | 0.00% | 1005 |
| soak-10vu-4m | 286.9 | 636.8 | 1274.0 | 29.6 | 0.00% | 7140 |

![Manual load test summary before fix](screenshots/cicd_lab5_manual_summary.png)

**CI load-test job before fix:** run `51395348984` (10 VUs) already passed only barely (avg 184.5 ms, p95 424.7 ms, 42.1 req/s); run `51395879437` (15 VUs, commit `cc2095a`) **failed** with avg 287.28 ms, **p95 516.53 ms**, 43.66 req/s, 0% errors — the threshold `p(95)<500` was crossed.

![Load-test job fails on p95 threshold](screenshots/cicd_lab5_loadtest_failed.png)

![Load-test threshold results before the fix](screenshots/cicd_lab5_loadtest_failed_thresholds.png)

**Breaking point and diagnosis:** throughput stays flat at about 29 requests/second at every load level while latency grows roughly linearly with the number of users (from 116 ms average at 5 VUs to 2.6 s at 100 VUs), even though error rate is 0%. That means requests are queueing behind CPU-bound work rather than failing. The cause is `compute_stats()`: for every `/tasks/stats` request it calls `_weighted_score()` for every task, and `_weighted_score()` loops `WEIGHT_ITERATIONS = 6000` times in pure Python. Under the single Python process (GIL) this is CPU-bound; 250 seeded tasks multiply the cost. The manual suite's stress step shows the system does not recover throughput as users are added — the breaking point for the latency goal is between 5 and 10 VUs.

### The fix

Branch `perf/fix-stats-scoring` (PR #16). In `app.py`, `_weighted_score()` was replaced by an O(1) closed-form calculation. The term `(i * weight + task_id) % 17` repeats every 17 iterations because weight is 1, 2 or 3 and 17 is prime; each full block of 17 visits every residue 0..16 once, summing to 136. So `full_blocks, remainder = divmod(WEIGHT_ITERATIONS, 17)`, `acc = full_blocks * 136`, then only `remainder` (≤ 16) terms are summed. The result is identical: verified by 0 mismatches over thousands of inputs, golden tests pass (`SEED_TASKS=5` → weighted_score 34; 50 → 23006; 250 → 115024), and all 61 tests pass.

**CI after fix, run `51396767105`:** avg 1.67 ms, p95 3.11 ms, max 35.44 ms, **288.85 req/s**, 0 failed. **Final main CI run `51398870300` load test:** avg 1.4 ms, p95 2.84 ms, 290.56 req/s, 8760/8760 checks passed.

![Load-test job passes after fix](screenshots/cicd_lab5_loadtest_passed.png)

**Manual suite after fix, run `51400089687`** (commit `ebdab88`, same Docker setup, `SEED_TASKS=250`):

| Scenario | Avg ms (before → after) | p95 ms (before → after) | Max ms (after) | req/s (before → after) | Error rate | Requests (after) |
|---|---:|---:|---:|---:|---:|---:|
| baseline-5vu | 116.4 → **1.2** | 352.6 → **2.2** | 8.0 | 29.8 → **97.2** | 0.00% | 2920 |
| stress-10vu | 279.0 → **1.5** | 652.3 → **3.3** | 15.6 | 29.4 → **193.1** | 0.00% | 2920 |
| stress-25vu | 734.2 → **1.7** | 2102.9 → **2.8** | 37.7 | 29.2 → **479.6** | 0.00% | 7292 |
| stress-50vu | 1397.4 → **2.5** | 5484.8 → **5.8** | 126.8 | 29.5 → **941.9** | 0.00% | 14324 |
| stress-100vu | 2598.7 → **42.6** | 5258.5 → **47.6** | 287.7 | 29.1 → **1067.8** | 0.00% | 16356 |
| spike (5→60→5) | 1462.5 → **1.5** | 3151.8 → **3.3** | 12.6 | 22.1 → **430.9** | 0.00% | 19461 |
| soak-10vu-4m | 286.9 → **1.4** | 636.8 → **2.5** | 16.5 | 29.6 → **193.9** | 0.00% | 46576 |

![Manual load test summary after fix](screenshots/cicd_lab5_manual_summary_after.png)

The app now passes every goal by a wide margin: even at 100 VUs p95 is 47.6 ms (goal < 500 ms) with 0% errors, and throughput scales up to about 1068 req/s instead of being stuck at ~29 req/s.

### Answers

- **Load vs stress vs spike vs soak test:**
  - **Load test:** expected/normal load (e.g. 5–10 VUs for 30 s) to check response time and throughput under ordinary traffic.
  - **Stress test:** step the load up beyond normal (10→25→50→100 VUs) to find the breaking point and see how the system degrades.
  - **Spike test:** sudden, very large short jump in users (5→60→5) to see how the system handles flash crowds and whether it recovers.
  - **Soak test:** moderate load for a long time (10 VUs for 4 minutes, usually 1–2 hours) to find leaks, memory growth, slow degradation or timeouts that short tests miss.
- **Why p95 is more useful than average:** the average hides slow outliers. A few very slow requests (e.g. `/tasks/stats`, a cold cache or a garbage collection pause) can make a noticeable share of real users wait seconds while the average still looks fine. p95 shows the worst experience of 95% of users — the tail latency — which is what users and SLAs care about.
- **Why heavy load tests against production or a shared server are risky:** they consume real CPU, memory, bandwidth and database connections, so they can slow down or crash the live service for real customers, trigger autoscaling/costs, pollute analytics, hit third-party API rate limits, create junk test data and cause pages or alerts. They may also violate provider fair-use policies. Heavy tests belong on a staging/test environment or a dedicated container/local runner with synthetic data.

---

## Lab 6: Secrets, Environments and Deployment

### Part A — Secrets and variables

- The app reads `APP_API_KEY` from the environment. When it is set, write endpoints (`POST`, `PATCH`, `DELETE`, and later `POST /tasks/<id>/toggle`) require the `X-API-Key` header; when it is empty (default), local development works without a key. `APP_ENV`, `APP_VERSION` and `SEED_TASKS` are also read from environment variables. Verified locally with `APP_API_KEY` set (request without key → 401, with key → 201, key never printed) and in Docker on the runner with the key passed at `docker run -e APP_API_KEY=...`.
- Repository secret **`DEMO_SECRET`** (value hidden) and repository variable **`APP_ENV_NAME=staging`** were added. The "Show repository variable and masked secret" step in `deploy.yml` prints both.

![Repository secrets and variables](screenshots/cicd_lab6_repo_secrets.png)

- **What happens when a secret is printed:** GitHub automatically replaces every occurrence of a registered secret value in the logs with `***`. The screenshot shows `Repository variable APP_ENV_NAME=staging` in plain text and the secret line as `DEMO_SECRET=***`. Also, the value is still passed to the shell/environment; masking only hides the text in logs.

![Masked secret in the logs](screenshots/cicd_lab6_masked_secret.png)

- **Why you should still never print secrets on purpose:** masking is a best-effort safety net, not permission to log secrets. It only matches exact values (an encoded, split, JSON-escaped or partially printed secret can leak), logs may be exported to third-party monitoring, cache/log archives, or visible to people with repository access, and an accidental debug step or script can reveal it. The only safe habit is to never echo secrets. Our single echo of `DEMO_SECRET` is a deliberate demonstration with a dummy, non-sensitive value and would be removed in a real project.
- **Credential scan of code and history:** `scripts/scan_secrets.py` scans all tracked files and every commit in git history for common credential patterns (API keys, tokens, private keys, passwords). Output: `Scanned 25 tracked files and 45 commits in full history. No credential patterns found in the working tree or git history.`

### Part B — Environments

- Created two environments, **`staging`** and **`production`**.
- Each environment has its own **`APP_API_KEY`** secret — same name, different values (the staging key and a production key are different; values hidden) — and its own `APP_ENV` variable (`staging` / `production`).
- `production` has a **required reviewer** (`wahibchoudry`), so any job targeting the production environment stops at "Waiting" until it is approved. `staging` has no required reviewer.

![Environment protection rules](screenshots/cicd_lab6_environments.png)

### Part C — Deployment

`.github/workflows/deploy.yml` is triggered by `workflow_run` when **Publish Docker image** completes on `main` (and manually via `workflow_dispatch` with an optional `image_tag`). The deployment is **simulated on the runner** (the lab allows this when no hosting platform is available): each job pulls the published image, starts a container with the environment's `APP_API_KEY` and `APP_ENV`, runs an automatic smoke test, and stops the container. Smoke tests check:

1. `/health` → `status == "ok"`, `environment == APP_ENV`, `api_key_configured == true`
2. `/version` → equals the deployed image tag (commit SHA)
3. `POST /tasks` without `X-API-Key` → **401**
4. `POST /tasks` with the environment's secret key → **201**

The workflow job "deploy to staging" runs automatically after Publish; "deploy to production" has `needs: deploy-staging` and the `production` environment, so it waits for approval. Permissions: `contents: read`, `packages: read`, `actions: read`.

**Deploy run `51127761246`** (after PR #15 merge `e9ee7e9`; Publish run `51127344057` succeeded, CI run `51127343842` succeeded):

- `deploy to staging` succeeded in 13 s (steps: show variable/masked secret, log in to GHCR, pull image, start container, smoke test, stop container).
- `deploy to production` waited for review: "wahibchoudry requested your review to deploy to production".

![Deploy waiting for production approval](screenshots/cicd_lab6_deploy_waiting.png)

![Staging job succeeded](screenshots/cicd_lab6_staging_job.png)

- After approval the production job ran the same steps and succeeded in 13 s; production smoke tests confirmed `environment: production`, correct `version` and 401/201 behaviour.

![Production deploy smoke test](screenshots/cicd_lab6_production_smoke.png)

![Deploy run success](screenshots/cicd_lab6_deploy_success.png)

The complete chain (merge → CI → Publish → staging → approval → production) was run again for the Lab 7 feature and is documented below with screenshots.

- **Pull request from a fork:** when a PR comes from a fork, GitHub does **not** pass repository secrets or environment secrets to the workflow, and the `GITHUB_TOKEN` is read-only. The workflow still runs (so untrusted code can be tested), but it cannot read secrets or write to the repo. This protects the repository and its secrets from strangers who could otherwise open a PR that prints secrets or pushes malicious code. Our `pull_request` workflow does not need secrets, and `publish`/`deploy` only run on `push` to `main` or through `workflow_run`, never for fork PRs. *Limitation:* a real fork test needs a second GitHub account, which was not available; this answer is based on GitHub's documented behaviour.

### Answers

- **Secrets vs variables vs environment secrets:** **Repository secrets** are encrypted values available to workflows in the repository, masked in logs; **repository variables** are plain-text, non-sensitive settings (like `APP_ENV_NAME`). **Environment secrets** are encrypted values attached to a specific environment (`staging` or `production`), so a job only gets them after it targets that environment and passes its protection rules (e.g. manual approval); the same name can hold different values per environment.
- **Continuous delivery vs continuous deployment, and which one was built:** **Continuous delivery** automatically builds, tests and publishes every change and deploys it to staging, but releasing to production needs a human approval. **Continuous deployment** goes further and deploys every passing change to production automatically with no manual gate. This project is **continuous delivery** — staging deploys automatically, while production requires reviewer approval on the `production` environment.
- **If you accidentally commit a secret, what are the correct steps?**
  1. **Revoke/rotate the secret immediately** — assume it is compromised; generate a new key/password and invalidate the old one at the provider.
  2. Update the new value in GitHub Secrets (and any other systems that use it).
  3. Remove the secret from the repository and from the **entire git history** (e.g. `git filter-repo` or BFG Repo-Cleaner), force-push the rewritten history, and coordinate with collaborators to re-clone.
  4. Invalidate cached views/forks/PR references where possible, and audit logs for unauthorized use.
  5. Add prevention: secret scanning/pre-commit hooks, a `scripts/scan_secrets.py` check, and never hard-code credentials. Deleting it in a new commit is not enough because it stays in history and in clones/forks.

---

## Lab 7: Final Task

### 1. New feature through the complete flow

Branch `feature/toggle-task-endpoint`:

- **Feature:** `POST /tasks/<id>/toggle` flips a task's `done` flag and returns the updated task; it requires `X-API-Key` when `APP_API_KEY` is set, returns 404 for an unknown task, and is documented in the README.
- **Tests:** three new tests (toggle flips both ways, missing task → 404, API key required); total **61 tests, 97.22% coverage**.
- **Pipeline improvement:** new `dependency audit (pip-audit)` job in `ci.yml` (`pip install pip-audit` then `pip-audit -r requirements.txt`). Locally and in CI the result is `No known vulnerabilities found`.
- **PR #17:** "feat: add task toggle endpoint and pip-audit dependency audit job". PR CI **run `51398482142` — success** with 7 jobs: `lint`, `test (3.11)`, `test (3.12)`, `coverage summary`, `load test (k6)`, `docker build and smoke test`, `dependency audit (pip-audit)`.

![PR #17 checks all green](screenshots/cicd_lab7_pr17_checks.png)

- Merged to `main` as `ebdab8833914bd39576c2e2de6935d1c880cf759`. Then, automatically:
  - **CI run `51398870300` — success** (61 tests on 3.11 and 3.12, 97.22% coverage, `coverage.xml` line-rate 0.9808, k6 load test avg 1.4 ms, p95 2.84 ms, 290.56 req/s, 0% errors, 5 CACHED Docker layers, uid 10001, pip-audit clean).
  - **Publish Docker image run `51398869920` — success** (pushed `:latest` and `:ebdab88...`, pulled and smoke-tested the SHA image).
  - **Deploy run `51399006818`**: `deploy to staging` succeeded in 14 s; `deploy to production` waited for review.

![Deploy waiting for approval after PR #17](screenshots/cicd_lab7_deploy_waiting.png)

  - After approval the production deployment succeeded (18 s), with smoke tests passing on the staging and production environments.

![Publish run after PR #17](screenshots/cicd_lab7_publish_run.png)

![Actions chain](screenshots/cicd_lab7_actions_chain.png)

### 2. Rollback practice

Rollback target: the previous known-good release **`0c4d762662bf3cc2b7fd2b1c6e9fc878e88ea6d7`** (merge of PR #16, the release before `ebdab88`).

Steps followed:

1. In GitHub, **Actions → Deploy → Run workflow**, branch `main`, input `image_tag = 0c4d762662bf3cc2b7fd2b1c6e9fc878e88ea6d7` (or `POST /repos/wahibchoudry/cicd-labs-45438/actions/workflows/deploy.yml/dispatches` with `ref: main`, `inputs: {image_tag: ...}`).
2. Staging deployed the old image automatically, pulled `ghcr.io/wahibchoudry/cicd-labs-45438:0c4d762...` and passed smoke tests (including `/version == 0c4d762...`).
3. Production waited for approval; approved with the comment "Rollback practice: deploy previous known-good image 0c4d762."
4. Production pulled the old image, passed smoke tests (`/health` environment `production`, `/version` equal to the old SHA, 401/201), and succeeded.

**Rollback run `51399455228` — success**: workflow total duration **1 m 5 s**; staging job 12 s, production job 15 s; measured **68.2 seconds** from dispatch to completion. (The new `ebdab88` release was healthy; this was a planned rollback drill from a new release back to the previous SHA-tagged image.)

![Rollback deploy run](screenshots/cicd_lab7_rollback_run.png)

![Rollback production smoke test shows old version SHA](screenshots/cicd_lab7_rollback_prod_smoke.png)

### 3. Pipeline document

`PIPELINE.md` is in the repository root with a Mermaid diagram and stage-by-stage explanation of the whole path from `git push` to production, including where tests, load tests, the container build, secrets and approvals fit.

### 4. AI review of the workflow files

The workflow files (`ci.yml`, `publish.yml`, `deploy.yml`, `loadtest-manual.yml`) were reviewed for security, speed and maintainability. Suggestions and decisions:

| # | Suggestion | Accepted? | Why |
|---|---|---|---|
| 1 | Restrict each workflow to least-privilege `permissions` (`contents: read`, and only `packages: write` in publish) | Accepted | Already applied; limits damage from a compromised step. Default token permissions are often too broad. |
| 2 | Pin every action to a full commit SHA instead of version tags | Not accepted (deferred) | Safer against tag hijacking, but harder to read and update for a lab. The major tags used (`actions/checkout@v7`, `setup-python@v7`, `upload-artifact@v7`, `download-artifact@v8`, `docker/login-action@v4`, `grafana/setup-k6-action@v1`) all ran successfully on GitHub Actions in Dec 2026. Pinning by SHA is the next hardening step. |
| 3 | Add a `concurrency` group to cancel superseded CI runs | Not accepted (deferred) | Saves runner minutes on rapid pushes to the same PR, but adds complexity; this is a single-developer repo. |
| 4 | Cache Docker layers with Buildx `cache-from`/`cache-to` (`type=gha`) | Not accepted (deferred) | Docker builds take ~10–15 s and the layer-cache demo already shows reuse of pip and code layers; not worth extra config here. |
| 5 | Pin `python:3.12-slim` by image digest | Not accepted (deferred) | Reproducibility benefit is small for a lab; `3.12-slim` is kept up to date by Docker Hub. |
| 6 | Keep secrets environment-scoped instead of repository-wide | Accepted | `APP_API_KEY` is defined separately on `staging` and `production`; the production value is only available after approval. `DEMO_SECRET` stays repo-level only because it is a dummy used in the demo step. |
| 7 | Remove the step that echoes `DEMO_SECRET` | Accepted with caveat | The echo is intentional in Lab 6 to prove GitHub masking (`***`) with a non-sensitive dummy value. For a real project the echo would be removed; secrets should never be printed on purpose. |
| 8 | Restrict `workflow_run` deploy so it never runs on a failed or untrusted run | Accepted | `deploy.yml` checks `github.event.workflow_run.conclusion == 'success'`, is limited to `branches: [main]`, does not check out PR code, and runs with read-only permissions. |
| 9 | Add dependency vulnerability scanning | Accepted | Added `pip-audit` job in `ci.yml`; it passes with no known vulnerabilities. This also satisfies Lab 7's pipeline improvement. |
| 10 | Use `if: always()` when uploading artifacts but fail if expected files are missing | Accepted in part | Coverage artifacts use `if-no-files-found: error`; load-test results use `warn` because a threshold failure may leave partial files. |
| 11 | Add `timeout-minutes` to every job | Not accepted (deferred) | Default 6-hour timeout is unlikely to matter on a small repo; a good idea before adding slower jobs. |
| 12 | Use `persist-credentials: false` on `actions/checkout` | Not accepted (deferred) | No job pushes with git, so the default is not exploitable here; would be added with reusable deploy workflows. |
| 13 | Keep test matrix `fail-fast: false` and coverage gate at 80% | Accepted | Shows both Python versions' results even if one fails, and blocks coverage regressions. |
| 14 | Add a `load-test` job to block performance regressions in CI | Accepted | Added after the baseline manual suite showed the problem; it enforces p95/error/check thresholds and fails on the slow code (run `51395879437` failed before the fix). |

### 5. Final reflection (~300 words)

These labs changed how I think about "done". At the start I thought finishing a feature meant the code works on my machine. By the end I had built a pipeline where a change is only done when lint, 61 tests on two Python versions, a coverage gate, a Docker smoke test, a k6 load test and a dependency audit all pass, the image is published with a traceable commit SHA, staging is smoke-tested automatically, and production waits for approval.

AI helped most in the boring, mechanical parts: writing the first version of workflow YAML, pytest cases for edge cases I might have skipped, the Dockerfile, the k6 scripts, and explaining error messages quickly. It also helped me improve tests: when the mutation check showed the old tests still passed with a deliberately broken scoring function, AI suggested exact golden-value assertions, and those caught the bug.

AI misled me in two important ways. First, it was confidently wrong about details: some suggestions used outdated action versions, overly broad permissions, or simple mistakes that only a real run exposed. Second, when I described the workflows it sometimes suggested convenient shortcuts, such as echoing secrets in logs or skipping the approval gate "for testing". That is exactly the kind of thing that looks harmless in a demo and is dangerous in production.

What I would never deploy without reading line by line: anything that handles secrets or permissions (deploy and publish workflows), anything that runs on a trigger receiving untrusted code (pull_request, workflow_run), and anything that changes production. I would also read AI-written tests carefully, because a test that always passes is worse than no test — it gives false confidence. AI is a fast assistant, but the developer still has to verify every command, every permission and every gate. That verification habit is the main thing I am taking from this course.
