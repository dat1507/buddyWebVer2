"""Convert saved compatibility snapshots, then remove the obsolete profile schedule.

Downgrade restores schema only. Original values require a protected pre-upgrade backup.
Keep conversion arithmetic frozen here; never import the evolving live scorer.
"""

from __future__ import annotations

from datetime import date
from fractions import Fraction
from math import isfinite
from typing import cast

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from sqlalchemy.engine import Connection

from alembic import context, op

revision = "0028_remove_availability"
down_revision = "0027_site_theme_tet"
branch_labels = None
depends_on = None

_NEW_WEIGHTS = {"interests": 40, "activities": 35, "major": 20, "languages": 5}
_OLD_WEIGHTS = {**_NEW_WEIGHTS, "major": 5, "availability": 15}
_LEGACY_KEYS = {*_OLD_WEIGHTS, "reference_week_start"}
_HALF_UNIT = Fraction(1, 2_000_000)
_FAILURE = "Availability snapshot migration validation failed."


def _number(value: object) -> Fraction:
    if type(value) not in (int, float):
        raise ValueError(_FAILURE)
    number = cast(int | float, value)
    if not 0 <= number <= 100 or not isfinite(number) or round(number, 6) != number:
        raise ValueError(_FAILURE)
    return Fraction(str(number))


def _project(value: Fraction) -> float:
    return round(float(value), 6)


def _rounded(value: Fraction) -> int:
    return (2 * value.numerator + value.denominator) // (2 * value.denominator)


def _signal(value: object, weight: int) -> tuple[Fraction, Fraction]:
    if not isinstance(value, dict) or set(value) != {"similarity", "weight", "points"}:
        raise ValueError(_FAILURE)
    if type(value["weight"]) is not int or value["weight"] != weight:
        raise ValueError(_FAILURE)
    similarity, points = _number(value["similarity"]), _number(value["points"])
    if similarity > 1 or points > weight:
        raise ValueError(_FAILURE)
    return similarity, points


def convert_snapshot(score: object, value: object) -> tuple[int, dict[str, object]]:
    """Validate either exact known format; produce one canonical four-signal snapshot."""
    if type(score) is not int or not 0 <= score <= 100:
        raise ValueError(_FAILURE)
    if not isinstance(value, dict):
        raise ValueError(_FAILURE)
    legacy = set(value) == _LEGACY_KEYS
    if not legacy and set(value) != set(_NEW_WEIGHTS):
        raise ValueError(_FAILURE)
    if legacy:
        week = value["reference_week_start"]
        if not isinstance(week, str):
            raise ValueError(_FAILURE)
        try:
            parsed = date.fromisoformat(week)
        except ValueError:
            raise ValueError(_FAILURE) from None
        if parsed.isoformat() != week or parsed.weekday() != 0:
            raise ValueError(_FAILURE)
    weights = _OLD_WEIGHTS if legacy else _NEW_WEIGHTS
    result: dict[str, object] = {}
    new_total = Fraction()
    old_retained_total = Fraction()
    for name, new_weight in _NEW_WEIGHTS.items():
        similarity, points = _signal(value[name], weights[name])
        if name in {"interests", "activities"}:
            exact = similarity.limit_denominator(40)
            if _project(exact) != float(similarity):
                raise ValueError(_FAILURE)
        else:
            if similarity not in (0, 1):
                raise ValueError(_FAILURE)
            exact = similarity
        if _project(exact * weights[name]) != float(points):
            raise ValueError(_FAILURE)
        new_points = exact * new_weight
        old_retained_total += exact * weights[name]
        new_total += new_points
        result[name] = {
            "similarity": _project(exact),
            "weight": new_weight,
            "points": _project(new_points),
        }
    if legacy:
        similarity, points = _signal(value["availability"], 15)
        # Similarity and points were rounded independently. Intersect their exact
        # six-decimal uncertainty intervals, rather than multiplying rounded floats.
        low = max(Fraction(), similarity - _HALF_UNIT, (points - _HALF_UNIT) / 15)
        high = min(Fraction(1), similarity + _HALF_UNIT, (points + _HALF_UNIT) / 15)
        lower_total, upper_total = old_retained_total + 15 * low, old_retained_total + 15 * high
        display_low = Fraction(score) - Fraction(1, 2)
        display_high = Fraction(score) + Fraction(1, 2)
        if low > high or upper_total < display_low or lower_total >= display_high:
            raise ValueError(_FAILURE)
    elif _rounded(new_total) != score:
        raise ValueError(_FAILURE)
    return _rounded(new_total), result


