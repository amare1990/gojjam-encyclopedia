from bson import ObjectId
from fastapi.testclient import TestClient
from gridfs.errors import NoFile

from app.main import app
from app.routers import profile_picture
from app.security import get_current_user


class FakeUsers:
    def __init__(self, user):
        self.user = user

    def update_one(self, query, update):
        if query["_id"] != self.user["_id"]:
            class Result:
                matched_count = 0

            return Result()

        if "$set" in update:
            self.user.update(update["$set"])

        if "$unset" in update:
            for key in update["$unset"]:
                self.user.pop(key, None)

        class Result:
            matched_count = 1

        return Result()


class FakeGridFile:
    def __init__(self, contents, content_type):
        self.contents = contents
        self.content_type = content_type

    def read(self):
        return self.contents


class FakeGridFS:
    def __init__(self):
        self.files = {}

    def put(self, contents, filename, content_type, metadata):
        file_id = ObjectId()
        self.files[file_id] = {
            "contents": contents,
            "content_type": content_type,
            "metadata": metadata,
        }
        return file_id

    def get(self, file_id):
        if file_id not in self.files:
            raise NoFile("File not found")

        stored = self.files[file_id]

        return FakeGridFile(
            stored["contents"],
            stored["content_type"],
        )

    def delete(self, file_id):
        if file_id not in self.files:
            raise NoFile("File not found")

        del self.files[file_id]


def setup_test(monkeypatch):
    user = {
        "_id": ObjectId(),
        "full_name": "Test User",
        "email": "test@example.com",
        "role": "keyword_collector",
        "is_active": True,
    }

    fake_users = FakeUsers(user)
    fake_fs = FakeGridFS()

    monkeypatch.setattr(profile_picture, "users", fake_users)
    monkeypatch.setattr(profile_picture, "fs", fake_fs)

    monkeypatch.setitem(
        app.dependency_overrides,
        get_current_user,
        lambda: user,
    )

    return TestClient(app), user, fake_users, fake_fs


def test_user_can_upload_and_retrieve_profile_picture(monkeypatch):
    client, user, _, fake_fs = setup_test(monkeypatch)

    png_data = b"\x89PNG\r\n\x1a\n" + b"test-image-data"

    upload_response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "profile.png",
                png_data,
                "image/png",
            )
        },
    )

    assert upload_response.status_code == 200
    assert "profile_picture_id" in user

    picture_id = user["profile_picture_id"]

    assert picture_id in fake_fs.files
    assert fake_fs.files[picture_id]["metadata"]["user_id"] == str(
        user["_id"]
    )

    get_response = client.get(
        "/api/auth/me/profile-picture"
    )

    assert get_response.status_code == 200
    assert get_response.content == png_data
    assert get_response.headers["content-type"] == "image/png"


def test_user_can_replace_profile_picture(monkeypatch):
    client, user, _, fake_fs = setup_test(monkeypatch)

    first_image = b"\x89PNG\r\n\x1a\nfirst-image"
    second_image = b"\xff\xd8\xffsecond-image"

    first_response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "first.png",
                first_image,
                "image/png",
            )
        },
    )

    assert first_response.status_code == 200

    old_picture_id = user["profile_picture_id"]

    second_response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "second.jpg",
                second_image,
                "image/jpeg",
            )
        },
    )

    assert second_response.status_code == 200

    new_picture_id = user["profile_picture_id"]

    assert new_picture_id != old_picture_id
    assert old_picture_id not in fake_fs.files
    assert new_picture_id in fake_fs.files


def test_user_can_delete_profile_picture(monkeypatch):
    client, user, _, fake_fs = setup_test(monkeypatch)

    image_data = b"\x89PNG\r\n\x1a\nimage-data"

    upload_response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "profile.png",
                image_data,
                "image/png",
            )
        },
    )

    assert upload_response.status_code == 200

    picture_id = user["profile_picture_id"]

    delete_response = client.delete(
        "/api/auth/me/profile-picture"
    )

    assert delete_response.status_code == 200
    assert "profile_picture_id" not in user
    assert picture_id not in fake_fs.files


def test_profile_picture_over_2mb_is_rejected(monkeypatch):
    client, _, _, fake_fs = setup_test(monkeypatch)

    large_image = b"\x89PNG\r\n\x1a\n" + b"x" * (2 * 1024 * 1024)

    response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "large.png",
                large_image,
                "image/png",
            )
        },
    )

    assert response.status_code == 413
    assert fake_fs.files == {}


def test_unsupported_file_type_is_rejected(monkeypatch):
    client, _, _, fake_fs = setup_test(monkeypatch)

    response = client.post(
        "/api/auth/me/profile-picture",
        files={
            "picture": (
                "document.txt",
                b"This is not an image.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 415
    assert fake_fs.files == {}


def test_get_without_profile_picture_returns_404(monkeypatch):
    client, _, _, _ = setup_test(monkeypatch)

    response = client.get(
        "/api/auth/me/profile-picture"
    )

    assert response.status_code == 404


def test_delete_without_profile_picture_returns_404(monkeypatch):
    client, _, _, _ = setup_test(monkeypatch)

    response = client.delete(
        "/api/auth/me/profile-picture"
    )

    assert response.status_code == 404
