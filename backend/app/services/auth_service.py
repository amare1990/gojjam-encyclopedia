from pymongo.errors import DuplicateKeyError

from app.database import users
from app.security import hash_password, verify_password


def create_user(user_data: dict) -> dict:
    email = user_data["email"].lower().strip()

    if users.find_one({"email": email}):
        raise ValueError("An account with this email already exists.")

    user_document = {
        "full_name": user_data["full_name"].strip(),
        "email": email,
        "password_hash": hash_password(user_data["password"]),
        "affiliation": user_data.get("affiliation"),
        "role": "collector",
        "is_active": True
    }

    try:
        result = users.insert_one(user_document)
    except DuplicateKeyError:
        raise ValueError("An account with this email already exists.")

    user_document["_id"] = result.inserted_id

    return user_document


def authenticate_user(email: str, password: str):
    email = email.lower().strip()

    user = users.find_one({"email": email})

    if not user or not user.get("is_active", False):
        return None

    password_hash = user.get("password_hash")

    if not password_hash:
        return None

    if not verify_password(password, password_hash):
        return None

    return user


def public_user(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "full_name": user["full_name"],
        "email": user["email"],
        "affiliation": user.get("affiliation"),
        "role": user["role"],
        "is_active": user["is_active"]
    }
