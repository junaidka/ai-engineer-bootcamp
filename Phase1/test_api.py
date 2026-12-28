import pytest
from fastapi.testclient import TestClient

import api
from api import app, get_client
from chat_service import calculate_cost
from test_chat_service import FakeClient, FailingClient

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state():
    """Runs around every test: start with no sessions, end with no overrides."""
    api.sessions.clear()
    yield
    app.dependency_overrides.clear()


def use_model(fake):
    """Make /chat use a fake model instead of AWS."""
    app.dependency_overrides[get_client] = lambda: fake


def test_health_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_returns_reply_tokens_and_cost():
    use_model(FakeClient(reply_text="Hi Junaid!", input_tokens=100, output_tokens=20))

    response = client.post("/chat", json={"session_id": "s1", "message": "Hello"})

    assert response.status_code == 200
    body = response.json()
    assert body["reply"] == "Hi Junaid!"
    assert body["input_tokens"] == 100
    assert body["output_tokens"] == 20
    assert body["cost_usd"] == pytest.approx(calculate_cost(100, 20))


def test_chat_keeps_separate_history_per_session():
    use_model(FakeClient())

    client.post("/chat", json={"session_id": "s1", "message": "My name is Junaid"})
    client.post("/chat", json={"session_id": "s1", "message": "What is my name?"})
    client.post("/chat", json={"session_id": "s2", "message": "Hello"})

    assert len(api.sessions["s1"]) == 4   # 2 questions + 2 replies
    assert len(api.sessions["s2"]) == 2   # a different user, own history


def test_chat_returns_502_when_model_fails():
    use_model(FailingClient())

    response = client.post("/chat", json={"session_id": "s1", "message": "Hello"})

    assert response.status_code == 502
    assert api.sessions["s1"] == []       # the failed message was removed

def test_chat_rejects_empty_session_id_or_message():
    use_model(FakeClient())

    response = client.post("/chat", json={"session_id": "", "message": "Hello"})
    assert response.status_code == 422

    response = client.post("/chat", json={"session_id": "s1", "message": ""})
    assert response.status_code == 422