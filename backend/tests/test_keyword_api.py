import re
from datetime import UTC, datetime

from bson import ObjectId
from fastapi.testclient import TestClient

import app.routers.keywords as keywords_router
from app.main import app
from app.security import get_current_user


class FakeCursor:
    def __init__(self, records):
        self.records = records

    def sort(self, field, direction):
        self.records.sort(
            key=lambda item: item.get(field),
            reverse=direction == -1,
        )
        return self.records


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

    def find(self, query):
        matching_records = []

        for record in self.records:
            matches = True

            for key, value in query.items():
                if isinstance(value, dict) and "$regex" in value:
                    pattern = value["$regex"]
                    flags = (
                        re.IGNORECASE
                        if value.get("$options") == "i"
                        else 0
                    )

                    if not re.search(
                        pattern,
                        record.get(key, ""),
                        flags,
                    ):
                        matches = False
                        break

                elif record.get(key) != value:
                    matches = False
                    break

            if matches:
                matching_records.append(record.copy())

        return FakeCursor(matching_records)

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
        "role": "keyword_collector",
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
        "role": "keyword_collector",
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
        "role": "keyword_collector",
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

def test_keyword_collector_sees_only_own_keywords(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    contributor_id = ObjectId()
    another_user_id = ObjectId()

    now = datetime.now(UTC)

    fake_keywords.records = [
        {
            "_id": ObjectId(),
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "pending",
            "submitted_by": str(contributor_id),
            "created_at": now,
        },
        {
            "_id": ObjectId(),
            "word": "ፀሐይ",
            "normalized_word": "ጸሀይ",
            "definition": "Sun",
            "status": "approved",
            "submitted_by": str(another_user_id),
            "created_at": now,
        },
    ]

    user = {
        "_id": contributor_id,
        "role": "keyword_collector",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    try:
        client = TestClient(app)
        response = client.get("/api/keywords")

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 1
        assert results[0]["word"] == "ሰላም"
        assert results[0]["submitted_by"] == str(contributor_id)

    finally:
        app.dependency_overrides.clear()

def test_collector_sees_only_own_keywords(monkeypatch):

    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    collector_id = ObjectId()
    another_user_id = ObjectId()
    now = datetime.now(UTC)

    fake_keywords.records = [
        {
            "_id": ObjectId(),
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "pending",
            "submitted_by": str(collector_id),
            "created_at": now,
        },
        {
            "_id": ObjectId(),
            "word": "ፀሐይ",
            "normalized_word": "ጸሀይ",
            "definition": "Sun",
            "status": "approved",
            "submitted_by": str(another_user_id),
            "created_at": now,
        },
    ]

    user = {
        "_id": collector_id,
        "role": "collector",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    try:
        client = TestClient(app)
        response = client.get("/api/keywords")

        assert response.status_code == 200

        results = response.json()

        assert len(results) == 1
        assert results[0]["word"] == "ሰላም"
        assert results[0]["submitted_by"] == str(collector_id)

    finally:
        app.dependency_overrides.clear()


def test_coordinator_sees_all_keywords(monkeypatch):
    _test_coordinator_sees_all_keywords(monkeypatch, "keyword_collection_coordinator")


def test_administrator_cannot_view_all_keywords(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    user = {
        "_id": ObjectId(),
        "role": "administrator",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    try:
        client = TestClient(app)
        response = client.get("/api/keywords")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def _test_coordinator_sees_all_keywords(monkeypatch, role):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    now = datetime.now(UTC)

    fake_keywords.records = [
        {
            "_id": ObjectId(),
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "pending",
            "submitted_by": str(ObjectId()),
            "created_at": now,
        },
        {
            "_id": ObjectId(),
            "word": "ፀሐይ",
            "normalized_word": "ጸሀይ",
            "definition": "Sun",
            "status": "approved",
            "submitted_by": str(ObjectId()),
            "created_at": now,
        },
    ]

    user = {
        "_id": ObjectId(),
        "role": role,
    }

    app.dependency_overrides[get_current_user] = lambda: user

    try:
        client = TestClient(app)
        response = client.get("/api/keywords")

        assert response.status_code == 200
        assert len(response.json()) == 2

    finally:
        app.dependency_overrides.clear()


def test_unsupported_role_cannot_view_keywords(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    user = {
        "_id": ObjectId(),
        "role": "unknown",
    }

    app.dependency_overrides[get_current_user] = lambda: user

    try:
        client = TestClient(app)
        response = client.get("/api/keywords")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def test_coordinator_can_approve_pending_keyword(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    keyword_id = ObjectId()
    reviewer_id = ObjectId()

    fake_keywords.records = [
        {
            "_id": keyword_id,
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "pending",
            "submitted_by": str(ObjectId()),
            "created_at": datetime.now(UTC),
        }
    ]

    reviewer = {
        "_id": reviewer_id,
        "role": "keyword_collection_coordinator",
    }

    app.dependency_overrides[get_current_user] = lambda: reviewer

    try:
        client = TestClient(app)

        response = client.patch(
            f"/api/keywords/{keyword_id}/decision",
            json={
                "decision": "approved",
                "comment": "Accepted for manuscript submission.",
            },
        )

        assert response.status_code == 200
        assert fake_keywords.records[0]["status"] == "approved"
        assert fake_keywords.records[0]["decided_by"] == str(reviewer_id)
        assert fake_keywords.records[0]["decision_comment"] == (
            "Accepted for manuscript submission."
        )
        assert "decided_at" in fake_keywords.records[0]

    finally:
        app.dependency_overrides.clear()


def test_administrator_cannot_reject_pending_keyword(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    keyword_id = ObjectId()

    fake_keywords.records = [
        {
            "_id": keyword_id,
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "pending",
            "submitted_by": str(ObjectId()),
            "created_at": datetime.now(UTC),
        }
    ]

    administrator = {
        "_id": ObjectId(),
        "role": "administrator",
    }

    app.dependency_overrides[get_current_user] = lambda: administrator

    try:
        client = TestClient(app)

        response = client.patch(
            f"/api/keywords/{keyword_id}/decision",
            json={
                "decision": "rejected",
                "comment": "Insufficient cultural context.",
            },
        )

        assert response.status_code == 403
        assert fake_keywords.records[0]["status"] == "pending"

    finally:
        app.dependency_overrides.clear()


def test_already_decided_keyword_cannot_be_decided_again(monkeypatch):
    fake_keywords = FakeKeywords()
    monkeypatch.setattr(keywords_router, "keywords", fake_keywords)

    keyword_id = ObjectId()

    fake_keywords.records = [
        {
            "_id": keyword_id,
            "word": "ሰላም",
            "normalized_word": "ሰላም",
            "definition": "Peace",
            "status": "approved",
            "submitted_by": str(ObjectId()),
            "created_at": datetime.now(UTC),
        }
    ]

    reviewer = {
        "_id": ObjectId(),
        "role": "keyword_collection_coordinator",
    }

    app.dependency_overrides[get_current_user] = lambda: reviewer

    try:
        client = TestClient(app)

        response = client.patch(
            f"/api/keywords/{keyword_id}/decision",
            json={
                "decision": "rejected",
                "comment": "Changing the decision.",
            },
        )

        assert response.status_code == 404
        assert fake_keywords.records[0]["status"] == "approved"

    finally:
        app.dependency_overrides.clear()
