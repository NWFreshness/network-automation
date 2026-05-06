"""Schema validation tests."""

from fastapi.testclient import TestClient

from app.services.script_storage import read_script_source


def test_switch_host_rejects_invalid_value(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    response = client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "bad", "host": "10.0.0.1; rm -rf /"},
        headers=auth_headers,
    )
    assert response.status_code == 422


def test_switch_host_accepts_valid_hostname(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    response = client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "ok", "host": "core-01.example.com"},
        headers=auth_headers,
    )
    assert response.status_code == 200


def test_csv_import_skips_existing_switches(
    client: TestClient, auth_headers: dict[str, str]
) -> None:
    csv_text = "site,name,host,description,enabled\nHQ,sw1,10.0.0.1,,true\n"
    first = client.post(
        "/inventory/import-csv",
        content=csv_text,
        headers={**auth_headers, "Content-Type": "text/csv"},
    ).json()
    assert first == {"created_sites": 1, "created_switches": 1, "errors": []}

    second = client.post(
        "/inventory/import-csv",
        content=csv_text,
        headers={**auth_headers, "Content-Type": "text/csv"},
    ).json()
    assert second["created_switches"] == 0
    assert "already exists" in second["errors"][0]


def test_read_script_source_rejects_traversal() -> None:
    try:
        read_script_source("../etc/passwd")
    except ValueError as exc:
        assert "Invalid script filename" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected ValueError")
