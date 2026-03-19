from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_ai_explain():
    question_response = client.get(
        "/api/v1/quiz/next",
        params={"user_id": "ai-user", "subject": "FSA"},
    )
    question_id = question_response.json()["id"]

    response = client.post(
        "/api/v1/ai/explain",
        json={
            "question_id": question_id,
            "user_answer": "A",
            "context": "User struggles with inventory accounting.",
        },
    )
    assert response.status_code == 200
    assert "AI Genius Explain" in response.json()["explanation"]
