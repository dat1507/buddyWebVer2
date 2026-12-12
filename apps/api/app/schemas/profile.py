"""Validation contracts for partial own-profile persistence updates."""

from __future__ import annotations

from datetime import date
from typing import Self
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    StrictStr,
    ValidationInfo,
    field_validator,
    model_validator,
)

from app.models import StudentType
from app.schemas.profile_catalog import ProfileLanguageSelection
from app.schemas.profile_photo import ProfilePhotoResponse


class ProfilePreferences(BaseModel):
    """Bounded matching preferences without an arbitrary free-form data channel."""

    model_config = ConfigDict(extra="forbid")

    preferred_activity_ids: list[UUID] = Field(default_factory=list, max_length=20)

    @field_validator("preferred_activity_ids")
    @classmethod
    def reject_duplicate_activities(cls, value: list[UUID]) -> list[UUID]:
        if len(value) != len(set(value)):
            raise ValueError("Preferred activities must be unique.")
        return value


def _trim_required(value: str | None, *, field_name: str, maximum: int) -> str:
    if value is None:
        raise ValueError(f"{field_name} cannot be null.")
    candidate = value.strip()
    if not 1 <= len(candidate) <= maximum:
        raise ValueError(f"{field_name} must contain between 1 and {maximum} characters.")
    return candidate


def _trim_optional(value: str | None, *, field_name: str, maximum: int | None = None) -> str | None:
    if value is None:
        return None
    candidate = value.strip()
    if not candidate or (maximum is not None and len(candidate) > maximum):
        suffix = f" and at most {maximum} characters" if maximum is not None else ""
        raise ValueError(f"{field_name} must be non-blank{suffix}.")
    return candidate


class ProfileUpdate(BaseModel):
    """Allowlisted partial update with a required optimistic-concurrency version."""

    model_config = ConfigDict(extra="forbid")

    version: StrictInt = Field(ge=1)
    full_name: StrictStr | None = None
    display_name: StrictStr | None = None
    student_type: StudentType | None = None
    nationality: StrictStr | None = None
    major: StrictStr | None = None
    study_year: StrictInt | None = Field(default=None, ge=1, le=10)
    bio: StrictStr | None = None
    home_university: StrictStr | None = None
    arrival_date: date | None = None
    departure_date: date | None = None
    preferences: ProfilePreferences | None = None
    matching_opt_in: StrictBool | None = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str | None) -> str:
        return _trim_required(value, field_name="Full name", maximum=120)

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value: str | None) -> str | None:
        return _trim_optional(value, field_name="Display name", maximum=80)

    @field_validator("bio")
    @classmethod
    def validate_bio(cls, value: str | None) -> str | None:
        return _trim_optional(value, field_name="Bio", maximum=500)

    @field_validator("nationality", "major", "home_university")
    @classmethod
    def validate_optional_text(cls, value: str | None, info: ValidationInfo) -> str | None:
        raw_field_name = info.field_name or "profile_field"
        field_name = raw_field_name.replace("_", " ").title()
        return _trim_optional(value, field_name=field_name)

    @field_validator("student_type")
    @classmethod
    def reject_null_student_type(cls, value: StudentType | None) -> StudentType:
        if value is None:
            raise ValueError("Student type cannot be null.")
        return value

    @field_validator("matching_opt_in")
    @classmethod
    def reject_null_matching_opt_in(cls, value: bool | None) -> bool:
        if value is None:
            raise ValueError("Matching opt-in cannot be null.")
        return value

    @model_validator(mode="after")
    def require_one_change(self) -> Self:
        if not self.model_fields_set.difference({"version"}):
            raise ValueError("At least one profile field must be supplied.")
        return self


class OwnProfileResponse(BaseModel):
    """Editable fields from the authenticated user's profile, without account identifiers."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str | None
    display_name: str | None
    student_type: StudentType | None
    student_type_locked: bool = False
    nationality: str | None
    major: str | None
    study_year: int | None
    bio: str | None
    home_university: str | None
    arrival_date: date | None
    departure_date: date | None
    preferences: ProfilePreferences | None
    matching_opt_in: bool
    version: int
    avatar: ProfilePhotoResponse | None = None
    interest_ids: list[UUID] = Field(default_factory=list, max_length=20)
    languages: list[ProfileLanguageSelection] = Field(default_factory=list, max_length=10)
