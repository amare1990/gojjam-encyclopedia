from datetime import UTC, datetime

import pytest
from bson import ObjectId
from fastapi.testclient import TestClient

import app.routers.manuscripts as manuscripts_router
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

    def find_one(self, query, projection=None):
        for record in self.records:
            if all(
                record.get(key) == value
                for key, value in query.items()
            ):
                return record.copy()
        return None

    def find(self, query, projection=None):
        def matches(record):
            for key, value in query.items():
                record_value = record.get(key)

                if isinstance(value, dict) and "$in" in value:
                    if record_value not in value["$in"]:
                        return False
                elif record_value != value:
                    return False

            return True

        matching = [
            record.copy()
            for record in self.records
            if matches(record)
        ]

        return FakeCursor(matching)

    def insert_one(self, document):
        record = document.copy()
        record["_id"] = ObjectId()
        self.records.append(record)

        class Result:
            inserted_id = record["_id"]

        return Result()

    def update_one(self, query, update):
        for record in self.records:
            if all(
                record.get(key) == value
                for key, value in query.items()
            ):
                record.update(update.get("$set", {}))

                class Result:
                    modified_count = 1

                return Result()

        class Result:
            modified_count = 0

        return Result()


def setup_test(
    monkeypatch,
    user,
    keyword_records=None,
    manuscript_records=None,
    user_records=None,
):
    fake_keywords = FakeCollection(keyword_records)
    fake_manuscripts = FakeCollection(manuscript_records)
    fake_users = FakeCollection(user_records)
    fake_reviews = FakeCollection()

    monkeypatch.setattr(
        manuscripts_router,
        "keywords",
        fake_keywords,
    )
    monkeypatch.setattr(
        manuscripts_router,
        "manuscripts",
        fake_manuscripts,
    )
    monkeypatch.setattr(
        manuscripts_router,
        "users",
        fake_users,
    )
    monkeypatch.setattr(
        manuscripts_router,
        "reviews",
        fake_reviews,
    )

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    return (
        TestClient(app),
        fake_keywords,
        fake_manuscripts,
        fake_users,
    )


def make_manuscript(
    author_id,
    keyword_id=None,
    title="Test manuscript",
    status="submitted",
):
    return {
        "_id": ObjectId(),
        "keyword_id": keyword_id or ObjectId(),
        "author_id": author_id,
        "title": title,
        "abstract": "Test abstract",
        "content": "Test content",
        "status": status,
        "version": 1,
        "created_at": datetime.now(UTC),
    }


def test_manuscript_writer_can_list_approved_keywords(monkeypatch):
    keyword_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
        keyword_records=[
            {
                "_id": keyword_id,
                "word": "ዓይን",
                "definition": "Eye.",
                "status": "approved",
                "category": "Anatomy",
            },
            {
                "_id": ObjectId(),
                "word": "ፀሐይ",
                "definition": "Sun.",
                "status": "pending",
            },
        ],
    )

    response = client.get("/api/manuscripts/approved-keywords")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["word"] == "ዓይን"
    assert response.json()[0]["_id"] == str(keyword_id)


def test_manuscript_writer_can_submit_manuscript(monkeypatch):
    user_id = ObjectId()
    keyword_id = ObjectId()

    client, _, fake_manuscripts, _ = setup_test(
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
        "/api/manuscripts",
        json={
            "keyword_id": str(keyword_id),
            "title": "The Human Eye",
            "abstract": "An introduction to the human eye.",
            "content": "Detailed manuscript content.",
            "author_id": str(ObjectId()),
            "status": "published",
        },
    )

    assert response.status_code == 201

    result = response.json()

    assert result["title"] == "The Human Eye"
    assert result["author_id"] == str(user_id)
    assert result["keyword_id"] == str(keyword_id)
    assert result["status"] == "submitted"
    assert result["version"] == 1

    assert len(fake_manuscripts.records) == 1
    assert fake_manuscripts.records[0]["author_id"] == user_id


@pytest.mark.parametrize("keyword_status", ["pending", "rejected"])
def test_unapproved_keyword_cannot_be_used(
    monkeypatch,
    keyword_status,
):
    keyword_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
        keyword_records=[
            {
                "_id": keyword_id,
                "word": "Test keyword",
                "status": keyword_status,
            }
        ],
    )

    response = client.post(
        "/api/manuscripts",
        json={
            "keyword_id": str(keyword_id),
            "title": "Test manuscript",
            "abstract": "Test abstract",
            "content": "Test content",
        },
    )

    assert response.status_code == 400


def test_invalid_keyword_id_is_rejected(monkeypatch):
    client, _, _, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": "manuscript_writer"},
    )

    response = client.post(
        "/api/manuscripts",
        json={
            "keyword_id": "invalid-id",
            "title": "Test manuscript",
            "abstract": "Test abstract",
            "content": "Test content",
        },
    )

    assert response.status_code == 400


