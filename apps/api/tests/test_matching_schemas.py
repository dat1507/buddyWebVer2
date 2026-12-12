"""Privacy boundary tests for REC-001 candidate projections."""

from __future__ import annotations

from uuid import UUID

import pytest
from pydantic import ValidationError

from app.models import LanguageProficiency, StudentType
from app.schemas.matching import (
    SafeMatchingAvatar,
    SafeMatchingLanguage,
    SafeMatchingPreference,
    SafeMatchingProfile,
)

PROFILE_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
PHOTO_ID = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")
INTEREST_ID = UUID("cccccccc-cccc-4ccc-8ccc-cccccccccccc")


def _safe_profile() -> SafeMatchingProfile:
    return SafeMatchingProfile(
        id=PROFILE_ID,
        display_name="Buddy",
        full_name="Buddy Example",
        student_type=StudentType.INTERNATIONAL,
        bio="About Buddy",
        major="Computer Science",
        study_year=2,
        nationality="German",
        home_university="Example University",
        avatar=SafeMatchingAvatar(id=PHOTO_ID, width=640, height=640),
        interests=[
            SafeMatchingPreference(
                id=INTEREST_ID,
                code="photography",
                label="Photography",
                is_custom=False,
            ),
            SafeMatchingPreference(
                id=None,
                code=None,
                label="Formula 1",
                is_custom=True,
            ),
        ],
        languages=[
            SafeMatchingLanguage(
                code=None,
                label="Thai",
                proficiency=LanguageProficiency.INTERMEDIATE,
                is_custom=True,
            )
        ],
        activities=[],
    )


def test_candidate_projection_is_an_explicit_privacy_allowlist() -> None:
    payload = _safe_profile().model_dump(mode="json")

    assert set(payload) == {
        "id",
        "display_name",
        "full_name",
        "student_type",
        "bio",
        "major",
        "study_year",
        "nationality",
        "home_university",
        "avatar",
        "interests",
        "languages",
        "activities",
    }
    rendered = repr(payload).lower()
    for private_name in (
        "email",
        "password",
        "session",
        "csrf",
        "normalized_key",
        "user_id",
        "deleted_at",
    ):
        assert private_name not in rendered


@pytest.mark.parametrize("field", ["interests", "languages"])
@pytest.mark.parametrize("value", [None, []])
def test_missing_required_signals_remain_ineligible(field: str, value: object) -> None:
    payload = _safe_profile().model_dump()
    payload[field] = value
    with pytest.raises(ValidationError):
        SafeMatchingProfile.model_validate(payload)


def test_schedule_is_no_longer_an_allowed_matching_input() -> None:
    payload = _safe_profile().model_dump()
    payload["availability"] = None
    with pytest.raises(ValidationError):
        SafeMatchingProfile.model_validate(payload)


def test_candidate_and_preference_contracts_reject_unallowlisted_fields() -> None:
    payload = _safe_profile().model_dump()
    payload["email"] = "private@example.com"
    with pytest.raises(ValidationError):
        SafeMatchingProfile.model_validate(payload)

    with pytest.raises(ValidationError):
        SafeMatchingPreference.model_validate(
            {
                "id": None,
                "code": None,
                "label": "Formula 1",
                "is_custom": True,
                "normalized_key": "formula 1",
            }
        )


@pytest.mark.parametrize(
    "payload",
    [
        {"id": None, "code": "music", "label": "Music", "is_custom": False},
        {"id": INTEREST_ID, "code": None, "label": "Music", "is_custom": False},
        {"id": INTEREST_ID, "code": "music", "label": "Music", "is_custom": True},
    ],
)
def test_preference_identity_cannot_mix_custom_and_catalog_values(
    payload: dict[str, object],
) -> None:
    with pytest.raises(ValidationError):
        SafeMatchingPreference.model_validate(payload)
