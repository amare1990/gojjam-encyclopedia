from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    affiliation: str | None = Field(default=None, max_length=200)


class UserProfileUpdate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    affiliation: str | None = Field(default=None, max_length=200)

    model_config = ConfigDict(extra="forbid")

class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)

    model_config = ConfigDict(extra="forbid")


class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    affiliation: str | None = None
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class KeywordCreate(BaseModel):
    word: str
    definition: str
    category: str | None = None
    pronunciation: str | None = None

class KeywordUpdate(BaseModel):
    word: str = Field(min_length=1)
    definition: str = Field(min_length=1)
    category: str | None = None
    pronunciation: str | None = None


class KeywordDecision(BaseModel):
    decision: str
    comment: str | None = None


class ManuscriptCreate(BaseModel):
    keyword_id: str = Field(min_length=1)
    title: str = Field(min_length=1, max_length=250)
    abstract: str = Field(min_length=1)
    content: str = Field(min_length=1)


class ReviewCreate(BaseModel):
    recommendation: Literal["pass", "revise", "reject"]
    comments: str = Field(min_length=1, max_length=10000)


class EditorialAssignment(BaseModel):
    editor_id: str
    editor_type: str


class EditorialDecision(BaseModel):
    decision: str
    comments: str | None = None


class VolumeCreate(BaseModel):
    title: str
    description: str | None = None
    manuscript_ids: list[str] = Field(default_factory=list)


class BoardDecision(BaseModel):
    decision: str
    comments: str | None = None


class AnnouncementCreate(BaseModel):
    title: str
    message: str
    target_role: str | None = None
