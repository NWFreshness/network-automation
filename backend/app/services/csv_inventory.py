import csv
import io
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryCsvRow:
    site: str
    name: str
    host: str
    description: str | None
    enabled: bool


def _parse_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "y"}


def parse_inventory_csv(csv_text: str) -> tuple[list[InventoryCsvRow], list[str]]:
    reader = csv.DictReader(io.StringIO(csv_text))
    rows: list[InventoryCsvRow] = []
    errors: list[str] = []
    for index, row in enumerate(reader, start=2):
        site = (row.get("site") or "").strip()
        name = (row.get("name") or "").strip()
        host = (row.get("host") or "").strip()
        if not site:
            errors.append(f"row {index}: site is required")
            continue
        if not name:
            errors.append(f"row {index}: name is required")
            continue
        if not host:
            errors.append(f"row {index}: host is required")
            continue
        rows.append(
            InventoryCsvRow(
                site=site,
                name=name,
                host=host,
                description=(row.get("description") or "").strip() or None,
                enabled=_parse_bool(row.get("enabled") or "true"),
            )
        )
    return rows, errors


def export_switches_csv(rows: list[dict[str, object]]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=["site", "name", "host", "description", "enabled"], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({**row, "enabled": "true" if row.get("enabled") else "false"})
    return output.getvalue()
