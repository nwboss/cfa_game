from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_get_next_quiz():
    response = client.get("/api/v1/quiz/next", params={"user_id": "test-user"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["subject"] == "FSA"
    assert "A" in payload["options"]


def test_submit_quiz_answer():
    next_question = client.get(
        "/api/v1/quiz/next",
        params={"user_id": "submit-user", "subject": "FSA"},
    )
    question_id = next_question.json()["id"]

    response = client.post(
        "/api/v1/quiz/submit",
        json={
            "question_id": question_id,
            "user_id": "submit-user",
            "user_answer": "B",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["is_correct"] is True
    assert payload["xp_gained"] > 0
    assert payload["gold_gained"] > 0


def test_game_dashboard():
    client.post(
        "/api/v1/quiz/submit",
        json={
            "question_id": client.get(
                "/api/v1/quiz/next",
                params={"user_id": "dashboard-user", "subject": "Ethics"},
            ).json()["id"],
            "user_id": "dashboard-user",
            "user_answer": "B",
        },
    )

    response = client.get("/api/v1/game/dashboard", params={"user_id": "dashboard-user"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["profile"]["total_answered"] >= 1
    assert any(subject["key"] == "Ethics" for subject in payload["subjects"])
