import re
import unicodedata
from datetime import UTC, datetime
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError

from app.database import keywords
from app.roles import KEYWORD_COLLECTION_COORDINATOR, KEYWORD_COLLECTOR
from app.schemas import KeywordCreate, KeywordDecision, KeywordUpdate
from app.security import get_current_user, require_roles

router = APIRouter(
    prefix="/api/keywords",
    tags=["Keywords"],
)


FIDEL_SERIES = [
    ("ሀሁሂሃሄህሆ", "ሐሑሒሓሔሕሖ"),
    ("ሀሁሂሃሄህሆ", "ኀኁኂኃኄኅኆ"),
    ("ሰሱሲሳሴስሶ", "ሠሡሢሣሤሥሦ"),
    ("ጸጹጺጻጼጽጾ", "ፀፁፂፃፄፅፆ"),
]

FIDEL_EQUIVALENTS = str.maketrans({
    alternative: standard
    for standard_series, alternative_series in FIDEL_SERIES
    for standard, alternative in zip(standard_series, alternative_series)
})


def normalize_word(word: str) -> str:
    """
    Normalize Amharic text for duplicate comparison.

    Important:
    - Never modify the original submitted word.
    - Do not collapse አ and ዓ.
    - Preserve Fidel vowel distinctions generally.
    - Handle confirmed orthographic variants.
    """

    normalized = unicodedata.normalize("NFKC", word)

    normalized = normalized.strip().casefold()

    normalized = normalized.translate(FIDEL_EQUIVALENTS)

    # Confirmed orthographic variant:
    # ጸሃይ and ፀሐይ refer to the same word.
    normalized = normalized.replace("ጸሃይ", "ጸሀይ")

    normalized = re.sub(r"\s+", " ", normalized)

    return normalized


def serialize_keyword(keyword: dict) -> dict:
    return {
        "_id": str(keyword["_id"]),
        "word": keyword["word"],
        "normalized_word": keyword["normalized_word"],
        "definition": keyword["definition"],
        "category": keyword.get("category"),
        "pronunciation": keyword.get("pronunciation"),
        "status": keyword["status"],
        "submitted_by": keyword["submitted_by"],
        "created_at": keyword["created_at"].isoformat(),
        "decision_comment": keyword.get("decision_comment"),
        "decided_by": keyword.get("decided_by"),
        "decided_at": (
            keyword["decided_at"].isoformat()
            if keyword.get("decided_at")
            else None
        ),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_keyword(
    keyword_data: KeywordCreate,
    current_user: Annotated[
        dict,
        Depends(require_roles(KEYWORD_COLLECTOR, "collector")),
    ],
):
    word = keyword_data.word.strip()
    definition = keyword_data.definition.strip()

    if not word or not definition:
        raise HTTPException(
            status_code=422,
            detail="Word and definition cannot be empty.",
        )

    normalized_word = normalize_word(word)

    existing = keywords.find_one(
        {"normalized_word": normalized_word}
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This keyword already exists or has an orthographic variant.",
        )

    document = {
        "word": word,
        "normalized_word": normalized_word,
        "definition": definition,
        "category": keyword_data.category,
        "pronunciation": keyword_data.pronunciation,
        "status": "pending",
        "submitted_by": str(current_user["_id"]),
        "created_at": datetime.now(UTC),
    }

    try:
        result = keywords.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="This keyword already exists.",
        )

    document["_id"] = result.inserted_id

    return serialize_keyword(document)


@router.get("")
def list_keywords(
    current_user: Annotated[dict, Depends(get_current_user)],
    search: str | None = Query(default=None),
    keyword_status: str | None = Query(default=None, alias="status"),
):
    role = current_user.get("role")

    if role not in {
        KEYWORD_COLLECTOR,
        "collector",  # Temporary compatibility for existing accounts.
        KEYWORD_COLLECTION_COORDINATOR,
    }:
        raise HTTPException(
            status_code=403,
            detail="You do not have permission to view keywords.",
        )

    query = {}

    # Keyword collectors can only see their own submissions.
    if role in {KEYWORD_COLLECTOR, "collector"}:
        query["submitted_by"] = str(current_user["_id"])

    # Preserve keyword search.
    if search:
        query["word"] = {
            "$regex": re.escape(search.strip()),
            "$options": "i",
        }

    # Preserve status filtering.
    if keyword_status:
        allowed_statuses = {"pending", "approved", "rejected"}

        if keyword_status not in allowed_statuses:
            raise HTTPException(
                status_code=400,
                detail="Invalid keyword status.",
            )

        query["status"] = keyword_status

    results = keywords.find(query).sort("created_at", -1)

    return [serialize_keyword(item) for item in results]


@router.put("/{keyword_id}")
def update_keyword(
    keyword_id: str,
    keyword_data: KeywordUpdate,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    if not ObjectId.is_valid(keyword_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid keyword ID.",
        )

    object_id = ObjectId(keyword_id)

    keyword = keywords.find_one({
        "_id": object_id,
        "status": "pending",
    })

    if not keyword:
        raise HTTPException(
            status_code=404,
            detail="Pending keyword not found.",
        )

    role = current_user.get("role")

    is_owner = (
        role in {KEYWORD_COLLECTOR, "collector"}
        and keyword["submitted_by"] == str(current_user["_id"])
    )

    is_reviewer = role == KEYWORD_COLLECTION_COORDINATOR

    if not is_owner and not is_reviewer:
        raise HTTPException(
            status_code=403,
            detail="You can only edit your own pending keywords.",
        )

    word = keyword_data.word.strip()
    definition = keyword_data.definition.strip()

    if not word or not definition:
        raise HTTPException(
            status_code=422,
            detail="Word and definition cannot be empty.",
        )

    normalized_word = normalize_word(word)

    existing = keywords.find_one({
        "normalized_word": normalized_word,
        "_id": {"$ne": object_id},
    })

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Another keyword with this word or an orthographic variant already exists.",
        )

    try:
        keywords.update_one(
            {"_id": object_id},
            {
                "$set": {
                    "word": word,
                    "normalized_word": normalized_word,
                    "definition": definition,
                    "category": keyword_data.category,
                    "pronunciation": keyword_data.pronunciation,
                    "updated_at": datetime.now(UTC),
                }
            },
        )

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Another keyword with this word or an orthographic variant already exists.",
        )

    updated = keywords.find_one({"_id": object_id})

    return serialize_keyword(updated)


@router.patch("/{keyword_id}/decision")
def decide_keyword(
    keyword_id: str,
    decision_data: KeywordDecision,
    current_user: Annotated[
        dict,
        Depends(require_roles(KEYWORD_COLLECTION_COORDINATOR)),
    ],
):
    if not ObjectId.is_valid(keyword_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid keyword ID.",
        )

    if decision_data.decision not in {"approved", "rejected"}:
        raise HTTPException(
            status_code=400,
            detail="Decision must be approved or rejected.",
        )

    result = keywords.update_one(
        {
            "_id": ObjectId(keyword_id),
            "status": "pending",
        },
        {
            "$set": {
                "status": decision_data.decision,
                "decision_comment": decision_data.comment,
                "decided_by": str(current_user["_id"]),
                "decided_at": datetime.now(UTC),
            }
        },
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Pending keyword not found.",
        )

    return {
        "message": f"Keyword {decision_data.decision} successfully."
    }
