import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    test_activities = {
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
    monkeypatch.setattr(app_module, "activities", test_activities)
    with TestClient(app_module.app) as test_client:
        yield test_client
