"""Tests for the Task API (normal, edge and error cases)."""

from __future__ import annotations

import pytest

import app as task_app
from app import create_app


@pytest.fixture()
def client():
    app = create_app({"TESTING": True, "API_KEY": "", "ENVIRONMENT": "testing", "SEED_TASKS": 0})
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture()
def seeded_client():
    app = create_app({"TESTING": True, "API_KEY": "", "SEED_TASKS": 5})
    with app.test_client() as test_client:
        yield test_client


def make_task(client, **overrides):
    payload = {"title": "Write lab report"}
    payload.update(overrides)
    return client.post("/tasks", json=payload)


# ---------------------------------------------------------------------------
# Health and version
# ---------------------------------------------------------------------------


def test_health_ok(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {
        "status": "ok",
        "environment": "testing",
        "api_key_configured": False,
    }


def test_version(client):
    res = client.get("/version")
    assert res.status_code == 200
    assert res.get_json() == {"version": "dev"}


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------


def test_create_task_defaults(client):
    res = make_task(client)
    assert res.status_code == 201
    task = res.get_json()
    assert task == {"id": 1, "title": "Write lab report", "priority": "medium", "done": False}


def test_create_task_all_fields_and_trim_title(client):
    res = make_task(client, title="  Buy milk  ", priority="high", done=True)
    assert res.status_code == 201
    assert res.get_json() == {"id": 1, "title": "Buy milk", "priority": "high", "done": True}


def test_create_task_ids_increment(client):
    first = make_task(client).get_json()
    second = make_task(client, title="Second").get_json()
    assert (first["id"], second["id"]) == (1, 2)


@pytest.mark.parametrize(
    "payload, expected_error",
    [
        ({}, "title is required"),
        ({"title": ""}, "title must not be empty"),
        ({"title": "   "}, "title must not be empty"),
        ({"title": 123}, "title is required and must be a string"),
        ({"title": None}, "title is required and must be a string"),
        ({"title": "x" * 121}, "at most 120 characters"),
        ({"title": "ok", "priority": "urgent"}, "priority must be one of"),
        ({"title": "ok", "priority": "HIGH"}, "priority must be one of"),
        ({"title": "ok", "priority": 2}, "priority must be one of"),
        ({"title": "ok", "done": "yes"}, "done must be a boolean"),
        ({"title": "ok", "done": 1}, "done must be a boolean"),
    ],
)
def test_create_task_invalid_input(client, payload, expected_error):
    res = client.post("/tasks", json=payload)
    assert res.status_code == 400
    assert expected_error in res.get_json()["error"]


def test_create_task_title_at_max_length_is_accepted(client):
    res = make_task(client, title="x" * 120)
    assert res.status_code == 201
    assert len(res.get_json()["title"]) == 120


def test_create_task_malformed_json_returns_json_error(client):
    res = client.post("/tasks", data="{bad", content_type="application/json")
    assert res.status_code == 400
    assert res.get_json() == {"error": "request body must be valid JSON"}


def test_create_task_empty_body_returns_json_error(client):
    res = client.post("/tasks", data="", content_type="application/json")
    assert res.status_code == 400
    assert res.get_json()["error"] == "request body must be valid JSON"


def test_create_task_json_array_is_rejected(client):
    res = client.post("/tasks", json=["not", "an", "object"])
    assert res.status_code == 400
    assert res.get_json() == {"error": "request body must be a JSON object"}


def test_create_task_special_characters_allowed(client):
    title = 'Fix <script>alert("x")</script> & "quotes" — 100%'
    res = make_task(client, title=title)
    assert res.status_code == 201
    assert res.get_json()["title"] == title


# ---------------------------------------------------------------------------
# List, get, filter
# ---------------------------------------------------------------------------


def test_list_tasks_empty(client):
    res = client.get("/tasks")
    assert res.status_code == 200
    assert res.get_json() == {"count": 0, "tasks": []}


def test_list_tasks_returns_all(client):
    make_task(client, title="One")
    make_task(client, title="Two", priority="low")
    res = client.get("/tasks")
    assert res.status_code == 200
    body = res.get_json()
    assert body["count"] == 2
    assert [t["title"] for t in body["tasks"]] == ["One", "Two"]


def test_filter_tasks_by_priority(seeded_client):
    res = seeded_client.get("/tasks?priority=high")
    assert res.status_code == 200
    body = res.get_json()
    assert body["count"] == 1
    assert body["tasks"][0]["priority"] == "high"


def test_filter_tasks_invalid_priority_returns_400(client):
    make_task(client)
    res = client.get("/tasks?priority=urgent")
    assert res.status_code == 400
    assert "priority must be one of" in res.get_json()["error"]


def test_get_task_by_id(client):
    created = make_task(client).get_json()
    res = client.get(f"/tasks/{created['id']}")
    assert res.status_code == 200
    assert res.get_json() == created


def test_get_missing_task_returns_404(client):
    res = client.get("/tasks/999")
    assert res.status_code == 404
    assert res.get_json() == {"error": "task not found"}


def test_get_task_huge_id_returns_404(client):
    res = client.get("/tasks/999999999999")
    assert res.status_code == 404


def test_unknown_route_returns_404(client):
    res = client.get("/does-not-exist")
    assert res.status_code == 404


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------


def test_patch_task_title_priority_done(client):
    task_id = make_task(client).get_json()["id"]
    res = client.patch(
        f"/tasks/{task_id}", json={"title": "Updated", "priority": "high", "done": True}
    )
    assert res.status_code == 200
    assert res.get_json() == {
        "id": task_id,
        "title": "Updated",
        "priority": "high",
        "done": True,
    }


def test_patch_task_single_field(client):
    task_id = make_task(client).get_json()["id"]
    res = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert res.status_code == 200
    assert res.get_json()["done"] is True
    assert res.get_json()["title"] == "Write lab report"


def test_patch_missing_task_returns_404(client):
    res = client.patch("/tasks/12345", json={"done": True})
    assert res.status_code == 404
    assert res.get_json() == {"error": "task not found"}


@pytest.mark.parametrize(
    "payload, expected_error",
    [
        ({}, "no valid fields to update"),
        ({"title": ""}, "title must not be empty"),
        ({"title": "y" * 121}, "at most 120 characters"),
        ({"priority": "urgent"}, "priority must be one of"),
        ({"done": "nope"}, "done must be a boolean"),
    ],
)
def test_patch_task_invalid_input(client, payload, expected_error):
    task_id = make_task(client).get_json()["id"]
    res = client.patch(f"/tasks/{task_id}", json=payload)
    assert res.status_code == 400
    assert expected_error in res.get_json()["error"]


def test_patch_task_malformed_json(client):
    task_id = make_task(client).get_json()["id"]
    res = client.patch(f"/tasks/{task_id}", data="not-json", content_type="application/json")
    assert res.status_code == 400
    assert res.get_json()["error"] == "request body must be valid JSON"


def test_patch_task_json_array_rejected(client):
    task_id = make_task(client).get_json()["id"]
    res = client.patch(f"/tasks/{task_id}", json=[1, 2])
    assert res.status_code == 400
    assert res.get_json()["error"] == "request body must be a JSON object"


# ---------------------------------------------------------------------------
# Toggle
# ---------------------------------------------------------------------------


def test_toggle_flips_done_flag_both_ways(client):
    task_id = make_task(client, done=False).get_json()["id"]
    first = client.post(f"/tasks/{task_id}/toggle")
    assert first.status_code == 200
    assert first.get_json()["done"] is True
    second = client.post(f"/tasks/{task_id}/toggle")
    assert second.status_code == 200
    assert second.get_json()["done"] is False
    assert client.get(f"/tasks/{task_id}").get_json()["done"] is False


def test_toggle_missing_task_returns_404(client):
    res = client.post("/tasks/424242/toggle")
    assert res.status_code == 404
    assert res.get_json() == {"error": "task not found"}


def test_toggle_requires_api_key_when_configured(secured_client):
    headers = {"X-API-Key": "test-secret-key"}
    task_id = secured_client.post(
        "/tasks", json={"title": "Protected"}, headers=headers
    ).get_json()["id"]
    assert secured_client.post(f"/tasks/{task_id}/toggle").status_code == 401
    res = secured_client.post(f"/tasks/{task_id}/toggle", headers=headers)
    assert res.status_code == 200
    assert res.get_json()["done"] is True


# ---------------------------------------------------------------------------
# Delete
# ---------------------------------------------------------------------------


def test_delete_task_then_get_returns_404(client):
    task_id = make_task(client).get_json()["id"]
    res = client.delete(f"/tasks/{task_id}")
    assert res.status_code == 204
    assert res.data == b""
    assert client.get(f"/tasks/{task_id}").status_code == 404


def test_delete_missing_task_returns_404(client):
    res = client.delete("/tasks/777")
    assert res.status_code == 404
    assert res.get_json() == {"error": "task not found"}


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------


def test_search_case_insensitive(client):
    make_task(client, title="Finish the LAB report")
    make_task(client, title="Buy groceries")
    res = client.get("/tasks/search?q=lab")
    assert res.status_code == 200
    body = res.get_json()
    assert body["count"] == 1
    assert body["tasks"][0]["title"] == "Finish the LAB report"


def test_search_no_matches_returns_empty_list(client):
    make_task(client, title="One")
    res = client.get("/tasks/search?q=zzz")
    assert res.status_code == 200
    assert res.get_json()["count"] == 0
    assert res.get_json()["tasks"] == []


def test_search_special_regex_characters_are_literal(client):
    make_task(client, title="Discount 100% [today]")
    res = client.get("/tasks/search?q=100%25")
    assert res.status_code == 200
    assert res.get_json()["count"] == 1
    res = client.get("/tasks/search?q=.*")
    assert res.status_code == 200
    assert res.get_json()["count"] == 0


@pytest.mark.parametrize("query", ["/tasks/search", "/tasks/search?q=", "/tasks/search?q=%20%20"])
def test_search_requires_non_empty_query(client, query):
    res = client.get(query)
    assert res.status_code == 400
    assert res.get_json() == {"error": "query parameter q is required"}


# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------


def test_stats_empty_store(client):
    res = client.get("/tasks/stats")
    assert res.status_code == 200
    assert res.get_json() == {
        "total": 0,
        "done": 0,
        "open": 0,
        "by_priority": {"low": 0, "medium": 0, "high": 0},
        "weighted_score": 0,
    }


def test_stats_counts_seeded_tasks(seeded_client):
    res = seeded_client.get("/tasks/stats")
    assert res.status_code == 200
    stats = res.get_json()
    assert stats["total"] == 5
    assert stats["done"] + stats["open"] == 5
    assert sum(stats["by_priority"].values()) == 5
    assert stats["by_priority"] == {"low": 2, "medium": 2, "high": 1}
    assert isinstance(stats["weighted_score"], int)


def test_stats_exact_values_for_seeded_tasks(seeded_client):
    """Golden values: catches a mutation that breaks the scoring calculation."""
    res = seeded_client.get("/tasks/stats")
    assert res.status_code == 200
    assert res.get_json() == {
        "total": 5,
        "done": 2,
        "open": 3,
        "by_priority": {"low": 2, "medium": 2, "high": 1},
        "weighted_score": 34,
    }


def test_stats_changes_after_creating_and_deleting_tasks(client):
    first = client.get("/tasks/stats").get_json()
    task_id = make_task(client, priority="high").get_json()["id"]
    second = client.get("/tasks/stats").get_json()
    assert second["total"] == first["total"] + 1
    assert second["open"] == first["open"] + 1
    assert second["by_priority"]["high"] == first["by_priority"]["high"] + 1
    assert second["weighted_score"] != first["weighted_score"]
    client.delete(f"/tasks/{task_id}")
    third = client.get("/tasks/stats").get_json()
    assert third == first


def test_reset_store_is_clean_between_tests():
    task_app.reset_store(seed=0)
    assert task_app.list_task_records() == []


# ---------------------------------------------------------------------------
# API key authentication
# ---------------------------------------------------------------------------


@pytest.fixture()
def secured_client():
    app = create_app({"TESTING": True, "API_KEY": "test-secret-key", "ENVIRONMENT": "testing"})
    with app.test_client() as test_client:
        yield test_client


def test_health_reports_key_configured_without_leaking_it(secured_client):
    res = secured_client.get("/health")
    assert res.status_code == 200
    body = res.get_json()
    assert body["api_key_configured"] is True
    assert "test-secret-key" not in res.get_data(as_text=True)


def test_reads_do_not_need_api_key(secured_client):
    assert secured_client.get("/tasks").status_code == 200
    assert secured_client.get("/tasks/stats").status_code == 200
    assert secured_client.get("/version").status_code == 200


def test_create_without_key_returns_401(secured_client):
    res = secured_client.post("/tasks", json={"title": "Blocked"})
    assert res.status_code == 401
    assert res.get_json() == {"error": "missing or invalid X-API-Key header"}


def test_create_with_wrong_key_returns_401(secured_client):
    res = secured_client.post(
        "/tasks", json={"title": "Blocked"}, headers={"X-API-Key": "wrong-key"}
    )
    assert res.status_code == 401


def test_create_with_correct_key_returns_201(secured_client):
    res = secured_client.post(
        "/tasks", json={"title": "Allowed"}, headers={"X-API-Key": "test-secret-key"}
    )
    assert res.status_code == 201


def test_patch_and_delete_require_key(secured_client):
    headers = {"X-API-Key": "test-secret-key"}
    task_id = secured_client.post("/tasks", json={"title": "One"}, headers=headers).get_json()["id"]
    assert secured_client.patch(f"/tasks/{task_id}", json={"done": True}).status_code == 401
    assert secured_client.delete(f"/tasks/{task_id}").status_code == 401
    assert (
        secured_client.patch(f"/tasks/{task_id}", json={"done": True}, headers=headers).status_code
        == 200
    )
    assert secured_client.delete(f"/tasks/{task_id}", headers=headers).status_code == 204
