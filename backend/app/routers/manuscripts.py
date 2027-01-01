from datetime import UTC, datetime
from typing import Annotated

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.database import keywords, manuscripts, reviews, users
from app.roles import (
    FIELD_SPECIALIST_COORDINATOR,
    MANUSCRIPT_WRITER,
    REVIEWER,
)
from app.schemas import ManuscriptCreate, ReviewCreate
from app.security import get_current_user, require_roles

router = APIRouter(prefix="/api/manuscripts", tags=["Manuscripts"])

AuthenticatedUser = Annotated[
    dict,
    Depends(get_current_user),
]

ManuscriptWriterUser = Annotated[
    dict,
    Depends(require_roles(MANUSCRIPT_WRITER)),
]

FieldSpecialistCoordinatorUser = Annotated[
    dict,
    Depends(require_roles(FIELD_SPECIALIST_COORDINATOR)),
]

ReviewerUser = Annotated[
    dict,
    Depends(require_roles(REVIEWER)),
]


def serialize_manuscript(manuscript: dict) -> dict:
    return {
        "_id": str(manuscript["_id"]),
        "keyword_id": str(manuscript["keyword_id"]),
        "author_id": str(manuscript["author_id"]),
        "title": manuscript["title"],
        "abstract": manuscript["abstract"],
        "content": manuscript["content"],
        "status": manuscript["status"],
        "version": manuscript["version"],
        "created_at": manuscript["created_at"].isoformat(),
        "assigned_reviewer_id": (
            str(manuscript["assigned_reviewer_id"])
            if manuscript.get("assigned_reviewer_id")
            else None
        ),
        "assigned_by": (
            str(manuscript["assigned_by"])
            if manuscript.get("assigned_by")
            else None
        ),
        "assigned_at": (
            manuscript["assigned_at"].isoformat()
            if manuscript.get("assigned_at")
            else None
        ),
        "review_status": manuscript.get("review_status"),
        "reviewed_at": (
            manuscript["reviewed_at"].isoformat()
            if manuscript.get("reviewed_at")
            else None
        ),
    }


def serialize_review(review: dict) -> dict:
    return {
        "_id": str(review["_id"]),
        "manuscript_id": str(review["manuscript_id"]),
        "reviewer_id": str(review["reviewer_id"]),
        "recommendation": review["recommendation"],
        "comments": review["comments"],
        "manuscript_version": review["manuscript_version"],
        "created_at": review["created_at"].isoformat(),
    }


@router.get("/approved-keywords")
def get_approved_keywords(
    current_user: ManuscriptWriterUser,
):
    approved = keywords.find(
        {"status": "approved"},
        {
            "_id": 1,
            "word": 1,
            "definition": 1,
            "category": 1,
        },
    ).sort("word", 1)

    return [
        {
            "_id": str(keyword["_id"]),
            "word": keyword["word"],
            "definition": keyword.get("definition", ""),
            "category": keyword.get("category"),
        }
        for keyword in approved
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_manuscript(
    manuscript_data: ManuscriptCreate,
    current_user: ManuscriptWriterUser,
):
    keyword_id = manuscript_data.keyword_id.strip()

    if not ObjectId.is_valid(keyword_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid keyword ID",
        )

    keyword = keywords.find_one(
        {
            "_id": ObjectId(keyword_id),
            "status": "approved",
        }
    )

    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Manuscripts can only be submitted for approved keywords",
        )

    title = manuscript_data.title.strip()
    abstract = manuscript_data.abstract.strip()
    content = manuscript_data.content.strip()

    if not title or not abstract or not content:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Title, abstract, and content cannot be empty",
        )

    new_manuscript = {
        "keyword_id": ObjectId(keyword_id),
        "author_id": current_user["_id"],
        "title": title,
        "abstract": abstract,
        "content": content,
        "status": "submitted",
        "version": 1,
        "created_at": datetime.now(UTC),
    }

    result = manuscripts.insert_one(new_manuscript)
    new_manuscript["_id"] = result.inserted_id

    return serialize_manuscript(new_manuscript)


@router.get("")
def get_manuscripts(
    current_user: AuthenticatedUser,
):
    role = current_user["role"]

    if role == FIELD_SPECIALIST_COORDINATOR:
        records = manuscripts.find(
        {
            "status": {
                "$in": [
                    "submitted",
                    "review_passed",
                    "revision_requested",
                    "rejected",
                ]
            }
        }
    ).sort("created_at", -1)

    elif role == REVIEWER:
        records = manuscripts.find(
            {"assigned_reviewer_id": current_user["_id"]}
        ).sort("assigned_at", -1)

    else:
        records = manuscripts.find(
            {"author_id": current_user["_id"]}
        ).sort("created_at", -1)

    return [
        serialize_manuscript(item)
        for item in records
    ]