def test_manuscript_writer_sees_only_own_manuscripts(monkeypatch):
    user_id = ObjectId()
    another_user_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {"_id": user_id, "role": "manuscript_writer"},
        manuscript_records=[
            make_manuscript(user_id, title="My manuscript"),
            make_manuscript(
                another_user_id,
                title="Another manuscript",
            ),
        ],
    )

    response = client.get("/api/manuscripts")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "My manuscript"
    assert response.json()[0]["author_id"] == str(user_id)


def test_coordinator_can_list_all_submitted_manuscripts(monkeypatch):
    coordinator_id = ObjectId()
    author_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": coordinator_id,
            "role": "field_specialist_coordinator",
        },
        manuscript_records=[
            make_manuscript(author_id, title="Manuscript A"),
            make_manuscript(author_id, title="Manuscript B"),
            make_manuscript(
                author_id,
                title="Draft manuscript",
                status="draft",
            ),
        ],
    )

    response = client.get("/api/manuscripts")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert {
        item["title"] for item in response.json()
    } == {"Manuscript A", "Manuscript B"}


def test_coordinator_can_list_active_reviewers(monkeypatch):
    reviewer_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "field_specialist_coordinator",
        },
        user_records=[
            {
                "_id": reviewer_id,
                "full_name": "Reviewer One",
                "email": "reviewer@example.com",
                "role": "reviewer",
                "is_active": True,
            },
            {
                "_id": ObjectId(),
                "full_name": "Inactive Reviewer",
                "email": "inactive@example.com",
                "role": "reviewer",
                "is_active": False,
            },
            {
                "_id": ObjectId(),
                "full_name": "Writer One",
                "email": "writer@example.com",
                "role": "manuscript_writer",
                "is_active": True,
            },
        ],
    )

    response = client.get("/api/manuscripts/reviewers")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["_id"] == str(reviewer_id)


def test_coordinator_can_assign_reviewer(monkeypatch):
    coordinator_id = ObjectId()
    reviewer_id = ObjectId()
    manuscript = make_manuscript(ObjectId())

    client, _, fake_manuscripts, _ = setup_test(
        monkeypatch,
        {
            "_id": coordinator_id,
            "role": "field_specialist_coordinator",
        },
        manuscript_records=[manuscript],
        user_records=[
            {
                "_id": reviewer_id,
                "full_name": "Reviewer One",
                "email": "reviewer@example.com",
                "role": "reviewer",
                "is_active": True,
            }
        ],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/assign",
        params={"reviewer_id": str(reviewer_id)},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["assigned_reviewer_id"] == str(reviewer_id)
    assert result["assigned_by"] == str(coordinator_id)
    assert result["review_status"] == "pending"
    assert result["status"] == "submitted"

    stored = fake_manuscripts.records[0]

    assert stored["assigned_reviewer_id"] == reviewer_id
    assert stored["assigned_by"] == coordinator_id


def test_assignment_rejects_invalid_manuscript_id(monkeypatch):
    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "field_specialist_coordinator",
        },
    )

    response = client.post(
        "/api/manuscripts/invalid-id/assign",
        params={"reviewer_id": str(ObjectId())},
    )

    assert response.status_code == 400


def test_assignment_rejects_invalid_reviewer_id(monkeypatch):
    manuscript = make_manuscript(ObjectId())

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "field_specialist_coordinator",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/assign",
        params={"reviewer_id": "invalid-id"},
    )

    assert response.status_code == 400


def test_assignment_rejects_non_reviewer_account(monkeypatch):
    manuscript = make_manuscript(ObjectId())
    writer_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "field_specialist_coordinator",
        },
        manuscript_records=[manuscript],
        user_records=[
            {
                "_id": writer_id,
                "role": "manuscript_writer",
                "is_active": True,
            }
        ],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/assign",
        params={"reviewer_id": str(writer_id)},
    )

    assert response.status_code == 404


def test_assignment_rejects_inactive_reviewer(monkeypatch):
    manuscript = make_manuscript(ObjectId())
    reviewer_id = ObjectId()

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "field_specialist_coordinator",
        },
        manuscript_records=[manuscript],
        user_records=[
            {
                "_id": reviewer_id,
                "role": "reviewer",
                "is_active": False,
            }
        ],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/assign",
        params={"reviewer_id": str(reviewer_id)},
    )

    assert response.status_code == 404


def test_reviewer_sees_only_assigned_manuscripts(monkeypatch):
    reviewer_id = ObjectId()
    another_reviewer_id = ObjectId()

    assigned = make_manuscript(ObjectId(), title="Assigned")
    assigned["assigned_reviewer_id"] = reviewer_id
    assigned["assigned_at"] = datetime.now(UTC)
    assigned["review_status"] = "pending"

    other = make_manuscript(ObjectId(), title="Other")
    other["assigned_reviewer_id"] = another_reviewer_id

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": reviewer_id,
            "role": "reviewer",
        },
        manuscript_records=[assigned, other],
    )

    response = client.get("/api/manuscripts")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Assigned"


