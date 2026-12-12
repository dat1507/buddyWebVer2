"""Frozen snapshot arithmetic and fail-closed migration contracts; no database needed."""

from __future__ import annotations

from copy import deepcopy
from fractions import Fraction
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory

from alembic import command
from app.services.current_buddies import _compatibility_snapshot

ROOT = Path(__file__).resolve().parents[1]


def migration() -> ModuleType:
    directory = ScriptDirectory.from_config(Config(toml_file=ROOT / "pyproject.toml"))
    revision = directory.get_revision("0028_remove_availability")
    assert revision is not None
    return revision.module


def legacy(
    interests: Fraction = Fraction(1),
    activities: Fraction = Fraction(1),
    major: int = 1,
    languages: int = 1,
    availability: Fraction = Fraction(1),
) -> tuple[int, dict[str, Any]]:
    values = {
        "interests": interests,
        "activities": activities,
        "major": Fraction(major),
        "languages": Fraction(languages),
        "availability": availability,
    }
    weights = {"interests": 40, "activities": 35, "major": 5, "languages": 5, "availability": 15}
    total = sum((values[key] * weight for key, weight in weights.items()), Fraction())
    snapshot: dict[str, Any] = {
        key: {
            "similarity": round(float(values[key]), 6),
            "weight": weight,
            "points": round(float(values[key] * weight), 6),
        }
        for key, weight in weights.items()
    }
    snapshot["reference_week_start"] = "2026-09-28"
    return (2 * total.numerator + total.denominator) // (2 * total.denominator), snapshot


def test_all_bounded_jaccard_values_reconstruct_and_remain_idempotent() -> None:
    module = migration()
    for denominator in range(1, 41):
        for numerator in range(min(denominator, 20, 40 - denominator) + 1):
            similarity = Fraction(numerator, denominator)
            score, snapshot = legacy(similarity, similarity, availability=Fraction(1, 7))
            original = deepcopy(snapshot)
            new_score, converted = module.convert_snapshot(score, snapshot)
            exact = 75 * similarity + 25
            assert new_score == (2 * exact.numerator + exact.denominator) // (2 * exact.denominator)
            assert module.convert_snapshot(new_score, converted) == (new_score, converted)
            assert snapshot == original
            assert set(converted) == {"interests", "activities", "major", "languages"}
            assert sum(signal["weight"] for signal in converted.values()) == 100
            assert _compatibility_snapshot(converted).major.weight == 20


@pytest.mark.parametrize(
    ("interests", "activities", "major", "languages", "availability", "expected"),
    [
        (Fraction(1), Fraction(1), 1, 1, Fraction(1), 100),
        (Fraction(0), Fraction(0), 0, 0, Fraction(1), 0),
        (Fraction(1), Fraction(0), 1, 1, Fraction(0), 65),
        (Fraction(1), Fraction(1), 0, 1, Fraction(0), 80),
        (Fraction(1), Fraction(0), 0, 1, Fraction(0), 45),
        (Fraction(1, 4), Fraction(1, 2), 1, 1, Fraction(0), 53),
        (Fraction(1, 3), Fraction(1, 30), 0, 0, Fraction(0), 15),
    ],
)
def test_exact_weights_missing_signals_and_half_up_boundary(
    interests: Fraction,
    activities: Fraction,
    major: int,
    languages: int,
    availability: Fraction,
    expected: int,
) -> None:
    score, snapshot = legacy(interests, activities, major, languages, availability)
    assert migration().convert_snapshot(score, snapshot)[0] == expected


@pytest.mark.parametrize(
    "case",
    [
        "unknown key",
        "missing signal",
        "wrong weight",
        "boolean weight",
        "wrong points",
        "nonbinary major",
        "nonbinary language",
        "invalid jaccard",
        "nan",
        "infinity",
        "huge integer",
        "string number",
        "boolean number",
        "invalid week",
        "nonmonday",
        "missing week",
        "bad availability points",
        "negative",
        "too precise",
        "null signal",
        "wrong total",
        "boolean score",
        "extra signal key",
    ],
)
def test_malformed_legacy_data_is_sanitized_and_rejected(case: str) -> None:
    score, snapshot = legacy()
    if case == "unknown key":
        snapshot["private-marker"] = 1
    if case == "missing signal":
        del snapshot["interests"]
    if case == "wrong weight":
        snapshot["major"]["weight"] = 20
    if case == "boolean weight":
        snapshot["major"]["weight"] = True
    if case == "wrong points":
        snapshot["interests"]["points"] = 39
    if case == "nonbinary major":
        snapshot["major"].update(similarity=0.5, points=2.5)
    if case == "nonbinary language":
        snapshot["languages"].update(similarity=0.5, points=2.5)
    if case == "invalid jaccard":
        snapshot["interests"].update(similarity=0.123456, points=4.93824)
    if case == "nan":
        snapshot["interests"]["similarity"] = float("nan")
    if case == "infinity":
        snapshot["interests"]["points"] = float("inf")
    if case == "huge integer":
        snapshot["interests"]["points"] = 10**500
    if case == "string number":
        snapshot["interests"]["similarity"] = "private-marker"
    if case == "boolean number":
        snapshot["interests"]["similarity"] = True
    if case == "invalid week":
        snapshot["reference_week_start"] = "2026-02-31"
    if case == "nonmonday":
        snapshot["reference_week_start"] = "2026-09-29"
    if case == "missing week":
        del snapshot["reference_week_start"]
    if case == "bad availability points":
        snapshot["availability"]["points"] = 0
    if case == "negative":
        snapshot["activities"]["similarity"] = -1
    if case == "too precise":
        snapshot["activities"]["similarity"] = 0.3333331
    if case == "null signal":
        snapshot["activities"] = None
    if case == "wrong total":
        score = 99
    if case == "extra signal key":
        snapshot["interests"]["private-marker"] = 1
    value: object = True if case == "boolean score" else score
    with pytest.raises(ValueError, match="snapshot migration validation failed") as caught:
        migration().convert_snapshot(value, snapshot)
    assert "private-marker" not in str(caught.value)


def test_converted_snapshot_rejects_inconsistent_score_and_points() -> None:
    module = migration()
    score, snapshot = module.convert_snapshot(*legacy())
    with pytest.raises(ValueError):
        module.convert_snapshot(score - 1, snapshot)
    snapshot["major"]["points"] = 5
    with pytest.raises(ValueError):
        module.convert_snapshot(score, snapshot)


def test_offline_upgrade_cannot_emit_an_unvalidated_destructive_migration(capsys: Any) -> None:
    config = Config(toml_file=ROOT / "pyproject.toml")
    config.set_main_option("sqlalchemy.url", "postgresql+asyncpg://localhost/offline_synthetic")
    with pytest.raises(RuntimeError, match="requires online data validation"):
        command.upgrade(config, "0027_site_theme_tet:0028_remove_availability", sql=True)
    output = capsys.readouterr().out.lower()
    assert "drop column" not in output and "update app_private.matches" not in output