@router.get("/reviewers")
def get_reviewers(
    current_user: FieldSpecialistCoordinatorUser,
):
    reviewer_records = users.find(
        {
            "role": REVIEWER,
            "is_active": True,
        },
        {
            "_id": 1,
            "full_name": 1,
            "email": 1,
            "affiliation": 1,
        },
    ).sort("full_name", 1)

    return [
        {
            "_id": str(reviewer["_id"]),
            "full_name": reviewer["full_name"],
            "email": reviewer["email"],
            "affiliation": reviewer.get("affiliation"),
        }
        for reviewer in reviewer_records
    ]


@router.post(
    "/{manuscript_id}/assign",
    status_code=status.HTTP_200_OK,
)
def assign_reviewer(
    manuscript_id: str,
    reviewer_id: str,
    current_user: FieldSpecialistCoordinatorUser,
):
    if not ObjectId.is_valid(manuscript_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid manuscript ID.",
        )

    if not ObjectId.is_valid(reviewer_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid reviewer ID.",
        )

    manuscript = manuscripts.find_one(
        {
            "_id": ObjectId(manuscript_id),
            "status": "submitted",
        }
    )

    if not manuscript:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submitted manuscript not found.",
        )

    reviewer = users.find_one(
        {
            "_id": ObjectId(reviewer_id),
            "role": REVIEWER,
            "is_active": True,
        }
    )

    if not reviewer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active reviewer not found.",
        )

    assignment = {
        "assigned_reviewer_id": reviewer["_id"],
        "assigned_by": current_user["_id"],
        "assigned_at": datetime.now(UTC),
        "review_status": "pending",
    }

    manuscripts.update_one(
        {"_id": manuscript["_id"]},
        {"$set": assignment},
    )

    manuscript.update(assignment)

    return serialize_manuscript(manuscript)


@router.post(
    "/{manuscript_id}/reviews",
    status_code=status.HTTP_201_CREATED,
)
def submit_review(
    manuscript_id: str,
    review_data: ReviewCreate,
    current_user: ReviewerUser,
):
    if not ObjectId.is_valid(manuscript_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid manuscript ID.",
        )

    manuscript = manuscripts.find_one(
        {"_id": ObjectId(manuscript_id)}
    )

    if not manuscript:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manuscript not found.",
        )

    if manuscript.get("assigned_reviewer_id") != current_user["_id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not assigned to review this manuscript.",
        )

    if manuscript.get("review_status") != "pending":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This manuscript does not have a pending review.",
        )

    if manuscript.get("status") != "submitted":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This manuscript is not awaiting review.",
        )

    comments = review_data.comments.strip()

    if not comments:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Review comments cannot be empty.",
        )

    now = datetime.now(UTC)
    recommendation = review_data.recommendation

    new_review = {
        "manuscript_id": manuscript["_id"],
        "reviewer_id": current_user["_id"],
        "recommendation": recommendation,
        "comments": comments,
        "manuscript_version": manuscript["version"],
        "created_at": now,
    }

    result = reviews.insert_one(new_review)
    new_review["_id"] = result.inserted_id

    manuscript_status = {
        "pass": "review_passed",
        "revise": "revision_requested",
        "reject": "rejected",
    }[recommendation]

    manuscripts.update_one(
        {"_id": manuscript["_id"]},
        {
            "$set": {
                "status": manuscript_status,
                "review_status": recommendation,
                "reviewed_at": now,
            }
        },
    )

    return serialize_review(new_review)


@router.get("/{manuscript_id}/reviews")
def get_manuscript_reviews(
    manuscript_id: str,
    current_user: AuthenticatedUser,
):
    if not ObjectId.is_valid(manuscript_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid manuscript ID.",
        )

    manuscript = manuscripts.find_one(
        {"_id": ObjectId(manuscript_id)}
    )

    if not manuscript:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Manuscript not found.",
        )

    role = current_user["role"]

    is_coordinator = role == FIELD_SPECIALIST_COORDINATOR
    is_author = manuscript.get("author_id") == current_user["_id"]
    is_assigned_reviewer = (
        role == REVIEWER
        and manuscript.get("assigned_reviewer_id") == current_user["_id"]
    )

    if not (is_coordinator or is_author or is_assigned_reviewer):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to view these reviews.",
        )

    review_records = reviews.find(
        {"manuscript_id": manuscript["_id"]}
    ).sort("created_at", 1)

    return [
        serialize_review(item)
        for item in review_records
    ]