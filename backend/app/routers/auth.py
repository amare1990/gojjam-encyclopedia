from fastapi import APIRouter, HTTPException, status

from app.schemas import UserRegister, UserResponse
from app.services.auth_service import create_user, public_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED
)
def register(user_data: UserRegister):

    try:
        user = create_user(user_data.model_dump())

        return public_user(user)

    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error))
