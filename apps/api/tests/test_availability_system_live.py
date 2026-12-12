"""Task06 real migrated PostgreSQL + HTTP flow; synthetic loopback cluster only."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator
from pathlib import Path
from uuid import uuid4

import pytest
from alembic.config import Config
from httpx2 import ASGITransport, AsyncClient
from pydantic import SecretBytes
from sqlalchemy import text
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool
from test_invitation_acceptance_live import _seed_eligible_participants

from alembic import command
from app.core.config import (
    AuthTokenSettings,
    CsrfSettings,
    get_auth_token_settings,
    get_csrf_settings,
)
from app.core.database import get_database_session
from app.main import app
from app.models import UserRole
from app.services.csrf import CSRF_HEADER_NAME, create_session_csrf_token, csrf_cookie_name
from app.services.tokens import DEVELOPMENT_ACCESS_COOKIE_NAME, create_token_pair

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://testserver"
WEIGHTS = {"interests": 40, "activities": 35, "major": 20, "languages": 5}


def _url() -> str:
    port = os.getenv("AV006_TEST_PORT")
    if port is None:
        pytest.skip("AV006_TEST_PORT enables the disposable Task06 cluster only.")
    assert port.isdigit() and 49152 <= int(port) <= 65535
    return URL.create(
        "postgresql+asyncpg",
        username="av006_runner",
        password="",
        host="127.0.0.1",
        port=int(port),
        database="buddy_av006_local",
        query={"ssl": "disable"},
    ).render_as_string(hide_password=False)


async def _guard(url: str) -> None:
    engine = create_async_engine(url, poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            directory = await connection.scalar(text("SHOW data_directory"))
            assert isinstance(directory, str)
            cluster = os.getenv("AV006_CLUSTER_SUBDIR", "task06")
            assert cluster in {"task05", "task06"}
            assert (
                Path(directory).resolve()
                == (ROOT.parents[1] / f".local/{cluster}/pgdata").resolve()
            )
            assert not await connection.scalar(
                text("SELECT to_regclass('app_private.student_profiles')")
            )
    finally:
        await engine.dispose()


async def _exercise(url: str) -> None:
    engine = create_async_engine(url, poolclass=NullPool)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    users, profiles = await _seed_eligible_participants(engine, count=4)
    auth = AuthTokenSettings(signing_key=SecretBytes(bytes(range(32))), secure_cookies=False)
    csrf = CsrfSettings(
        signing_key=SecretBytes(bytes(reversed(range(32)))),
        secure_cookies=False,
        trusted_origins=(ORIGIN,),
    )

    async def db() -> AsyncIterator[AsyncSession]:
        async with factory() as session:
            await session.execute(text("SET LOCAL ROLE vgu_buddy_runtime"))
            yield session

    def client(index: int | None, *, send_csrf: bool = True) -> AsyncClient:
        cookies: dict[str, str] = {}
        headers: dict[str, str] = {}
        if index is not None:
            pair = create_token_pair(users[index], UserRole.USER, auth)
            token = create_session_csrf_token(pair.session_id, csrf)
            cookies = {
                DEVELOPMENT_ACCESS_COOKIE_NAME: pair.access_token,
                csrf_cookie_name(csrf): token.value,
            }
            if send_csrf:
                headers = {"Origin": ORIGIN, CSRF_HEADER_NAME: token.value}
        return AsyncClient(
            transport=ASGITransport(app=app), base_url=ORIGIN, cookies=cookies, headers=headers
        )

    app.dependency_overrides[get_database_session] = db
    app.dependency_overrides[get_auth_token_settings] = lambda: auth
    app.dependency_overrides[get_csrf_settings] = lambda: csrf
    try:
        async with (
            client(0) as sender,
            client(1) as recipient,
            client(2) as outsider,
            client(None) as anonymous,
            client(0, send_csrf=False) as no_csrf,
        ):
            assert (await anonymous.get("/api/profile")).status_code == 401
            profile = await sender.get("/api/profile")
            assert profile.status_code == 200 and "availability" not in profile.json()
            version = profile.json()["version"]
            assert (
                await no_csrf.put("/api/profile", json={"version": version, "major": "CS"})
            ).status_code == 403
            invalid = await sender.put(
                "/api/profile", json={"version": version, "major": "CS", "availability": None}
            )
            assert invalid.status_code == 422
            unchanged = await sender.get("/api/profile")
            assert unchanged.json()["version"] == version and unchanged.json()["major"] is None
            for actor in (sender, recipient):
                before = (await actor.get("/api/profile")).json()
                update = await actor.put(
                    "/api/profile", json={"version": before["version"], "major": "CS"}
                )
                assert update.status_code == 200 and update.json()["major"] == "CS"
                assert "availability" not in update.json()
            recommendation = await sender.get(
                "/api/matching/recommendations", params={"locale": "de"}
            )
            assert recommendation.status_code == 200
            candidate = next(
                row
                for row in recommendation.json()["items"]
                if row["profile"]["id"] == str(profiles[1])
            )
            assert candidate["score"] == 65  # Interests40 + Major20 + Language5; missing Activity0.
            assert {
                key: value["weight"] for key, value in candidate["explanation"].items()
            } == WEIGHTS
            invitation = await sender.post(
                "/api/matching/invitations",
                json={
                    "recipient_profile_id": str(profiles[1]),
                    "message": "Synthetic Task06 hello",
                },
            )
            assert invitation.status_code == 201
            invitation_id = invitation.json()["id"]
            accept_path = f"/api/matching/invitations/{invitation_id}/accept"
            assert (await outsider.post(accept_path)).status_code == 404
            accepted = await recipient.post(accept_path)
            assert accepted.status_code == 200
            assert (await recipient.post(accept_path)).json() == accepted.json()
            conversation = accepted.json()["conversation_id"]
            for locale in ("en", "de"):
                buddies = await sender.get("/api/matching/buddies", params={"locale": locale})
                assert buddies.status_code == 200 and buddies.json()["total"] == 1
                assert "no-store" in buddies.headers["cache-control"]
                buddy = buddies.json()["items"][0]
                assert buddy["score"] == 65 and buddy["conversation_id"] == conversation
                assert set(buddy["explanation"]) == set(WEIGHTS)
                assert "email" not in buddy["buddy"] and "user_id" not in buddy["buddy"]
            # Later profile edits cannot alter the acceptance-time compatibility snapshot.
            before = (await sender.get("/api/profile")).json()
            assert (
                await sender.put(
                    "/api/profile", json={"version": before["version"], "major": "Arts"}
                )
            ).status_code == 200
            assert (await sender.get("/api/matching/buddies")).json()["items"][0]["score"] == 65
            path = f"/api/chat/conversations/{conversation}/messages"
            assert (await outsider.get(path)).status_code == 404
            body = {"client_message_id": str(uuid4()), "body": "Synthetic persisted message"}
            sent = await sender.post(path, json=body)
            assert sent.status_code == 201
            retry = await sender.post(path, json=body)
            assert retry.status_code == 201 and retry.json()["id"] == sent.json()["id"]
            messages = await recipient.get(path)
            assert messages.status_code == 200
            assert messages.json()["items"][0]["body"] == body["body"]
        async with engine.connect() as connection:
            snapshot = (
                await connection.execute(
                    text("SELECT score,score_breakdown FROM app_private.matches")
                )
            ).one()
            assert snapshot.score == 65 and set(snapshot.score_breakdown) == set(WEIGHTS)
            assert (
                await connection.scalar(text("SELECT count(*) FROM app_private.buddy_messages"))
                == 1
            )
            assert not await connection.scalar(
                text(
                    "SELECT 1 FROM information_schema.columns WHERE table_schema='app_private' "
                    "AND table_name='student_profiles' AND column_name='availability'"
                )
            )
    finally:
        app.dependency_overrides.clear()
        await engine.dispose()


def test_migrated_profile_matching_acceptance_buddy_and_chat_http() -> None:
    url = _url()
    asyncio.run(_guard(url))
    config = Config(toml_file=ROOT / "pyproject.toml")
    config.set_main_option("sqlalchemy.url", url)
    command.upgrade(config, "head")
    asyncio.run(_exercise(url))
    command.check(config)
