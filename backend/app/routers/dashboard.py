from typing import Annotated

from fastapi import APIRouter, Depends

from app.database import keywords, manuscripts, reviews, volumes
from app.security import get_current_user


router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"],
)


@router.get("")
def get_dashboard(
    current_user: Annotated[dict, Depends(get_current_user)],
):
    return {
        "role": current_user["role"],

        "total_keywords": keywords.count_documents({}),
        "approved_keywords": keywords.count_documents(
            {"status": "approved"}
        ),
        "pending_keywords": keywords.count_documents(
            {"status": "pending"}
        ),

        "total_manuscripts": manuscripts.count_documents({}),
        "approved_manuscripts": manuscripts.count_documents(
            {"status": "approved"}
        ),

        "pending_reviews": reviews.count_documents(
            {"status": "pending"}
        ),

        "total_volumes": volumes.count_documents({}),
    }