def _validate_schema(connection: Connection) -> None:
    column = connection.scalar(
        sa.text(
            "SELECT count(*) FROM pg_attribute WHERE attrelid='app_private.student_profiles'::regclass "
            "AND attname='availability' AND atttypid='jsonb'::regtype AND NOT attnotnull AND NOT attisdropped"
        )
    )
    check = connection.scalar(
        sa.text(
            "SELECT count(*) FROM pg_constraint WHERE conrelid='app_private.student_profiles'::regclass "
            "AND conname='ck_student_profiles_availability_object' AND contype='c'"
        )
    )
    unexpected = connection.scalar(
        sa.text(
            "SELECT count(*) FROM pg_depend d JOIN pg_attribute a ON a.attrelid=d.refobjid "
            "AND a.attnum=d.refobjsubid WHERE d.refclassid='pg_class'::regclass "
            "AND a.attrelid='app_private.student_profiles'::regclass AND a.attname='availability' "
            "AND NOT (d.classid='pg_constraint'::regclass AND d.objid IN "
            "(SELECT oid FROM pg_constraint WHERE conrelid=a.attrelid "
            "AND conname='ck_student_profiles_availability_object'))"
        )
    )
    if column != 1 or check != 1 or unexpected != 0:
        raise ValueError("Availability schema migration preflight failed.")


def upgrade() -> None:
    if context.is_offline_mode():
        raise RuntimeError(
            "Availability removal requires online data validation and protected recovery."
        )
    connection = op.get_bind()
    op.execute("SET LOCAL lock_timeout = '5s'")
    op.execute("SET LOCAL statement_timeout = '60s'")
    op.execute(
        "LOCK TABLE app_private.student_profiles, app_private.matches IN ACCESS EXCLUSIVE MODE"
    )
    _validate_schema(connection)
    # No filters: soft-deleted/retained historical relationships must convert too.
    selection = sa.text("SELECT id, score, score_breakdown FROM app_private.matches ORDER BY id")
    for row in connection.execute(selection).mappings():
        convert_snapshot(row["score"], row["score_breakdown"])
    update = sa.text(
        "UPDATE app_private.matches SET score=:score, score_breakdown=:snapshot WHERE id=:id"
    ).bindparams(sa.bindparam("snapshot", type_=postgresql.JSONB()))
    for row in connection.execute(selection).mappings():
        score, snapshot = convert_snapshot(row["score"], row["score_breakdown"])
        if score != row["score"] or snapshot != row["score_breakdown"]:
            connection.execute(update, {"id": row["id"], "score": score, "snapshot": snapshot})
    op.drop_constraint(
        "ck_student_profiles_availability_object",
        "student_profiles",
        schema="app_private",
        type_="check",
    )
    op.drop_column("student_profiles", "availability", schema="app_private")


def downgrade() -> None:
    """Schema-only recovery step; do not roll back code before restoring original data."""
    op.add_column(
        "student_profiles",
        sa.Column("availability", postgresql.JSONB(), nullable=True),
        schema="app_private",
    )
    op.create_check_constraint(
        "ck_student_profiles_availability_object",
        "student_profiles",
        "availability IS NULL OR jsonb_typeof(availability) = 'object'",
        schema="app_private",
    )
