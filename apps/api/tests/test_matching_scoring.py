"""REC-002 golden, property, boundary, and privacy tests."""

from __future__ import annotations

from fractions import Fraction
from inspect import signature
from uuid import UUID

import pytest

from app.models import LanguageProficiency, StudentType
from app.schemas.matching import (
    SafeMatchingAvatar,
    SafeMatchingLanguage,
    SafeMatchingPreference,
    SafeMatchingProfile,
)
from app.services.matching_eligibility import EligibleMatchingPrincipal
from app.services.matching_scoring import (
    COMPATIBILITY_WEIGHTS,
    CompatibilityScore,
    CompatibilityWeights,
    MatchingScoringError,
    score_eligible_pair,
)


def _catalog_preference(identifier: int, code: str) -> SafeMatchingPreference:
    return SafeMatchingPreference(
        id=UUID(int=identifier),
        code=code,
        label=code.title(),
        is_custom=False,
    )


def _custom_preference(label: str) -> SafeMatchingPreference:
    return SafeMatchingPreference(id=None, code=None, label=label, is_custom=True)


def _catalog_language(
    code: str,
    proficiency: LanguageProficiency = LanguageProficiency.INTERMEDIATE,
) -> SafeMatchingLanguage:
    return SafeMatchingLanguage(
        code=code,
        label=code.upper(),
        proficiency=proficiency,
        is_custom=False,
    )


def _custom_language(
    label: str,
    proficiency: LanguageProficiency = LanguageProficiency.INTERMEDIATE,
) -> SafeMatchingLanguage:
    return SafeMatchingLanguage(
        code=None,
        label=label,
        proficiency=proficiency,
        is_custom=True,
    )


def _profile(
    identifier: int,
    student_type: StudentType,
    *,
    interests: list[SafeMatchingPreference] | None = None,
    languages: list[SafeMatchingLanguage] | None = None,
    activities: list[SafeMatchingPreference] | None = None,
    major: str | None = None,
) -> SafeMatchingProfile:
    return SafeMatchingProfile(
        id=UUID(int=identifier),
        display_name=f"Buddy {identifier}",
        student_type=student_type,
        major=major,
        avatar=SafeMatchingAvatar(
            id=UUID(int=identifier + 10_000),
            width=640,
            height=480,
        ),
        interests=interests or [_catalog_preference(identifier + 20_000, "interest")],
        languages=languages or [_catalog_language(f"q{identifier:02d}")],
        activities=activities or [],
    )


def _principal(profile: SafeMatchingProfile, user_identifier: int) -> EligibleMatchingPrincipal:
    return EligibleMatchingPrincipal(
        user_id=UUID(int=user_identifier),
        profile_id=profile.id,
        student_type=profile.student_type,
    )


def _score(
    current: SafeMatchingProfile,
    candidate: SafeMatchingProfile,
) -> CompatibilityScore:
    return score_eligible_pair(
        _principal(current, 101),
        _principal(candidate, 202),
        current,
        candidate,
    )


def test_fixed_weights_are_exact_and_never_renormalized() -> None:
    weights = (
        COMPATIBILITY_WEIGHTS.interests,
        COMPATIBILITY_WEIGHTS.activities,
        COMPATIBILITY_WEIGHTS.languages,
        COMPATIBILITY_WEIGHTS.major,
    )

    assert weights == (40, 35, 5, 20)
    assert sum(weights) == 100


@pytest.mark.parametrize("changes", [{"major": 5}, {"major": 21}, {"major": -1}])
def test_invalid_weight_configuration_is_rejected(changes: dict[str, int]) -> None:
    with pytest.raises(ValueError, match="total 100"):
        CompatibilityWeights(**changes)


@pytest.mark.parametrize(
    ("with_activities", "left_major", "right_major", "expected"),
    [
        (True, "CS", "cs", 100),
        (False, "CS", "cs", 65),
        (True, None, "CS", 80),
        (True, "CS", None, 80),
        (False, None, None, 45),
        (False, "", "", 45),
        (False, " ", " ", 45),
    ],
)
def test_missing_signals_keep_the_fixed_denominator(
    with_activities: bool,
    left_major: str | None,
    right_major: str | None,
    expected: int,
) -> None:
    shared = _catalog_preference(99, "music")
    current = _profile(
        91,
        StudentType.VIETNAMESE,
        interests=[shared],
        languages=[_catalog_language("en")],
        activities=[shared] if with_activities else [],
        major=left_major,
    )
    candidate = _profile(
        92,
        StudentType.INTERNATIONAL,
        interests=[shared],
        languages=[_catalog_language("en")],
        activities=[shared],
        major=right_major,
    )
    assert _score(current, candidate).precise_score == expected


