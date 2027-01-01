from bson import ObjectId
from fastapi.testclient import TestClient

from app.main import app
from app.security import get_current_user, hash_password, verify_password
from app.services import auth_service


class FakeUsers:
    def __init__(self, user):
        self.user = user

    def find_one(self, query):
        if self.user["_id"] == query.get("_id"):
            return self.user.copy()

        return None

    def update_one(self, query, update):
        if self.user["_id"] == query.get("_id"):
            self.user.update(update["$set"])

            class Result:
                matched_count = 1

            return Result()

        class Result:
            matched_count = 0

        return Result()


def setup_test(monkeypatch):
    user = {
        "_id": ObjectId(),
        "full_name": "Test User",
        "email": "test@example.com",
        "affiliation": "Test University",
        "role": "keyword_collector",
        "is_active": True,
        "password_hash": hash_password("OldPassword123"),
    }

    fake_users = FakeUsers(user)

    monkeypatch.setattr(auth_service, "users", fake_users)

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    return TestClient(app), fake_users


def test_user_can_change_password(monkeypatch):
    client, fake_users = setup_test(monkeypatch)

    response = client.put(
        "/api/auth/change-password",
        json={
            "current_password": "OldPassword123",
            "new_password": "NewPassword456",
        },
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Password changed successfully."

    updated_hash = fake_users.user["password_hash"]

    assert verify_password("NewPassword456", updated_hash)
    assert not verify_password("OldPassword123", updated_hash)


def test_incorrect_current_password_is_rejected(monkeypatch):
    client, fake_users = setup_test(monkeypatch)

    original_hash = fake_users.user["password_hash"]

    response = client.put(
        "/api/auth/change-password",
        json={
            "current_password": "WrongPassword",
            "new_password": "NewPassword456",
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Current password is incorrect."
    assert fake_users.user["password_hash"] == original_hash


def test_new_password_must_be_different(monkeypatch):
    client, fake_users = setup_test(monkeypatch)

    original_hash = fake_users.user["password_hash"]

    response = client.put(
        "/api/auth/change-password",
        json={
            "current_password": "OldPassword123",
            "new_password": "OldPassword123",
        },
    )

    assert response.status_code == 400
    assert fake_users.user["password_hash"] == original_hash


def test_short_new_password_is_rejected(monkeypatch):
    client, _ = setup_test(monkeypatch)

    response = client.put(
        "/api/auth/change-password",
        json={
            "current_password": "OldPassword123",
            "new_password": "short",
        },
    )

    assert response.status_code == 422