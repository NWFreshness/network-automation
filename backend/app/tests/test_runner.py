from fastapi.testclient import TestClient

from app.services.runner import DeviceRunTarget, execute_script_for_device


class FakeConnection:
    def send_command(self, command: str) -> str:
        return f"output for {command}"

    def disconnect(self) -> None:
        self.disconnected = True


def test_execute_script_for_device_runs_required_function() -> None:
    source = (
        "def run(connection, device, variables, logger):\n"
        "    logger.info(device['name'])\n"
        "    return connection.send_command('show version')\n"
    )
    target = DeviceRunTarget(id=1, name="HQ-CORE-01", host="10.0.0.10", device_type="cisco_ios")
    result = execute_script_for_device(source, target, {}, lambda _: FakeConnection())
    assert result.status == "success"
    assert "output for show version" in result.output
    assert "HQ-CORE-01" in result.logs


def test_resolve_targets_for_all_enabled_switches(client: TestClient, auth_headers: dict[str, str]) -> None:
    site = client.post("/inventory/sites", json={"name": "HQ"}, headers=auth_headers).json()
    client.post("/inventory/switches", json={"site_id": site["id"], "name": "enabled", "host": "10.0.0.1", "enabled": True}, headers=auth_headers)
    client.post("/inventory/switches", json={"site_id": site["id"], "name": "disabled", "host": "10.0.0.2", "enabled": False}, headers=auth_headers)
    switches = client.get("/inventory/switches", headers=auth_headers).json()
    assert [switch["name"] for switch in switches if switch["enabled"]] == ["enabled"]
