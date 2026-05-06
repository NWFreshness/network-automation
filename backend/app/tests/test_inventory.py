from fastapi.testclient import TestClient


def test_create_site_and_switch(client: TestClient, auth_headers: dict[str, str]) -> None:
    site_response = client.post(
        "/inventory/sites",
        json={"name": "HQ", "description": "Main campus"},
        headers=auth_headers,
    )
    assert site_response.status_code == 200
    site = site_response.json()
    assert site["name"] == "HQ"

    switch_response = client.post(
        "/inventory/switches",
        json={
            "site_id": site["id"],
            "name": "HQ-CORE-01",
            "host": "10.0.0.10",
            "description": "Core 9300",
            "enabled": True,
        },
        headers=auth_headers,
    )
    assert switch_response.status_code == 200
    switch = switch_response.json()
    assert switch["device_type"] == "cisco_ios"
    assert switch["site_id"] == site["id"]


def test_list_inventory_by_site(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "Branch"}, headers=auth_headers).json()
    client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "BR-SW-01", "host": "10.1.0.10"},
        headers=auth_headers,
    )

    response = client.get("/inventory/sites", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()[0]["switch_count"] == 1


def test_import_inventory_csv_creates_sites_and_switches(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.post(
        "/inventory/import-csv",
        content="site,name,host,description,enabled\nHQ,HQ-CORE-01,10.0.0.10,Core,true\n",
        headers={**auth_headers, "Content-Type": "text/csv"},
    )
    assert response.status_code == 200
    assert response.json() == {"created_sites": 1, "created_switches": 1, "errors": []}

    switches = client.get("/inventory/switches", headers=auth_headers).json()
    assert switches[0]["name"] == "HQ-CORE-01"


def test_export_inventory_csv_returns_switch_rows(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    client.post(
        "/inventory/switches",
        json={"site_id": site["id"], "name": "HQ-CORE-01", "host": "10.0.0.10"},
        headers=auth_headers,
    )

    response = client.get("/inventory/export-csv", headers=auth_headers)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "HQ,HQ-CORE-01,10.0.0.10" in response.text
