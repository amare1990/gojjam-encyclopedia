from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from gridfs.errors import NoFile
from starlette.responses import Response

from app.database import fs, users
from app.security import get_current_user

router = APIRouter(
    prefix="/api/auth/me",
    tags=["Profile Picture"],
)

MAX_FILE_SIZE = 2 * 1024 * 1024

ALLOWED_TYPES = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}


def detect_image_type(contents: bytes) -> str | None:
    """Identify supported image formats from their file signatures."""

    if contents.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    if contents.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    if (
        len(contents) >= 12
        and contents.startswith(b"RIFF")
        and contents[8:12] == b"WEBP"
    ):
        return "image/webp"

    return None


def delete_gridfs_file(file_id) -> None:
    """Delete a GridFS file if it still exists."""

    try:
        fs.delete(file_id)
    except NoFile:
        pass


@router.post("/profile-picture")
def upload_profile_picture(
    current_user: Annotated[dict, Depends(get_current_user)],
    picture: Annotated[UploadFile, File()],
):
    contents = picture.file.read(MAX_FILE_SIZE + 1)

    if not contents:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded image is empty.",
        )

    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Profile picture must not exceed 2 MB.",
        )

    detected_type = detect_image_type(contents)

    if detected_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only JPEG, PNG, and WebP images are supported.",
        )

    old_picture_id = current_user.get("profile_picture_id")

    new_picture_id = fs.put(
        contents,
        filename=f"profile-picture.{ALLOWED_TYPES[detected_type]}",
        content_type=detected_type,
        metadata={
            "user_id": str(current_user["_id"]),
        },
    )

    result = users.update_one(
        {"_id": current_user["_id"]},
        {
            "$set": {
                "profile_picture_id": new_picture_id,
            }
        },
    )

    if result.matched_count != 1:
        delete_gridfs_file(new_picture_id)

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account could not be found.",
        )

    if old_picture_id and old_picture_id != new_picture_id:
        delete_gridfs_file(old_picture_id)

    return {
        "message": "Profile picture uploaded successfully.",
    }


@router.get("/profile-picture")
def get_profile_picture(
    current_user: Annotated[dict, Depends(get_current_user)],
):
    picture_id = current_user.get("profile_picture_id")

    if not picture_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No profile picture has been uploaded.",
        )

    try:
        picture = fs.get(picture_id)
    except NoFile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile picture could not be found.",
        )

    content_type = picture.content_type

    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Unsupported profile picture format.",
        )

    return Response(
        content=picture.read(),
        media_type=content_type,
        headers={
            "Cache-Control": "private, no-store",
        },
    )


@router.delete("/profile-picture")
def delete_profile_picture(
    current_user: Annotated[dict, Depends(get_current_user)],
):
    picture_id = current_user.get("profile_picture_id")

    if not picture_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No profile picture has been uploaded.",
        )

    result = users.update_one(
        {"_id": current_user["_id"]},
        {
            "$unset": {
                "profile_picture_id": "",
            }
        },
    )

    if result.matched_count != 1:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User account could not be found.",
        )

    delete_gridfs_file(picture_id)

    return {
        "message": "Profile picture removed successfully.",
    }
