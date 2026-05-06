"""Subprocess worker that executes a single device run.

Reads JSON from stdin, executes the script in this isolated process, and writes
JSON to stdout. Running in a subprocess prevents user-supplied script code from
reading the parent's memory (other users' credentials, secrets, DB session).
"""

import json
import sys

from app.services.runner import (
    DeviceRunTarget,
    execute_script_for_device,
    make_netmiko_connection,
)


def main() -> None:
    payload = json.loads(sys.stdin.read())
    target = DeviceRunTarget(**payload["target"])
    username = payload["username"]
    password = payload["password"]
    outcome = execute_script_for_device(
        payload["source"],
        target,
        payload["variables"],
        lambda device_target: make_netmiko_connection(device_target, username, password),
    )
    sys.stdout.write(
        json.dumps(
            {
                "status": outcome.status,
                "logs": outcome.logs,
                "output": outcome.output,
                "error": outcome.error,
            }
        )
    )


if __name__ == "__main__":
    main()
