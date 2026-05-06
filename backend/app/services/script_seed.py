"""Seed the script library with a starter script on first run."""

from sqlmodel import Session, select

from app.core.database import engine
from app.models.script import AutomationScript
from app.services.script_storage import save_script_source


STARTER_SCRIPTS: list[dict[str, str]] = [
    {
        "name": "Show interface status",
        "description": "Run 'show interface status' on the device and return the raw output.",
        "source": (
            "def run(connection, device, variables, logger):\n"
            "    logger.info(f\"Collecting interface status from {device['name']}\")\n"
            "    output = connection.send_command('show interface status')\n"
            "    logger.info('Done')\n"
            "    return output\n"
        ),
    },
]


def seed_starter_scripts() -> None:
    with Session(engine) as session:
        existing = session.exec(select(AutomationScript)).first()
        if existing is not None:
            return
        for script in STARTER_SCRIPTS:
            filename = save_script_source(script["source"])
            session.add(
                AutomationScript(
                    name=script["name"],
                    description=script["description"],
                    filename=filename,
                    created_by_user_id=0,
                )
            )
        session.commit()
