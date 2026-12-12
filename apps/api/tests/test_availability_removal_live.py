"""Opt-in AV005 acceptance: fresh synthetic databases in the task-only loopback cluster.

Set AV005_TEST_PORT only for .local/task05/pgdata. Existing databases are never reused/deleted.
The owning harness stops this disposable cluster; historical forward-only revisions stay intact.
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
from fractions import Fraction
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import asyncpg  # type: ignore[import-untyped]
import pytest
from alembic.config import Config
from sqlalchemy import select
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool
from test_availability_removal_migration import legacy, migration
from test_semester_database_backup_live import _exercise, _seed_source

from alembic import command
from app.models import StudentProfile, User
from app.services.buddy_access import VerifiedBuddyPrincipal
from app.services.current_buddies import _compatibility_snapshot, list_current_buddies

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
PG_BIN = WORKSPACE.parent / "task04b-pg17" / "pgsql" / "bin"
RUN_ID = uuid4().hex[:8]
DATABASES = ("av005_source", "av005_stage", "av005_recovery", "sem002_source", "sem002_target")


def _port() -> int:
    value = os.getenv("AV005_TEST_PORT")
    if value is None:
        pytest.skip("AV005_TEST_PORT enables only the disposable Task05 cluster.")
    assert value.isdigit() and 49152 <= int(value) <= 65535
    return int(value)


def _url(database: str) -> URL:
    assert database in (*DATABASES, "postgres")
    return URL.create(
        "postgresql+asyncpg",
        username="sem002_runner",
        password="",
        host="127.0.0.1",
        port=_port(),
        database="postgres" if database == "postgres" else f"{database}_{RUN_ID}",
        query={"ssl": "disable"},
    )


async def _connect(database: str) -> Any:
    assert database in (*DATABASES, "postgres")
    connection = await asyncpg.connect(
        host="127.0.0.1",
        port=_port(),
        user="sem002_runner",
        database="postgres" if database == "postgres" else f"{database}_{RUN_ID}",
        ssl=False,
    )
    directory = await connection.fetchval("SHOW data_directory")
    assert Path(directory).resolve() == (WORKSPACE / ".local/task05/pgdata").resolve()
    return connection


def _migrate(database: str, revision: str, *, down: bool = False) -> None:
    config = Config(toml_file=ROOT / "pyproject.toml")
    config.set_main_option("sqlalchemy.url", _url(database).render_as_string(False))
    (command.downgrade if down else command.upgrade)(config, revision)


async def _create() -> None:
    connection = await _connect("postgres")
    try:
        existing = {
            row["datname"] for row in await connection.fetch("SELECT datname FROM pg_database")
        }
        assert not any(f"{name}_{RUN_ID}" in existing for name in DATABASES)
        for name in ("anon", "authenticated", "service_role"):
            if not await connection.fetchval("SELECT 1 FROM pg_roles WHERE rolname=$1", name):
                await connection.execute(f'CREATE ROLE "{name}" NOLOGIN')
        for name in DATABASES:
            await connection.execute(f'CREATE DATABASE "{name}_{RUN_ID}"')
    finally:
        await connection.close()


async def _seed(database: str) -> dict[str, UUID]:
    engine = create_async_engine(_url(database), poolclass=NullPool)
    try:
        ids = await _seed_source(engine)
    finally:
        await engine.dispose()
    connection = await _connect(database)
    try:
        for index in (3, 4, 5):
            user, profile, invitation, match, conversation = (uuid4() for _ in range(5))
            ids[f"match_{index}"] = match
            await connection.execute(
                "INSERT INTO app_private.users(id,email,password_hash,role,email_verified,semester_id) "
                "VALUES($1,$2,'synthetic-only','USER',true,$3)",
                user,
                f"av005-{index}@example.invalid",
                ids["semester"],
            )
            await connection.execute(
                "INSERT INTO app_private.student_profiles(id,user_id,full_name,student_type,availability) "
                "VALUES($1,$2,'Synthetic peer','INTERNATIONAL',$3::jsonb)",
                profile,
                user,
                json.dumps({"timezone": "ignored-legacy-zone", "slots": None}),
            )
            await connection.execute(
                "INSERT INTO app_private.matching_invitations(id,sender_id,recipient_id,message,status,expires_at,responded_at) "
                "VALUES($1,$2,$3,'Synthetic invitation','ACCEPTED',now()+interval '7 days',now())",
                invitation,
                ids["user_one"],
                user,
            )
            score, snapshot = legacy(Fraction(1, 3), Fraction(1, 30), 0, 0, Fraction(0))
            if index == 5:
                score, snapshot = migration().convert_snapshot(score, snapshot)
            if index == 4:
                await connection.execute(
                    "UPDATE app_private.student_profiles SET deleted_at=now() WHERE id=$1", profile
                )
            await connection.execute(
                "INSERT INTO app_private.matches(id,participant_one_user_id,participant_two_user_id,participant_one_profile_id,"
                "participant_two_profile_id,accepted_invitation_id,semester_id,score,score_breakdown,activated_at,deleted_at) "
                "VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9::jsonb,now(),CASE WHEN $10 THEN now() ELSE NULL END)",
                match,
                ids["user_one"],
                user,
                ids["profile_one"],
                profile,
                invitation,
                ids["semester"],
                score,
                json.dumps(snapshot),
                index == 4,
            )
            await connection.execute(
                "INSERT INTO app_private.buddy_conversations(id,match_id,semester_id) VALUES($1,$2,$3)",
                conversation,
                match,
                ids["semester"],
            )
        score, snapshot = legacy(Fraction(1), Fraction(1, 2), 1, 1, Fraction(1, 7))
        await connection.execute(
            "UPDATE app_private.matches SET score=$1,score_breakdown=$2::jsonb WHERE id=$3",
            score,
            json.dumps(snapshot),
            ids["match"],
        )
        await connection.execute(
            "UPDATE app_private.student_profiles SET availability=$1::jsonb WHERE id=$2",
            json.dumps(
                {
                    "timezone": "UTC",
                    "slots": [{"weekday": 7, "start_minute": 1380, "end_minute": 60}],
                }
            ),
            ids["profile_one"],
        )
        return ids
    finally:
        await connection.close()


async def _state(database: str) -> dict[str, Any]:
    connection = await _connect(database)
    try:
        fingerprints = {}
        tables = await connection.fetch(
            "SELECT tablename FROM pg_tables WHERE schemaname='app_private' ORDER BY tablename"
        )
        for row in tables:
            table = row["tablename"]
            assert table.replace("_", "").isalnum()
            omit = (
                " - 'availability'"
                if table == "student_profiles"
                else " - 'score' - 'score_breakdown'"
                if table == "matches"
                else ""
            )
            fingerprints[table] = tuple(
                await connection.fetchrow(
                    f"SELECT count(*),md5(COALESCE(jsonb_agg(doc ORDER BY doc::text)::text,'[]')) "
                    f'FROM (SELECT to_jsonb(t){omit} AS doc FROM app_private."{table}" t) q'
                )
            )
        security = {}
        queries = {
            "rls": "SELECT relname,relrowsecurity,relforcerowsecurity FROM pg_class JOIN pg_namespace n ON n.oid=relnamespace WHERE n.nspname='app_private' ORDER BY relname",
            "policies": "SELECT tablename,policyname,permissive,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname='app_private' ORDER BY tablename,policyname",
            "grants": "SELECT grantee,table_name,privilege_type,is_grantable FROM information_schema.role_table_grants WHERE table_schema='app_private' ORDER BY 1,2,3",
            "constraints": "SELECT conname,pg_get_constraintdef(c.oid) FROM pg_constraint c JOIN pg_namespace n ON n.oid=c.connamespace WHERE n.nspname='app_private' AND conname<>'ck_student_profiles_availability_object' ORDER BY conname",
            "triggers": "SELECT tgname,pg_get_triggerdef(t.oid) FROM pg_trigger t JOIN pg_class c ON c.oid=tgrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='app_private' AND NOT tgisinternal ORDER BY tgname",
        }
        for name, query in queries.items():
            security[name] = [tuple(row) for row in await connection.fetch(query)]
        return {"data": fingerprints, "security": security}
    finally:
        await connection.close()


async def _privacy_probe(database: str) -> None:
    connection = await _connect(database)
    try:
        await connection.execute("SET ROLE vgu_buddy_runtime")
        assert await connection.fetchval("SELECT count(*) FROM app_private.student_profiles") == 5
        await connection.execute("RESET ROLE")
        for role in ("anon", "authenticated"):
            await connection.execute(f'SET ROLE "{role}"')
            with pytest.raises(asyncpg.InsufficientPrivilegeError):
                await connection.fetchval("SELECT count(*) FROM app_private.student_profiles")
            await connection.execute("RESET ROLE")
    finally:
        await connection.close()


async def _canonical_checks(database: str) -> dict[tuple[str, str], str]:
    """PostgreSQL reparses BETWEEN-expanded pg_dump text with flatter AND grouping."""
    connection = await _connect(database)
    try:
        checks = await connection.fetch(
            "SELECT relname,conname,pg_get_constraintdef(c.oid) AS definition FROM pg_constraint c "
            "JOIN pg_class t ON t.oid=c.conrelid JOIN pg_namespace n ON n.oid=c.connamespace "
            "WHERE n.nspname='app_private' AND contype='c' ORDER BY relname,conname"
        )
        result = {}
        for row in checks:
            table = row["relname"]
            assert table.replace("_", "").isalnum()
            async with connection.transaction():
                await connection.execute(
                    f'CREATE TEMP TABLE av005_check (LIKE app_private."{table}") ON COMMIT DROP'
                )
                await connection.execute(
                    f"ALTER TABLE av005_check ADD CONSTRAINT canonical {row['definition']}"
                )
                result[(table, row["conname"])] = await connection.fetchval(
                    "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='pg_temp.av005_check'::regclass AND conname='canonical'"
                )
        return result
    finally:
        await connection.close()


async def _recovery_rows(database: str) -> tuple[list[Any], list[Any]]:
    connection = await _connect(database)
    try:
        return (
            await connection.fetch(
                "SELECT id,availability::text FROM app_private.student_profiles ORDER BY id"
            ),
            await connection.fetch(
                "SELECT id,score,score_breakdown::text FROM app_private.matches ORDER BY id"
            ),
        )
    finally:
        await connection.close()


async def _assert_converted(database: str, originals: list[Any], ids: dict[str, UUID]) -> None:
    connection = await _connect(database)
    try:
        assert (
            await connection.fetchval("SELECT version_num FROM alembic_version")
            == "0028_remove_availability"
        )
        assert not await connection.fetchval(
            "SELECT 1 FROM information_schema.columns WHERE table_schema='app_private' AND table_name='student_profiles' AND column_name='availability'"
        )
        for row in originals:
            actual = await connection.fetchrow(
                "SELECT score,score_breakdown::text FROM app_private.matches WHERE id=$1", row[0]
            )
            expected = migration().convert_snapshot(row[1], json.loads(row[2]))
            assert (actual[0], json.loads(actual[1])) == expected
            _compatibility_snapshot(expected[1])
    finally:
        await connection.close()
    engine = create_async_engine(_url(database), poolclass=NullPool)
    try:
        async with AsyncSession(engine) as session:
            user = await session.get(User, ids["user_one"])
            profile = await session.get(StudentProfile, ids["profile_one"])
            assert user is not None and profile is not None
            result = await list_current_buddies(
                session,
                VerifiedBuddyPrincipal(user=user, profile=profile),
                locale="en",
                page=1,
                page_size=20,
            )
            assert result.total == 3 and len(result.items) == 3
            assert len((await session.scalars(select(StudentProfile))).all()) == 5
    finally:
        await engine.dispose()


def _pg(program: str, *arguments: str) -> None:
    environment = {
        **os.environ,
        "PGHOST": "127.0.0.1",
        "PGPORT": str(_port()),
        "PGUSER": "sem002_runner",
    }
    arguments = tuple(
        f"{arg}_{RUN_ID}"
        if arg in DATABASES
        else f"--dbname=av005_recovery_{RUN_ID}"
        if arg == "--dbname=av005_recovery"
        else arg
        for arg in arguments
    )
    result = subprocess.run(
        [str(PG_BIN / f"{program}.exe"), *arguments],
        env=environment,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, f"Synthetic {program} failed (output withheld)."


def test_isolated_upgrade_atomicity_recovery_and_semester_backup(tmp_path: Path) -> None:
    asyncio.run(_create())
    for database in ("av005_source", "av005_stage"):
        _migrate(database, "0027_site_theme_tet")
        ids = asyncio.run(_seed(database))
        baseline = asyncio.run(_state(database))
        baseline_checks = asyncio.run(_canonical_checks(database))
        asyncio.run(_privacy_probe(database))
        profiles, matches = asyncio.run(_recovery_rows(database))

        # Malformed retained data must roll back both data rewrite and schema/head.
        async def corrupt_then_fix(
            *, fix: bool, database: str = database, matches: list[Any] = matches
        ) -> None:
            connection = await _connect(database)
            try:
                if fix:
                    assert (
                        await connection.fetchval("SELECT version_num FROM alembic_version")
                        == "0027_site_theme_tet"
                    )
                target = matches[-1]
                await connection.execute(
                    "UPDATE app_private.matches SET score_breakdown=$1::jsonb WHERE id=$2",
                    target[2] if fix else '{"private-marker":true}',
                    target[0],
                )
            finally:
                await connection.close()

        asyncio.run(corrupt_then_fix(fix=False))
        with pytest.raises(ValueError, match="snapshot migration validation failed"):
            _migrate(database, "head")
        asyncio.run(corrupt_then_fix(fix=True))
        assert asyncio.run(_state(database)) == baseline
        assert asyncio.run(_recovery_rows(database)) == (profiles, matches)

        async def dependency_index(*, create: bool, database: str = database) -> None:
            connection = await _connect(database)
            try:
                await connection.execute(
                    "CREATE INDEX av005_unexpected_dep ON app_private.student_profiles(availability)"
                    if create
                    else "DROP INDEX app_private.av005_unexpected_dep"
                )
            finally:
                await connection.close()

        asyncio.run(dependency_index(create=True))
        with pytest.raises(ValueError, match="schema migration preflight failed"):
            _migrate(database, "head")
        asyncio.run(dependency_index(create=False))
        assert asyncio.run(_state(database)) == baseline
        assert asyncio.run(_recovery_rows(database)) == (profiles, matches)
        dump = tmp_path / f"{database}-old-head.dump"
        _pg("pg_dump", "--format=custom", "--no-owner", f"--file={dump}", database)
        _migrate(database, "head")
        config = Config(toml_file=ROOT / "pyproject.toml")
        config.set_main_option("sqlalchemy.url", _url(database).render_as_string(False))
        command.check(config)
        assert asyncio.run(_state(database)) == baseline
        asyncio.run(_assert_converted(database, matches, ids))
        asyncio.run(_privacy_probe(database))
        _migrate(database, "0027_site_theme_tet", down=True)
        assert all(row[1] is None for row in asyncio.run(_recovery_rows(database))[0])

        async def targeted_recover(
            database: str = database,
            ids: dict[str, UUID] = ids,
            profiles: list[Any] = profiles,
            matches: list[Any] = matches,
        ) -> None:
            connection = await _connect(database)
            try:
                async with connection.transaction():
                    await connection.execute(
                        "UPDATE app_private.student_profiles SET bio='Later unrelated edit' WHERE id=$1",
                        ids["profile_two"],
                    )
                    for row in profiles:
                        await connection.execute(
                            "UPDATE app_private.student_profiles SET availability=$1::jsonb WHERE id=$2",
                            row[1],
                            row[0],
                        )
                    for row in matches:
                        await connection.execute(
                            "UPDATE app_private.matches SET score=$1,score_breakdown=$2::jsonb WHERE id=$3",
                            row[1],
                            row[2],
                            row[0],
                        )
                    assert (
                        await connection.fetchval(
                            "SELECT bio FROM app_private.student_profiles WHERE id=$1",
                            ids["profile_two"],
                        )
                        == "Later unrelated edit"
                    )
            finally:
                await connection.close()

        asyncio.run(targeted_recover())
        assert asyncio.run(_recovery_rows(database)) == (profiles, matches)
        _migrate(database, "head")
        asyncio.run(_assert_converted(database, matches, ids))
        if database == "av005_source":
            _pg("pg_restore", "--no-owner", "--dbname=av005_recovery", str(dump))
            assert asyncio.run(_recovery_rows("av005_recovery")) == (profiles, matches)
            restored_state = asyncio.run(_state("av005_recovery"))
            assert restored_state["data"] == baseline["data"]
            for category, expected in baseline["security"].items():
                actual = restored_state["security"][category]
                if category == "constraints":
                    assert asyncio.run(_canonical_checks("av005_recovery")) == baseline_checks
                    actual = [row for row in actual if not row[1].startswith("CHECK (")]
                    expected = [row for row in expected if not row[1].startswith("CHECK (")]
                assert actual == expected, category
    # Exercise the actual native binary COPY + avatar/integrity/verification lifecycle at new head.
    for database in ("sem002_source", "sem002_target"):
        _migrate(database, "head")
    asyncio.run(
        _exercise(_url("sem002_source"), _url("sem002_target"), tmp_path / "semester-artifacts")
    )
