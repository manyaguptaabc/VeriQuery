from fastapi.testclient import TestClient

from src.api.main import app
from src.agent import agent as agent_module
from src.api import agent as agent_api


client = TestClient(app)


def test_agent_sql_query(monkeypatch):
    monkeypatch.setattr(
        agent_module,
        "understand_question",
        lambda question: "SQL_QUERY: Business data question"
    )
    monkeypatch.setattr(
        agent_module,
        "execute_sql_tool",
        lambda question: {
            "question": question,
            "sql": "SELECT COUNT(*) FROM analytics.orders_clean LIMIT 100",
            "results": [{"count": 100}]
        }
    )

    result = agent_module.run_agent("Show total orders")

    assert result["capability"] == "SQL_QUERY"
    assert result["status"] == "success"
    assert result["results"] == [{"count": 100}]


def test_agent_general_response(monkeypatch):
    monkeypatch.setattr(
        agent_module,
        "understand_question",
        lambda question: "GENERAL_RESPONSE: Greeting"
    )
    monkeypatch.setattr(
        agent_module,
        "generate_general_response",
        lambda question: "Hello! I am VeriQuery."
    )

    result = agent_module.run_agent("Hello")

    assert result["capability"] == "GENERAL_RESPONSE"
    assert result["status"] == "success"
    assert result["answer"] == "Hello! I am VeriQuery."


def test_agent_clarification(monkeypatch):
    monkeypatch.setattr(
        agent_module,
        "understand_question",
        lambda question: "CLARIFICATION: Incomplete question"
    )

    result = agent_module.run_agent("Show me the best")

    assert result["capability"] == "CLARIFICATION"
    assert result["status"] == "needs_clarification"
    assert "more details" in result["answer"]


def test_agent_rejects_empty_question():
    try:
        agent_module.run_agent("")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "empty" in str(exc).lower()


def test_agent_api_success(monkeypatch):
    monkeypatch.setattr(
        agent_api,
        "run_agent",
        lambda question: {
            "question": question,
            "capability": "GENERAL_RESPONSE",
            "answer": "Hello!",
            "results": [],
            "status": "success"
        }
    )

    response = client.post(
        "/agent/query",
        json={"question": "Hello"}
    )

    assert response.status_code == 200
    assert response.json()["capability"] == "GENERAL_RESPONSE"


def test_agent_api_rejects_short_question():
    response = client.post(
        "/agent/query",
        json={"question": "Hi"}
    )

    assert response.status_code == 422


def test_agent_api_handles_internal_error(monkeypatch):
    def raise_error(question):
        raise RuntimeError("Test error")

    monkeypatch.setattr(agent_api, "run_agent", raise_error)

    response = client.post(
        "/agent/query",
        json={"question": "Hello there"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "Agent could not process the question."
    )
