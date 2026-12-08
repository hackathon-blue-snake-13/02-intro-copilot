import pytest


def test_root_redirects_to_static_page(client):
    # Arrange
    expected_location = "/static/index.html"

    # Act
    response = client.get("/", follow_redirects=False)
    page = client.get(expected_location)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == expected_location
    assert page.status_code == 200
    assert "Mergington High School" in page.text


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected_chess = {
        "description": "Chess",
        "schedule": "Fridays",
        "max_participants": 12,
        "participants": ["first@example.com", "second@example.com"],
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert set(response.json()) == {"Chess Club", "Art Club"}
    assert response.json()["Chess Club"] == expected_chess
    assert response.json()["Art Club"]["participants"] == ["first@example.com"]


def test_signup_updates_the_activity(client):
    # Arrange
    email = "new@example.com"

    # Act
    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    activities = client.get("/activities").json()

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Signed up new@example.com for Chess Club"}
    assert activities["Chess Club"]["participants"] == [
        "first@example.com", "second@example.com", email
    ]


@pytest.mark.parametrize(
    ("path", "params", "status", "detail"),
    [
        (
            "/activities/Chess%20Club/signup",
            {"email": "first@example.com"},
            400,
            "Student already signed up for this activity",
        ),
        ("/activities/Unknown/signup", {"email": "new@example.com"}, 404, "Activity not found"),
        ("/activities/Chess%20Club/signup", {}, 422, None),
    ],
)
def test_failed_signup_does_not_change_participants(client, path, params, status, detail):
    # Arrange
    expected_participants = ["first@example.com", "second@example.com"]

    # Act
    response = client.post(path, params=params)
    activities = client.get("/activities").json()

    # Assert
    assert response.status_code == status
    if detail is not None:
        assert response.json()["detail"] == detail
    assert activities["Chess Club"]["participants"] == expected_participants
