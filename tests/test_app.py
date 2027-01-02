import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client(monkeypatch):
    for activity in activities.values():
        monkeypatch.setitem(activity, "participants", activity["participants"].copy())

    return TestClient(app)


def test_root_redirects_to_activity_page(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location


def test_get_activities_returns_activity_data(client):
    # Arrange
    endpoint = "/activities"

    # Act
    response = client.get(endpoint)

    # Assert
    assert response.status_code == 200
    assert "Chess Club" in response.json()
    assert "participants" in response.json()["Chess Club"]


def test_signup_adds_participant_and_rejects_duplicate(client):
    # Arrange
    email = "test-student@mergington.edu"
    endpoint = "/activities/Chess%20Club/signup"

    # Act
    response = client.post(endpoint, params={"email": email})
    duplicate_response = client.post(endpoint, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]
    assert duplicate_response.status_code == 400


def test_signup_rejects_unknown_activity(client):
    # Arrange
    endpoint = "/activities/Unknown%20Club/signup"
    email = "test-student@mergington.edu"

    # Act
    response = client.post(endpoint, params={"email": email})

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant_and_rejects_missing_participant(client):
    # Arrange
    activity = activities["Chess Club"]
    email = "test-student@mergington.edu"
    activity["participants"].append(email)
    endpoint = "/activities/Chess%20Club/signup"

    # Act
    response = client.delete(endpoint, params={"email": email})
    missing_response = client.delete(endpoint, params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email not in activity["participants"]
    assert missing_response.status_code == 404


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    endpoint = "/activities/Unknown%20Club/signup"
    email = "test-student@mergington.edu"

    # Act
    response = client.delete(endpoint, params={"email": email})

    # Assert
    assert response.status_code == 404