@pytest.mark.parametrize(
    "role",
    [
        "collector",
        "keyword_collector",
        "keyword_collection_coordinator",
        "manuscript_writers_coordinator",
        "reviewer",
        "coordinator",
        "administrator",
        "chief_editor",
        "associate_editor",
        "content_editor",
        "language_editor",
        "technical_editor",
        "advisory_board_member",
    ],
)
def test_non_writer_cannot_submit_manuscript(monkeypatch, role):
    client, _, _, _ = setup_test(
        monkeypatch,
        {"_id": ObjectId(), "role": role},
    )

    response = client.post(
        "/api/manuscripts",
        json={
            "keyword_id": str(ObjectId()),
            "title": "Test manuscript",
            "abstract": "Test abstract",
            "content": "Test content",
        },
    )

    assert response.status_code == 403


@pytest.mark.parametrize(
    "role",
    [
        "manuscript_writer",
        "manuscript_writers_coordinator",
        "keyword_collector",
        "keyword_collection_coordinator",
        "reviewer",
        "administrator",
        "chief_editor",
    ],
)
def test_non_coordinator_cannot_assign_reviewer(monkeypatch, role):
    manuscript = make_manuscript(ObjectId())

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": role,
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/assign",
        params={"reviewer_id": str(ObjectId())},
    )

    assert response.status_code == 403

@pytest.mark.parametrize(
    ("recommendation", "expected_status"),
    [
        ("pass", "review_passed"),
        ("revise", "revision_requested"),
        ("reject", "rejected"),
    ],
)
def test_assigned_reviewer_can_submit_review(
    monkeypatch,
    recommendation,
    expected_status,
):
    reviewer_id = ObjectId()
    manuscript = make_manuscript(ObjectId())
    manuscript["assigned_reviewer_id"] = reviewer_id
    manuscript["review_status"] = "pending"

    client, _, fake_manuscripts, _ = setup_test(
        monkeypatch,
        {
            "_id": reviewer_id,
            "role": "reviewer",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/reviews",
        json={
            "recommendation": recommendation,
            "comments": "The manuscript has been evaluated.",
        },
    )

    assert response.status_code == 201

    result = response.json()

    assert result["recommendation"] == recommendation
    assert result["reviewer_id"] == str(reviewer_id)
    assert result["manuscript_id"] == str(manuscript["_id"])
    assert result["manuscript_version"] == 1

    stored = fake_manuscripts.records[0]

    assert stored["status"] == expected_status
    assert stored["review_status"] == recommendation
    assert "reviewed_at" in stored

    assert len(manuscripts_router.reviews.records) == 1


def test_reviewer_cannot_review_unassigned_manuscript(monkeypatch):
    reviewer_id = ObjectId()
    manuscript = make_manuscript(ObjectId())
    manuscript["assigned_reviewer_id"] = ObjectId()
    manuscript["review_status"] = "pending"

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": reviewer_id,
            "role": "reviewer",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/reviews",
        json={
            "recommendation": "pass",
            "comments": "Reviewed.",
        },
    )

    assert response.status_code == 403


def test_reviewer_cannot_submit_review_twice(monkeypatch):
    reviewer_id = ObjectId()
    manuscript = make_manuscript(ObjectId())
    manuscript["assigned_reviewer_id"] = reviewer_id
    manuscript["review_status"] = "pass"
    manuscript["status"] = "review_passed"

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": reviewer_id,
            "role": "reviewer",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/reviews",
        json={
            "recommendation": "revise",
            "comments": "Please revise.",
        },
    )

    assert response.status_code == 409


def test_review_rejects_invalid_recommendation(monkeypatch):
    reviewer_id = ObjectId()
    manuscript = make_manuscript(ObjectId())
    manuscript["assigned_reviewer_id"] = reviewer_id
    manuscript["review_status"] = "pending"

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": reviewer_id,
            "role": "reviewer",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/reviews",
        json={
            "recommendation": "approved",
            "comments": "Reviewed.",
        },
    )

    assert response.status_code == 422

def test_non_reviewer_cannot_submit_review(monkeypatch):
    manuscript = make_manuscript(ObjectId())

    client, _, _, _ = setup_test(
        monkeypatch,
        {
            "_id": ObjectId(),
            "role": "manuscript_writer",
        },
        manuscript_records=[manuscript],
    )

    response = client.post(
        f"/api/manuscripts/{manuscript['_id']}/reviews",
        json={
            "recommendation": "pass",
            "comments": "Reviewed.",
        },
    )

    assert response.status_code == 403