from datetime import UTC, datetime

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient

import app.routers.reservations as reservations_router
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


class FakeCollection:
    def __init__(self, records=None):
        self.records = records or []

    def find_one(self, query):
        for record in self.records:
            if all(record.get(key) == value for key, value in query.items()):
                return record.copy()
        return None

    def find(self, query):
        matching = [
            record.copy()
            for record in self.records
            if all(record.get(key) == value for key, value in query.items())
        ]
        return FakeCursor(matching)

    def insert_one(self, document):
        record = document.copy()
        record["_id"] = ObjectId()
        self.records.append(record)

        class Result:
            inserted_id = record["_id"]

        return Result()


def setup_test(monkeypatch, user, keyword_records=None, reservation_records=None):
    fake_keywords = FakeCollection(keyword_records)
    fake_reservations = FakeCollection(reservation_records)

    monkeypatch.setattr(reservations_router, "keywords", fake_keywords)
    monkeypatch.setattr(reservations_router, "reservations", fake_reservations)

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    return TestClient(app), fake_reservations


def test_writer_can_reserve_approved_keyword(monkeypatch):
    user_id = ObjectId()
    keyword_id = ObjectId()

    client, fake_reservations = setup_test(
        monkeypatch,
        {"_id": user_id, "role": "manuscript_writer"},
        keyword_records=[
            {
                "_id": keyword_id,
                "word": "ዓይን",
                "status": "approved",
            }
        ],
    )

    response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )

    assert response.status_code == 201
    result = response.json()

    assert result["keyword_id"] == str(keyword_id)
    assert result["writer_id"] == str(user_id)
    assert result["status"] == "active"
    assert len(fake_reservations.records) == 1


def test_writer_can_reserve_multiple_keywords(monkeypatch):
    keyword_id_1 = ObjectId()
    keyword_id_2 = ObjectId()

    client, fake_reservations = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
        keyword_records=[
            {"_id": keyword_id_1, "status": "approved"},
            {"_id": keyword_id_2, "status": "approved"},
        ],
    )

    response_1 = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id_1)},
    )
    response_2 = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id_2)},
    )

    assert response_1.status_code == 201
    assert response_2.status_code == 201
    assert len(fake_reservations.records) == 2


def test_writer_cannot_reserve_same_keyword_twice(monkeypatch):
    user_id = ObjectId()
    keyword_id = ObjectId()

    client, _ = setup_test(
        monkeypatch,
        {"_id": user_id, "role": "manuscript_writer"},
        keyword_records=[
            {"_id": keyword_id, "status": "approved"},
        ],
    )

    first_response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )
    second_response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_another_writer_cannot_reserve_reserved_keyword(monkeypatch):
    keyword_id = ObjectId()
    another_writer_id = ObjectId()

    client, _ = setup_test(
        monkeypatch,
        {"_id": another_writer_id, "role": "manuscript_writer"},
        keyword_records=[
            {"_id": keyword_id, "status": "approved"},
        ],
        reservation_records=[
            {
                "_id": ObjectId(),
                "keyword_id": keyword_id,
                "writer_id": ObjectId(),
                "reserved_at": datetime.now(UTC),
                "status": "active",
            }
        ],
    )

    response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )

    assert response.status_code == 409


def test_unapproved_keyword_cannot_be_reserved(monkeypatch):
    keyword_id = ObjectId()

    client, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
        keyword_records=[
            {"_id": keyword_id, "status": "pending"},
        ],
    )

    response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )

    assert response.status_code == 404


def test_invalid_keyword_id_is_rejected(monkeypatch):
    client, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
    )

    response = client.post(
        "/api/reservations",
        params={"keyword_id": "invalid-id"},
    )

    assert response.status_code == 400


def test_writer_can_list_only_own_reservations(monkeypatch):
    user_id = ObjectId()
    keyword_id = ObjectId()
    now = datetime.now(UTC)

    client, _ = setup_test(
        monkeypatch,
        {"_id": user_id, "role": "manuscript_writer"},
        reservation_records=[
            {
                "_id": ObjectId(),
                "keyword_id": keyword_id,
                "writer_id": user_id,
                "reserved_at": now,
                "status": "active",
            },
            {
                "_id": ObjectId(),
                "keyword_id": ObjectId(),
                "writer_id": ObjectId(),
                "reserved_at": now,
                "status": "active",
            },
        ],
    )

    response = client.get("/api/reservations/my")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["writer_id"] == str(user_id)


def test_coordinator_can_list_all_active_reservations(monkeypatch):
    client, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "manuscript_writers_coordinator",
        },
        reservation_records=[
            {
                "_id": ObjectId(),
                "keyword_id": ObjectId(),
                "writer_id": ObjectId(),
                "reserved_at": datetime.now(UTC),
                "status": "active",
            },
            {
                "_id": ObjectId(),
                "keyword_id": ObjectId(),
                "writer_id": ObjectId(),
                "reserved_at": datetime.now(UTC),
                "status": "cancelled",
            },
        ],
    )

    response = client.get("/api/reservations")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "active"


@pytest.mark.parametrize(
    "role",
    [
        "keyword_collector",
        "keyword_collection_coordinator",
        "field_specialist_coordinator",
        "reviewer",
        "administrator",
        "chief_editor",
        "associate_editor",
        "content_editor",
        "language_editor",
        "technical_editor",
        "advisory_board_member",
    ],
)
def test_non_writer_cannot_reserve_keyword(monkeypatch, role):
    keyword_id = ObjectId()

    client, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": role},
        keyword_records=[
            {"_id": keyword_id, "status": "approved"},
        ],
    )

    response = client.post(
        "/api/reservations",
        params={"keyword_id": str(keyword_id)},
    )

    assert response.status_code == 403
