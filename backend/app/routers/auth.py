from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    TokenResponse,
    UserProfileUpdate,
    UserRegister,
    UserResponse,
)
from app.security import create_access_token, get_current_user
from app.services.auth_service import (
    authenticate_user,
    change_user_password,
    create_user,
    public_user,
    update_user_profile,
)

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# USER REGISTRATION

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(user_data: UserRegister):

    try:
        user = create_user(
            user_data.model_dump()
        )

        return public_user(user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


# USER LOGIN

@router.post(
    "/login",
    response_model=TokenResponse
)
def login(credentials: LoginRequest):

    user = authenticate_user(
        credentials.email,
        credentials.password
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(
        user_id=str(user["_id"]),
        role=user["role"]
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": public_user(user)
    }


# CURRENT AUTHENTICATED USER

@router.get(
    "/me",
    response_model=UserResponse
)
def get_me(
    current_user: Annotated[dict, Depends(get_current_user)]
):
    return public_user(current_user)


# UPDATE CURRENT USER PROFILE

@router.put(
    "/me",
    response_model=UserResponse
)
def update_me(
    profile_data: UserProfileUpdate,
    current_user: Annotated[dict, Depends(get_current_user)]
):
    try:
        updated_user = update_user_profile(
            current_user["_id"],
            profile_data.model_dump()
        )

        return public_user(updated_user)

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error)
        )


# CHANGE CURRENT USER PASSWORD

@router.put("/change-password")
def change_password(
    password_data: ChangePasswordRequest,
    current_user: Annotated[dict, Depends(get_current_user)],
):
    try:
        change_user_password(
            user_id=current_user["_id"],
            current_password=password_data.current_password,
            new_password=password_data.new_password,
        )

        return {
            "message": "Password changed successfully."
        }

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error),
        )