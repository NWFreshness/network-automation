import asyncio
import contextlib
import json
import sys
import traceback
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any, Callable

from netmiko import ConnectHandler


SUBPROCESS_TIMEOUT_SECONDS = 300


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


async def execute_script_in_subprocess(
    source: str,
    target: DeviceRunTarget,
    variables: dict[str, str],
    username: str,
    password: str,
) -> DeviceRunOutcome:
    """Run a user script in an isolated subprocess so it cannot touch parent memory."""
    payload = json.dumps(
        {
            "source": source,
            "target": {
                "id": target.id,
                "name": target.name,
                "host": target.host,
                "device_type": target.device_type,
            },
            "variables": variables,
            "username": username,
            "password": password,
        }
    )
    process = await asyncio.create_subprocess_exec(
        sys.executable,
        "-m",
        "app.services.runner_worker",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(payload.encode("utf-8")),
            timeout=SUBPROCESS_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        process.kill()
        await process.wait()
        return DeviceRunOutcome(
            status="failed",
            logs="",
            output="",
            error=f"Subprocess exceeded {SUBPROCESS_TIMEOUT_SECONDS}s timeout",
        )
    if process.returncode != 0:
        return DeviceRunOutcome(
            status="failed",
            logs="",
            output="",
            error=stderr.decode("utf-8", errors="replace") or f"exit code {process.returncode}",
        )
    data = json.loads(stdout.decode("utf-8"))
    return DeviceRunOutcome(
        status=data["status"],
        logs=data["logs"],
        output=data["output"],
        error=data["error"],
    )