def test_exact_half_point_rounds_up_without_float_or_schedule_input() -> None:
    values = [_catalog_preference(index, "interest") for index in range(1, 17)]
    current = _profile(91, StudentType.VIETNAMESE, interests=values[:1])
    candidate = _profile(92, StudentType.INTERNATIONAL, interests=values)
    result = _score(current, candidate)
    assert result.precise_score == Fraction(5, 2)
    assert result.score == 3


def test_unrecognized_legacy_schedule_cannot_influence_the_scorer() -> None:
    shared = _catalog_preference(99, "music")
    current = _profile(91, StudentType.VIETNAMESE, interests=[shared])
    candidate = _profile(92, StudentType.INTERNATIONAL, interests=[shared])
    original = _score(current, candidate)
    # Model-copy bypass deliberately simulates stale internal objects, not accepted API input.
    stale = candidate.model_copy(update={"availability": {"timezone": "invalid", "slots": None}})
    assert _score(current, stale) == original
    assert set(original.breakdown.__dataclass_fields__) == {
        "interests",
        "activities",
        "major",
        "languages",
    }


def test_language_overlap_is_binary_and_ignores_proficiency() -> None:
    current = _profile(
        91,
        StudentType.VIETNAMESE,
        languages=[_catalog_language("en", LanguageProficiency.BEGINNER), _catalog_language("de")],
    )
    candidate = _profile(
        92,
        StudentType.INTERNATIONAL,
        languages=[_catalog_language("en", LanguageProficiency.NATIVE), _catalog_language("vi")],
    )
    assert _score(current, candidate).breakdown.languages.points == 5


def test_golden_fixture_produces_exact_breakdown_and_half_up_display_score() -> None:
    current = _profile(
        1,
        StudentType.VIETNAMESE,
        interests=[
            _catalog_preference(11, "art"),
            _catalog_preference(12, "music"),
        ],
        activities=[
            _catalog_preference(21, "hiking"),
            _catalog_preference(22, "cooking"),
        ],
        languages=[_catalog_language("de", LanguageProficiency.BEGINNER)],
        major="Computer   Science",
    )
    candidate = _profile(
        2,
        StudentType.INTERNATIONAL,
        interests=[
            _catalog_preference(12, "music"),
            _catalog_preference(13, "travel"),
        ],
        activities=[_catalog_preference(21, "hiking")],
        languages=[_catalog_language("de", LanguageProficiency.NATIVE)],
        major="ＣＯＭＰＵＴＥＲ science",
    )

    result = _score(current, candidate)

    assert result.breakdown.interests.similarity == Fraction(1, 3)
    assert result.breakdown.activities.similarity == Fraction(1, 2)
    assert result.breakdown.languages.similarity == 1
    assert result.breakdown.major.similarity == 1
    assert result.precise_score == Fraction(335, 6)
    assert result.score == 56


def test_perfect_and_disjoint_pairs_stay_inside_zero_to_100() -> None:
    shared_interest = _catalog_preference(31, "music")
    shared_activity = _catalog_preference(41, "hiking")
    current = _profile(
        3,
        StudentType.VIETNAMESE,
        interests=[shared_interest],
        activities=[shared_activity],
        languages=[_catalog_language("de")],
        major="Robotics",
    )
    perfect = _profile(
        4,
        StudentType.INTERNATIONAL,
        interests=[shared_interest],
        activities=[shared_activity],
        languages=[_catalog_language("de")],
        major="robotics",
    )
    disjoint = _profile(
        5,
        StudentType.INTERNATIONAL,
        interests=[_catalog_preference(32, "travel")],
        activities=[_catalog_preference(42, "chess")],
        languages=[_catalog_language("fr")],
        major="Literature",
    )

    perfect_score = _score(current, perfect)
    disjoint_score = _score(current, disjoint)

    assert perfect_score.precise_score == 100
    assert perfect_score.score == 100
    assert disjoint_score.precise_score == 0
    assert disjoint_score.score == 0


def test_missing_optional_signals_score_zero_without_weight_renormalization() -> None:
    shared_interest = _catalog_preference(51, "music")
    current = _profile(
        6,
        StudentType.VIETNAMESE,
        interests=[shared_interest],
        languages=[_catalog_language("en")],
    )
    candidate = _profile(
        7,
        StudentType.INTERNATIONAL,
        interests=[shared_interest],
        languages=[_catalog_language("en")],
    )

    result = _score(current, candidate)

    assert result.precise_score == 45
    assert result.breakdown.activities.points == 0
    assert result.breakdown.major.points == 0


