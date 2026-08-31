"""
Tests for the Senior Design starter app.

These check the original app behavior plus my
conversation history feature :)
"""

import os
import sys

import pytest

sys.path.insert(
    0,
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        # starting each test with a fresh convo :)
        test_client.post("/api/reset")
        yield test_client


def test_index_loads(client):
    response = client.get("/")

    assert response.status_code == 200


def test_chat_requires_message(client):
    response = client.post("/api/chat", json={})

    assert response.status_code == 400


def test_chat_returns_reply(client):
    response = client.post(
        "/api/chat",
        json={"message": "hello"},
    )

    assert response.status_code == 200

    data = response.get_json()

    assert "reply" in data
    assert "hello" in data["reply"]


def test_history_starts_empty(client):
    # no mystery messages pls >.<
    response = client.get("/api/history")

    assert response.status_code == 200
    assert response.get_json()["history"] == []


def test_history_saves_full_conversation(client):
    # giving the convo a lil history :3
    client.post(
        "/api/chat",
        json={"message": "hello"},
    )

    client.post(
        "/api/chat",
        json={"message": "how are you?"},
    )

    response = client.get("/api/history")
    history = response.get_json()["history"]

    # 2 user messages + 2 assistant replies :)
    assert len(history) == 4

    assert history[0]["role"] == "user"
    assert history[0]["content"] == "hello"

    assert history[1]["role"] == "assistant"

    assert history[2]["role"] == "user"
    assert history[2]["content"] == "how are you?"

    assert history[3]["role"] == "assistant"


def test_separate_sessions_have_separate_history():
    # different browser session = different convo :)
    with app.test_client() as first_client:
        first_client.post(
            "/api/chat",
            json={"message": "first session"},
        )

        first_history = first_client.get(
            "/api/history"
        ).get_json()["history"]

        assert len(first_history) == 2

    with app.test_client() as second_client:
        second_history = second_client.get(
            "/api/history"
        ).get_json()["history"]

        assert second_history == []


def test_reset_clears_conversation(client):
    client.post(
        "/api/chat",
        json={"message": "hello"},
    )

    history_before = client.get(
        "/api/history"
    ).get_json()["history"]

    assert len(history_before) > 0

    # bye bye conversation >.<
    response = client.post("/api/reset")

    assert response.status_code == 200

    history_after = client.get(
        "/api/history"
    ).get_json()["history"]

    assert history_after == []