import contextlib
import traceback
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Callable

from netmiko import ConnectHandler


@dataclass(frozen=True)
class DeviceRunTarget:
    id: int
    name: str
    host: str
    device_type: str


@dataclass(frozen=True)
class DeviceRunOutcome:
    status: str
    logs: str
    output: str
    error: str | None


class MemoryLogger:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def info(self, message: object) -> None:
        self.messages.append(str(message))

    def error(self, message: object) -> None:
        self.messages.append(f"ERROR: {message}")

    def text(self) -> str:
        return "\n".join(self.messages)


def make_netmiko_connection(target: DeviceRunTarget, username: str, password: str) -> Any:
    return ConnectHandler(
        device_type=target.device_type,
        host=target.host,
        username=username,
        password=password,
    )


def execute_script_for_device(
    source: str,
    target: DeviceRunTarget,
    variables: dict[str, str],
    connection_factory: Callable[[DeviceRunTarget], Any],
) -> DeviceRunOutcome:
    logger = MemoryLogger()
    namespace: dict[str, Any] = {}
    connection = None
    try:
        exec(compile(source, "<automation-script>", "exec"), namespace)
        run_func = namespace["run"]
        connection = connection_factory(target)
        output = run_func(
            connection,
            {"id": target.id, "name": target.name, "host": target.host, "device_type": target.device_type},
            MappingProxyType(variables),
            logger,
        )
        return DeviceRunOutcome(status="success", logs=logger.text(), output=str(output or ""), error=None)
    except Exception as exc:
        logger.error(exc)
        return DeviceRunOutcome(status="failed", logs=logger.text(), output="", error=traceback.format_exc())
    finally:
        if connection is not None:
            with contextlib.suppress(Exception):
                connection.disconnect()
