"""Tests for the /runs API: ownership, validation, and orchestration."""

import asyncio

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.core.secret_store import encrypt_secret
from app.models.run import DeviceRunResult, ScriptRun
from app.models.user import AppUser
from app.services import run_orchestrator
from app.services.runner import DeviceRunOutcome


SCRIPT_SOURCE = (
    "def run(connection, device, variables, logger):\n"
    "    logger.info('hi from ' + device['name'])\n"
    "    return 'ok'\n"
)


def _give_user_tacacs(session: Session, username: str) -> None:
    user = session.exec(select(AppUser).where(AppUser.username == username)).one()
    user.tacacs_username = "svc"
    user.encrypted_tacacs_password = encrypt_secret("pw")
    session.add(user)
    session.commit()


def _make_script(client: TestClient, headers: dict[str, str]) -> int:
    response = client.post(
        "/scripts", json={"name": "test", "source": SCRIPT_SOURCE}, headers=headers
    )
    assert response.status_code == 200, response.text
    return response.json()["id"]


def _make_switch(client: TestClient, headers: dict[str, str]) -> int:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=headers).json()
    switch = client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "sw1", "host": "10.0.0.1"},
        headers=headers,
    ).json()
    return switch["id"]


def test_create_run_requires_tacacs_credentials(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    script_id = _make_script(client, auth_headers)
    response = client.post(
        "/runs", json={"script_id": script_id, "all_enabled": True}, headers=auth_headers
    )
    assert response.status_code == 400
    assert "TACACS" in response.json()["detail"]


def test_create_run_requires_target_selection(
    client: TestClient, auth_headers: dict[str, str], session: Session
) -> None:
    _give_user_tacacs(session, "alice")
    script_id = _make_script(client, auth_headers)
    response = client.post("/runs", json={"script_id": script_id}, headers=auth_headers)
    assert response.status_code == 400
    assert "Select" in response.json()["detail"]


def test_execute_run_writes_results(
    client: TestClient, auth_headers: dict[str, str], session: Session, monkeypatch
) -> None:
    _give_user_tacacs(session, "alice")
    script_id = _make_script(client, auth_headers)
    _make_switch(client, auth_headers)

    # Point the orchestrator at the in-memory test engine.
    monkeypatch.setattr(
        run_orchestrator.database, "engine", session.get_bind(), raising=True
    )
    # Avoid touching the real script storage and netmiko subprocess.
    monkeypatch.setattr(run_orchestrator, "read_script_source", lambda _: SCRIPT_SOURCE)

    async def fake_subprocess(source, target, variables, username, password):
        assert "def run" in source
        assert username == "svc"
        return DeviceRunOutcome(status="success", logs="log", output="ok", error=None)

    monkeypatch.setattr(run_orchestrator, "execute_script_in_subprocess", fake_subprocess)

    response = client.post(
        "/runs",
        json={"script_id": script_id, "all_enabled": True},
        headers=auth_headers,
    )
    assert response.status_code == 200
    run_id = response.json()["id"]

    asyncio.run(run_orchestrator.execute_run(run_id, {}))

    session.expire_all()
    run = session.get(ScriptRun, run_id)
    assert run.status == "completed"
    results = session.exec(
        select(DeviceRunResult).where(DeviceRunResult.run_id == run_id)
    ).all()
    assert [(r.status, r.output) for r in results] == [("success", "ok")]


def test_run_results_blocked_for_other_user(
    client: TestClient, auth_headers: dict[str, str], session: Session
) -> None:
    _give_user_tacacs(session, "alice")
    script_id = _make_script(client, auth_headers)
    _make_switch(client, auth_headers)

    run_id = client.post(
        "/runs",
        json={"script_id": script_id, "all_enabled": True},
        headers=auth_headers,
    ).json()["id"]

    bob_token = client.post(
        "/auth/register", json={"username": "bob", "password": "secret123"}
    ).json()["access_token"]
    bob_headers = {"Authorization": f"Bearer {bob_token}"}

    assert client.get(f"/runs/{run_id}/results", headers=bob_headers).status_code == 404
    assert client.get("/runs", headers=bob_headers).json() == []
