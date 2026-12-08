import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregistrationTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {
                "description": "Chess",
                "schedule": "Fridays",
                "max_participants": 12,
                "participants": ["first@example.com", "second@example.com"],
            },
            "Art Club": {
                "description": "Art",
                "schedule": "Mondays",
                "max_participants": 10,
                "participants": ["first@example.com"],
            },
        }
        self.activities_patch = patch.dict(activities, self.activities, clear=True)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_selected_registration(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "first@example.com"}
        )
        self.assertEqual(response.status_code, 200)
        result = self.client.get("/activities").json()
        self.assertEqual(result["Chess Club"]["participants"], ["second@example.com"])
        self.assertEqual(result["Art Club"]["participants"], ["first@example.com"])

        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "first@example.com"}
        )
        self.assertEqual(response.status_code, 200)

    def test_unknown_activity_and_unregistered_participant_return_404(self):
        for activity, email in (
            ("Unknown", "first@example.com"),
            ("Chess Club", "missing@example.com"),
        ):
            with self.subTest(activity=activity, email=email):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Chess Club"]["participants"],
            ["first@example.com", "second@example.com"],
        )

    def test_email_is_required(self):
        response = self.client.delete("/activities/Chess%20Club/signup")
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
