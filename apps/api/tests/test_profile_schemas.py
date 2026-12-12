"""Validation tests for allowlisted partial profile updates."""

from datetime import date
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.models import StudentType
from app.schemas import ProfilePreferences, ProfileUpdate


@pytest.mark.parametrize(
    "field_name",
    [
        "id",
        "user_id",
        "role",
        "completion",
        "percentage",
        "onboarding_completed_at",
        "deleted_at",
        "interests",
        "languages",
        "availability",
    ],
)
def test_profile_update_forbids_owner_authorization_and_derived_fields(field_name: str) -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        ProfileUpdate.model_validate(
            {"version": 1, "display_name": "Student", field_name: "untrusted"}
        )


@pytest.mark.parametrize("field_name", ["full_name", "student_type", "matching_opt_in"])
def test_profile_update_rejects_explicit_null_for_non_nullable_update_fields(
    field_name: str,
) -> None:
    with pytest.raises(ValidationError, match="cannot be null"):
        ProfileUpdate.model_validate({"version": 1, field_name: None})


def test_profile_update_distinguishes_omitted_fields_from_explicit_optional_null() -> None:
    update = ProfileUpdate.model_validate({"version": 4, "display_name": None})

    assert update.model_fields_set == {"version", "display_name"}
    assert update.display_name is None
    assert update.full_name is None


def test_profile_update_requires_version_and_at_least_one_change() -> None:
    with pytest.raises(ValidationError, match="Field required"):
        ProfileUpdate.model_validate({"full_name": "Student Name"})
    with pytest.raises(ValidationError, match="At least one profile field"):
        ProfileUpdate.model_validate({"version": 1})


def test_profile_update_normalizes_bounded_text_and_domain_values() -> None:
    update = ProfileUpdate.model_validate(
        {
            "version": 2,
            "full_name": "  Student Name  ",
            "display_name": "  Student  ",
            "bio": "  Hello  ",
            "student_type": "INTERNATIONAL",
            "study_year": 3,
            "arrival_date": "2026-10-01",
            "matching_opt_in": False,
        }
    )

    assert update.full_name == "Student Name"
    assert update.display_name == "Student"
    assert update.bio == "Hello"
    assert update.student_type is StudentType.INTERNATIONAL
    assert update.study_year == 3
    assert update.arrival_date == date(2026, 10, 1)
    assert update.matching_opt_in is False


def test_profile_preferences_are_bounded_structured_and_duplicate_free() -> None:
    activity_id = uuid4()
    preferences = ProfilePreferences.model_validate({"preferred_activity_ids": [str(activity_id)]})
    assert preferences.preferred_activity_ids == [activity_id]

    with pytest.raises(ValidationError, match="must be unique"):
        ProfilePreferences.model_validate(
            {"preferred_activity_ids": [str(activity_id), str(activity_id)]}
        )
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        ProfilePreferences.model_validate(
            {"preferred_activity_ids": [], "notes": "sensitive free-form data"}
        )