def test_custom_unicode_identities_and_normalized_major_are_exact_signals() -> None:
    current = _profile(
        8,
        StudentType.VIETNAMESE,
        interests=[_custom_preference("Straße")],
        activities=[_custom_preference("Ｃｈｅｓｓ")],
        languages=[_custom_language("Thai", LanguageProficiency.BEGINNER)],
        major="Data\tScience",
    )
    candidate = _profile(
        9,
        StudentType.INTERNATIONAL,
        interests=[_custom_preference("STRASSE")],
        activities=[_custom_preference("Chess")],
        languages=[_custom_language(" thai ", LanguageProficiency.NATIVE)],
        major="  DATA  SCIENCE ",
    )

    result = _score(current, candidate)

    assert result.precise_score == 100
    assert result.breakdown.interests.similarity == 1
    assert result.breakdown.activities.similarity == 1
    assert result.breakdown.languages.similarity == 1
    assert result.breakdown.major.similarity == 1


def test_catalog_and_custom_language_namespaces_do_not_globalize_custom_values() -> None:
    current = _profile(
        10,
        StudentType.VIETNAMESE,
        languages=[_catalog_language("th")],
    )
    candidate = _profile(
        11,
        StudentType.INTERNATIONAL,
        languages=[_custom_language("th")],
    )

    result = _score(current, candidate)

    assert result.breakdown.languages.similarity == 0


def test_score_is_symmetric_repeatable_and_profile_id_independent_for_ties() -> None:
    shared_interest = _custom_preference("Board Games")
    current = _profile(
        14,
        StudentType.VIETNAMESE,
        interests=[shared_interest],
        languages=[_catalog_language("en")],
    )
    first_candidate = _profile(
        15,
        StudentType.INTERNATIONAL,
        interests=[shared_interest],
        languages=[_catalog_language("en")],
    )
    tied_candidate = _profile(
        16,
        StudentType.INTERNATIONAL,
        interests=[shared_interest],
        languages=[_catalog_language("en")],
    )

    first = _score(current, first_candidate)
    repeated = _score(current, first_candidate)
    reversed_pair = score_eligible_pair(
        _principal(first_candidate, 202),
        _principal(current, 101),
        first_candidate,
        current,
    )
    tie = _score(current, tied_candidate)

    assert first == repeated == reversed_pair == tie


@pytest.mark.parametrize(
    ("current_id", "candidate_id", "current_type", "candidate_type"),
    [
        (17, 17, StudentType.VIETNAMESE, StudentType.INTERNATIONAL),
        (17, 18, StudentType.VIETNAMESE, StudentType.VIETNAMESE),
        (17, 18, StudentType.INTERNATIONAL, StudentType.INTERNATIONAL),
    ],
)
def test_scorer_rejects_self_and_same_type_pairs(
    current_id: int,
    candidate_id: int,
    current_type: StudentType,
    candidate_type: StudentType,
) -> None:
    current = _profile(current_id, current_type)
    candidate = _profile(candidate_id, candidate_type)

    with pytest.raises(MatchingScoringError, match="eligible REC-001 pair"):
        _score(current, candidate)


def test_scorer_rejects_profile_principal_mismatch() -> None:
    current = _profile(19, StudentType.VIETNAMESE)
    candidate = _profile(20, StudentType.INTERNATIONAL)
    mismatched = EligibleMatchingPrincipal(
        user_id=UUID(int=303),
        profile_id=UUID(int=999),
        student_type=StudentType.INTERNATIONAL,
    )

    with pytest.raises(MatchingScoringError, match="eligible REC-001 pair"):
        score_eligible_pair(
            _principal(current, 101),
            mismatched,
            current,
            candidate,
        )


def test_oversized_major_is_bounded_and_cannot_create_a_positive_signal() -> None:
    oversized = "x" * 256
    current = _profile(21, StudentType.VIETNAMESE, major=oversized)
    candidate = _profile(22, StudentType.INTERNATIONAL, major=oversized)

    result = _score(current, candidate)

    assert result.breakdown.major.similarity == 0


def test_breakdown_exposes_no_profile_identity_or_normalized_signal_values() -> None:
    private_label = "Private Formula One Club"
    current = _profile(
        23,
        StudentType.VIETNAMESE,
        interests=[_custom_preference(private_label)],
    )
    candidate = _profile(
        24,
        StudentType.INTERNATIONAL,
        interests=[_custom_preference(private_label)],
    )

    result = _score(current, candidate)
    rendered = repr(result).lower()

    assert private_label.casefold() not in rendered
    assert str(current.id) not in rendered
    assert str(candidate.id) not in rendered
    assert "email" not in rendered
    assert "normalized_key" not in rendered
    assert tuple(signature(score_eligible_pair).parameters) == (
        "current",
        "candidate",
        "current_profile",
        "candidate_profile",
    )
