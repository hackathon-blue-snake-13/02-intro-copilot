import pytest


def test_unregister_removes_only_the_selected_registration(client):
    # Arrange
    email = "first@example.com"

    # Act
    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 200
    assert activities["Chess Club"]["participants"] == ["second@example.com"]
    assert activities["Art Club"]["participants"] == [email]


def test_removed_participant_can_register_again(client):
    # Arrange
    email = "first@example.com"
    deletion = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    activities = client.get("/activities").json()

    # Assert
    assert deletion.status_code == 200
    assert response.status_code == 200
    assert activities["Chess Club"]["participants"] == ["second@example.com", email]


@pytest.mark.parametrize(
    ("activity", "email"),
    [("Unknown", "first@example.com"), ("Chess Club", "missing@example.com")],
)
def test_unregister_unknown_activity_or_participant(client, activity, email):
    # Arrange
    expected_participants = ["first@example.com", "second@example.com"]

    # Act
    response = client.delete(f"/activities/{activity}/signup", params={"email": email})
    activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 404
    assert activities["Chess Club"]["participants"] == expected_participants


def test_unregister_requires_email(client):
    # Arrange
    path = "/activities/Chess%20Club/signup"

    # Act
    response = client.delete(path)
    activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == [
        "first@example.com", "second@example.com"
    ]
