from bson import ObjectId
from fastapi.testclient import TestClient

from app.main import app
from app.security import get_current_user
from app.services import auth_service


class FakeUsers:
    def __init__(self, records):
        self.records = records

    def find_one(self, query):
        for record in self.records:
            if all(
                record.get(key) == value
                for key, value in query.items()
            ):
                return record.copy()

        return None

    def update_one(self, query, update):
        for record in self.records:
            if all(
                record.get(key) == value
                for key, value in query.items()
            ):
                record.update(update["$set"])

                class Result:
                    matched_count = 1

                return Result()

        class Result:
            matched_count = 0

        return Result()


def setup_test(monkeypatch, user, other_users=None):
    fake_users = FakeUsers([user] + (other_users or []))

    monkeypatch.setattr(
        auth_service,
        "users",
        fake_users
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user
    )

    return TestClient(app), fake_users


def test_user_can_update_own_profile(monkeypatch):
    user_id = ObjectId()

    user = {
        "_id": user_id,
        "full_name": "Old Name",
        "email": "old@example.com",
        "affiliation": "Old University",
        "role": "keyword_collector",
        "is_active": True,
        "password_hash": "unchanged-password-hash",
    }

    client, fake_users = setup_test(monkeypatch, user)

    response = client.put(
        "/api/auth/me",
        json={
            "full_name": "New Name",
            "affiliation": "New University",
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["full_name"] == "New Name"
    assert result["email"] == "old@example.com"
    assert result["affiliation"] == "New University"

    assert result["role"] == "keyword_collector"
    assert result["is_active"] is True

    stored_user = fake_users.find_one({"_id": user_id})

    assert stored_user["email"] == "old@example.com"
    assert stored_user["password_hash"] == "unchanged-password-hash"


def test_user_cannot_change_email(monkeypatch):
    user = {
        "_id": ObjectId(),
        "full_name": "First User",
        "email": "first@example.com",
        "affiliation": None,
        "role": "keyword_collector",
        "is_active": True,
    }

    client, fake_users = setup_test(user=user, monkeypatch=monkeypatch)

    response = client.put(
        "/api/auth/me",
        json={
            "full_name": "First User Updated",
            "email": "new@example.com",
            "affiliation": None,
        },
    )

    assert response.status_code == 422

    stored_user = fake_users.records[0]

    assert stored_user["email"] == "first@example.com"


def test_user_can_remove_affiliation(monkeypatch):
    user = {
        "_id": ObjectId(),
        "full_name": "Test User",
        "email": "test@example.com",
        "affiliation": "Old University",
        "role": "keyword_collector",
        "is_active": True,
    }

    client, fake_users = setup_test(monkeypatch, user)

    response = client.put(
        "/api/auth/me",
        json={
            "full_name": "Test User",
            "affiliation": None,
        },
    )

    assert response.status_code == 200
    assert response.json()["affiliation"] is None
    assert fake_users.records[0]["affiliation"] is None
    assert fake_users.records[0]["email"] == "test@example.com"


def test_invalid_profile_data_is_rejected(monkeypatch):
    user = {
        "_id": ObjectId(),
        "full_name": "Test User",
        "email": "test@example.com",
        "affiliation": None,
        "role": "keyword_collector",
        "is_active": True,
    }

    client, _ = setup_test(monkeypatch, user)

    response = client.put(
        "/api/auth/me",
        json={
            "full_name": "A",
            "affiliation": None,
        },
    )

    assert response.status_code == 422