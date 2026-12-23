"""Task API — a small Flask service used for the CI/CD labs.

Endpoints
---------
GET    /health                 health probe (also reports environment name)
GET    /version                version of the running image (commit SHA in Docker)
GET    /tasks                  list all tasks
POST   /tasks                  create a task
GET    /tasks/<task_id>        get one task
PATCH  /tasks/<task_id>        update a task
DELETE /tasks/<task_id>        delete a task
GET    /tasks/stats            aggregate statistics

If APP_API_KEY is set (environment variable), write endpoints require the
X-API-Key header. The key value is never returned in any response.
"""

from __future__ import annotations

import hmac
import json
import os
import threading
from typing import Any

from flask import Flask, jsonify, request

ALLOWED_PRIORITIES = ("low", "medium", "high")
MAX_TITLE_LENGTH = 120
DEFAULT_SEED_TASKS = 0
WEIGHT_ITERATIONS = 6000

# In-memory task store with a lock for multi-threaded access.
_TASKS: dict[int, dict[str, Any]] = {}
_NEXT_ID = 1
_LOCK = threading.RLock()


def reset_store(seed: int = 0) -> None:
    """Clear all tasks. Used by tests and by the seed helper."""
    global _TASKS, _NEXT_ID
    with _LOCK:
        _TASKS = {}
        _NEXT_ID = 1
    for i in range(seed):
        create_task_record(
            {
                "title": f"Sample task {i + 1}",
                "priority": ALLOWED_PRIORITIES[i % len(ALLOWED_PRIORITIES)],
                "done": i % 3 == 0,
            }
        )


def list_task_records() -> list[dict[str, Any]]:
    with _LOCK:
        return [dict(_TASKS[key]) for key in sorted(_TASKS)]


def get_task_record(task_id: int) -> dict[str, Any] | None:
    with _LOCK:
        task = _TASKS.get(task_id)
        return dict(task) if task is not None else None


def create_task_record(data: dict[str, Any]) -> dict[str, Any]:
    global _NEXT_ID
    with _LOCK:
        task = {
            "id": _NEXT_ID,
            "title": data["title"],
            "priority": data.get("priority", "medium"),
            "done": bool(data.get("done", False)),
        }
        _TASKS[_NEXT_ID] = task
        _NEXT_ID += 1
        return dict(task)


def update_task_record(task_id: int, changes: dict[str, Any]) -> dict[str, Any] | None:
    with _LOCK:
        task = _TASKS.get(task_id)
        if task is None:
            return None
        task.update(changes)
        return dict(task)


def delete_task_record(task_id: int) -> bool:
    with _LOCK:
        return _TASKS.pop(task_id, None) is not None


def _weighted_score(task: dict[str, Any]) -> int:
    """Weighted task score, computed in O(1) instead of looping 6000 times.

    The term (i * weight + task_id) % 17 repeats every 17 iterations because
    weight is 1, 2 or 3 — none shares a factor with the prime 17. Each block of
    17 therefore visits every residue 0..16 once and sums to 136.
    """
    weight = {"high": 3, "medium": 2, "low": 1}[task["priority"]]
    full_blocks, remainder = divmod(WEIGHT_ITERATIONS, 17)
    acc = full_blocks * 136
    for i in range(remainder):
        acc += (i * weight + task["id"]) % 17
    return acc % 1000


def compute_stats() -> dict[str, Any]:
    """Aggregate stats over all tasks. Recomputes everything on every call."""
    tasks = list_task_records()
    by_priority = {p: 0 for p in ALLOWED_PRIORITIES}
    score = 0
    for task in tasks:
        by_priority[task["priority"]] += 1
        score += _weighted_score(task)
    return {
        "total": len(tasks),
        "done": sum(1 for t in tasks if t["done"]),
        "open": sum(1 for t in tasks if not t["done"]),
        "by_priority": by_priority,
        "weighted_score": score,
    }


def _validate_title(value: Any) -> tuple[str | None, str | None]:
    if not isinstance(value, str):
        return None, "title is required and must be a string"
    title = value.strip()
    if not title:
        return None, "title must not be empty"
    if len(title) > MAX_TITLE_LENGTH:
        return None, f"title must be at most {MAX_TITLE_LENGTH} characters"
    return title, None


def _validate_priority(value: Any) -> tuple[str | None, str | None]:
    if not isinstance(value, str) or value not in ALLOWED_PRIORITIES:
        return None, "priority must be one of: low, medium, high"
    return value, None


def _validate_done(value: Any) -> tuple[bool | None, str | None]:
    if not isinstance(value, bool):
        return None, "done must be a boolean"
    return value, None


