"""Backend tests for the Mergington High School activities API.

Tests follow the AAA (Arrange-Act-Assert) pattern.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_get_activities_returns_all_activities():
    # Arrange
    # (client is ready, no extra setup needed)

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    activities = response.json()
    assert "Chess Club" in activities
    assert "Basketball Team" in activities
    assert len(activities) >= 9


def test_signup_for_activity_adds_participant():
    # Arrange
    email = "newstudent@mergington.edu"

    # Act
    response = client.post(
        "/activities/Chess Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]


def test_signup_twice_is_rejected():
    # Arrange
    email = "duplicate@mergington.edu"
    client.post("/activities/Art Studio/signup", params={"email": email})

    # Act
    response = client.post(
        "/activities/Art Studio/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up"


def test_signup_for_unknown_activity_returns_404():
    # Arrange
    email = "ghost@mergington.edu"

    # Act
    response = client.post(
        "/activities/Underwater Basket Weaving/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant():
    # Arrange
    email = "leaving@mergington.edu"
    client.post("/activities/Debate Team/signup", params={"email": email})

    # Act
    response = client.delete(
        "/activities/Debate Team/unregister", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    activities = client.get("/activities").json()
    assert email not in activities["Debate Team"]["participants"]
