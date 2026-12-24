
from bson import ObjectId
from fastapi.testclient import TestClient

import app.routers.keywords as keywords_router
from app.main import app
from app.security import get_current_user


class FakeKeywords:
    def __init__(self):
        self.records = []

    def find_one(self, query):
        for record in self.records:
            matches = True

            for key, value in query.items():
                if isinstance(value, dict):
                    if "$ne" in value and record.get(key) == value["$ne"]:
                        matches = False
                        break
                elif record.get(key) != value:
                    matches = False
                    break

            if matches:
                return record.copy()

        return None

    def insert_one(self, document):
        record = document.copy()
        record["_id"] = ObjectId()

        self.records.append(record)

        class Result:
            inserted_id = record["_id"]

        return Result()

    def update_one(self, query, update):
        record = self.find_one(query)

        if not record:
            class Result:
                matched_count = 0

            return Result()

        for original in self.records:
            if original["_id"] == record["_id"]:
                original.update(update["$set"])
                break

        class Result:
            matched_count = 1

        return Result()


def test_keyword_creation_preserves_original_spelling(monkeypatch):
    fake_keywords = FakeKeywords()

    monkeypatch.setattr(
        keywords_router,
        "keywords",
        fake_keywords,
    )

    user = {
        "_id": ObjectId(),
        "role": "contributor",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    client = TestClient(app)

    response = client.post(
        "/api/keywords",
        json={
            "word": "ፀሐይ",
            "definition": "The Sun.",
        },
    )

    app.dependency_overrides.clear()

    assert response.status_code == 201
    assert response.json()["word"] == "ፀሐይ"
    assert response.json()["normalized_word"] == "ጸሀይ"
    assert response.json()["status"] == "pending"


def test_equivalent_spelling_is_rejected(monkeypatch):
    fake_keywords = FakeKeywords()

    monkeypatch.setattr(
        keywords_router,
        "keywords",
        fake_keywords,
    )

    user = {
        "_id": ObjectId(),
        "role": "contributor",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    client = TestClient(app)

    first_response = client.post(
        "/api/keywords",
        json={
            "word": "ፀሐይ",
            "definition": "The Sun.",
        },
    )

    second_response = client.post(
        "/api/keywords",
        json={
            "word": "ጸሃይ",
            "definition": "The Sun.",
        },
    )

    app.dependency_overrides.clear()

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_a_and_aa_are_distinct_keywords(monkeypatch):
    fake_keywords = FakeKeywords()

    monkeypatch.setattr(
        keywords_router,
        "keywords",
        fake_keywords,
    )

    user = {
        "_id": ObjectId(),
        "role": "contributor",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    client = TestClient(app)

    first_response = client.post(
        "/api/keywords",
        json={
            "word": "አይን",
            "definition": "Eye.",
        },
    )

    second_response = client.post(
        "/api/keywords",
        json={
            "word": "ዓይን",
            "definition": "Eye.",
        },
    )

    app.dependency_overrides.clear()

    assert first_response.status_code == 201
    assert second_response.status_code == 201
