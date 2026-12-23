from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    affiliation: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class KeywordCreate(BaseModel):
    word: str
    definition: str
    category: Optional[str] = None
    pronunciation: Optional[str] = None


class KeywordDecision(BaseModel):
    decision: str
    comment: Optional[str] = None


class ManuscriptCreate(BaseModel):
    keyword_id: str
    title: str
    abstract: str
    content: str


class ReviewCreate(BaseModel):
    recommendation: str
    comments: str


class EditorialAssignment(BaseModel):
    editor_id: str
    editor_type: str


class EditorialDecision(BaseModel):
    decision: str
    comments: Optional[str] = None


class VolumeCreate(BaseModel):
    title: str
    description: Optional[str] = None
    manuscript_ids: List[str] = Field(default_factory=list)


class BoardDecision(BaseModel):
    decision: str
    comments: Optional[str] = None


class AnnouncementCreate(BaseModel):
    title: str
    message: str
    target_role: Optional[str] = None
