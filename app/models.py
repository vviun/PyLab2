from enum import Enum

from pydantic import BaseModel, Field, field_validator


class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"


class StudentProfile(BaseModel):
    full_name: str = Field(..., min_length=3, max_length=80)
    group: str = Field(..., min_length=2, max_length=20)
    specialty: str = Field(..., min_length=2, max_length=120)
    study_year: int = Field(..., ge=1, le=6)

    @field_validator("full_name", "group", "specialty")
    @classmethod
    def validate_text_fields(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Поле не може бути порожнім.")
        return cleaned


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=6, max_length=64)
    role: UserRole = UserRole.USER
    student_profile: StudentProfile

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        allowed = cleaned.replace("_", "").replace("-", "")
        if not cleaned:
            raise ValueError("Ім'я користувача не може бути порожнім.")
        if not allowed.isalnum():
            raise ValueError(
                "Username може містити лише літери, цифри, дефіс або підкреслення."
            )
        return cleaned


class UserLogin(BaseModel):
    username: str = Field(..., min_length=3, max_length=20)
    password: str = Field(..., min_length=6, max_length=64)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Вкажіть username.")
        return cleaned


class StoredUser(BaseModel):
    username: str
    password_hash: str
    role: UserRole
    student_profile: StudentProfile | None = None


class PublicUser(BaseModel):
    username: str
    role: UserRole
    student_profile: StudentProfile | None = None