def create_app(config: dict[str, Any] | None = None) -> Flask:
    app = Flask(__name__)

    app.config.update(
        API_KEY=os.environ.get("APP_API_KEY", ""),
        ENVIRONMENT=os.environ.get("APP_ENV", "development"),
        APP_VERSION=os.environ.get("APP_VERSION", "dev"),
        SEED_TASKS=int(os.environ.get("SEED_TASKS", DEFAULT_SEED_TASKS)),
    )
    if config:
        app.config.update(config)

    reset_store(seed=int(app.config.get("SEED_TASKS") or 0))

    def api_key_ok() -> bool:
        expected = app.config.get("API_KEY") or ""
        if not expected:
            return True
        provided = request.headers.get("X-API-Key", "")
        return hmac.compare_digest(str(provided), str(expected))

    def require_api_key():
        if not api_key_ok():
            return jsonify({"error": "missing or invalid X-API-Key header"}), 401
        return None

    def parse_json_object():
        """Parse the request body as JSON and return a consistent JSON error."""
        try:
            data = json.loads(request.get_data(as_text=True) or "")
        except (ValueError, TypeError):
            return None, (jsonify({"error": "request body must be valid JSON"}), 400)
        if not isinstance(data, dict):
            return None, (jsonify({"error": "request body must be a JSON object"}), 400)
        return data, None

    @app.get("/health")
    def health():
        return jsonify(
            {
                "status": "ok",
                "environment": app.config["ENVIRONMENT"],
                "api_key_configured": bool(app.config.get("API_KEY")),
            }
        )

    @app.get("/version")
    def version():
        return jsonify({"version": app.config["APP_VERSION"]})

    @app.get("/tasks")
    def list_tasks():
        priority = request.args.get("priority")
        if priority is not None:
            priority, error = _validate_priority(priority)
            if error:
                return jsonify({"error": error}), 400
        tasks = list_task_records()
        if priority is not None:
            tasks = [t for t in tasks if t["priority"] == priority]
        return jsonify({"count": len(tasks), "tasks": tasks})

    @app.post("/tasks")
    def create_task():
        denied = require_api_key()
        if denied:
            return denied
        data, error_response = parse_json_object()
        if error_response:
            return error_response
        title, error = _validate_title(data.get("title"))
        if error:
            return jsonify({"error": error}), 400
        priority, error = _validate_priority(data.get("priority", "medium"))
        if error:
            return jsonify({"error": error}), 400
        done = data.get("done", False)
        if not isinstance(done, bool):
            return jsonify({"error": "done must be a boolean"}), 400
        task = create_task_record({"title": title, "priority": priority, "done": done})
        return jsonify(task), 201

    @app.get("/tasks/search")
    def search_tasks():
        query = (request.args.get("q") or "").strip()
        if not query:
            return jsonify({"error": "query parameter q is required"}), 400
        needle = query.lower()
        matches = [t for t in list_task_records() if needle in t["title"].lower()]
        return jsonify({"count": len(matches), "tasks": matches, "query": query})

    @app.get("/tasks/<int:task_id>")
    def get_task(task_id: int):
        task = get_task_record(task_id)
        if task is None:
            return jsonify({"error": "task not found"}), 404
        return jsonify(task)

    @app.patch("/tasks/<int:task_id>")
    def patch_task(task_id: int):
        denied = require_api_key()
        if denied:
            return denied
        if get_task_record(task_id) is None:
            return jsonify({"error": "task not found"}), 404
        data, error_response = parse_json_object()
        if error_response:
            return error_response
        changes: dict[str, Any] = {}
        if "title" in data:
            title, error = _validate_title(data["title"])
            if error:
                return jsonify({"error": error}), 400
            changes["title"] = title
        if "priority" in data:
            priority, error = _validate_priority(data["priority"])
            if error:
                return jsonify({"error": error}), 400
            changes["priority"] = priority
        if "done" in data:
            done, error = _validate_done(data["done"])
            if error:
                return jsonify({"error": error}), 400
            changes["done"] = done
        if not changes:
            return jsonify({"error": "no valid fields to update"}), 400
        task = update_task_record(task_id, changes)
        if task is None:
            return jsonify({"error": "task not found"}), 404
        return jsonify(task)

    @app.post("/tasks/<int:task_id>/toggle")
    def toggle_task(task_id: int):
        denied = require_api_key()
        if denied:
            return denied
        existing = get_task_record(task_id)
        if existing is None:
            return jsonify({"error": "task not found"}), 404
        task = update_task_record(task_id, {"done": not existing["done"]})
        if task is None:
            return jsonify({"error": "task not found"}), 404
        return jsonify(task)

    @app.delete("/tasks/<int:task_id>")
    def delete_task(task_id: int):
        denied = require_api_key()
        if denied:
            return denied
        if not delete_task_record(task_id):
            return jsonify({"error": "task not found"}), 404
        return "", 204

    @app.get("/tasks/stats")
    def task_stats():
        return jsonify(compute_stats())

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
