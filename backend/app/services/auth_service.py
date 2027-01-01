from pymongo.errors import DuplicateKeyError

from app.database import users
from app.roles import KEYWORD_COLLECTOR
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
        "role": KEYWORD_COLLECTOR,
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


def update_user_profile(user_id, profile_data: dict) -> dict:
    full_name = profile_data["full_name"].strip()
    affiliation = profile_data.get("affiliation")

    if len(full_name) < 2:
        raise ValueError("Full name must contain at least 2 characters.")

    if affiliation is not None:
        affiliation = affiliation.strip() or None

    users.update_one(
        {"_id": user_id},
        {
            "$set": {
                "full_name": full_name,
                "affiliation": affiliation,
            }
        },
    )

    updated_user = users.find_one({"_id": user_id})

    if not updated_user:
        raise ValueError("User account could not be found.")

    return updated_user

def change_user_password(
    user_id,
    current_password: str,
    new_password: str,
) -> None:
    user = users.find_one({"_id": user_id})

    if not user:
        raise ValueError("User account could not be found.")

    password_hash = user.get("password_hash")

    if not password_hash or not verify_password(
        current_password,
        password_hash,
    ):
        raise ValueError("Current password is incorrect.")

    if verify_password(new_password, password_hash):
        raise ValueError(
            "New password must be different from the current password."
        )

    users.update_one(
        {"_id": user_id},
        {
            "$set": {
                "password_hash": hash_password(new_password),
            }
        },
    )
