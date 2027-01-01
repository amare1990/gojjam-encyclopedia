from datetime import UTC, datetime
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database import keywords, reservations, users
from app.roles import (
    MANUSCRIPT_WRITER,
    MANUSCRIPT_WRITERS_COORDINATOR,
)
from app.security import require_roles

router = APIRouter(prefix="/api/reservations", tags=["Reservations"])

ManuscriptWriterUser = Annotated[
    dict,
    Depends(require_roles(MANUSCRIPT_WRITER)),
]

CoordinatorUser = Annotated[
    dict,
    Depends(require_roles(MANUSCRIPT_WRITERS_COORDINATOR)),
]


def serialize_reservation(reservation: dict) -> dict:
    return {
        "_id": str(reservation["_id"]),
        "keyword_id": str(reservation["keyword_id"]),
        "writer_id": str(reservation["writer_id"]),
        "reserved_at": reservation["reserved_at"].isoformat(),
        "status": reservation["status"],
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def reserve_keyword(
    keyword_id: str,
    current_user: ManuscriptWriterUser,
):
    keyword_id = keyword_id.strip()

    if not ObjectId.is_valid(keyword_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid keyword ID.",
        )

    keyword = keywords.find_one({
        "_id": ObjectId(keyword_id),
        "status": "approved",
    })

    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Approved keyword not found.",
        )

    existing = reservations.find_one({
        "keyword_id": ObjectId(keyword_id),
        "status": "active",
    })

    if existing:
        if existing["writer_id"] == current_user["_id"]:
            detail = "You have already reserved this keyword."
        else:
            detail = "This keyword has already been reserved."

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
        )

    reservation = {
        "keyword_id": ObjectId(keyword_id),
        "writer_id": current_user["_id"],
        "reserved_at": datetime.now(UTC),
        "status": "active",
    }

    try:
        result = reservations.insert_one(reservation)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This keyword has already been reserved.",
        )

    reservation["_id"] = result.inserted_id

    return serialize_reservation(reservation)


@router.get("/my")
def get_my_reservations(
    current_user: ManuscriptWriterUser,
):
    records = reservations.find({
        "writer_id": current_user["_id"],
        "status": "active",
    }).sort("reserved_at", -1)

    return [
        serialize_reservation(item)
        for item in records
    ]


@router.get("")
def get_all_reservations(
    current_user: CoordinatorUser,
):
    records = reservations.find({
        "status": "active",
    }).sort("reserved_at", -1)

    result = []

    for item in records:
        keyword = keywords.find_one(
            {"_id": item["keyword_id"]}
        )

        writer = users.find_one(
            {"_id": item["writer_id"]},
            {"full_name": 1, "email": 1},
        )

        reservation = serialize_reservation(item)

        reservation["keyword_word"] = (
            keyword.get("word", "Unknown keyword")
            if keyword else "Unknown keyword"
        )

        reservation["writer_name"] = (
            writer.get("full_name", "Unknown writer")
            if writer else "Unknown writer"
        )

        reservation["writer_email"] = (
            writer.get("email", "")
            if writer else ""
        )

        result.append(reservation)

    return result