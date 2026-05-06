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
