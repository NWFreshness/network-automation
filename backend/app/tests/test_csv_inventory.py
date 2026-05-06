from app.services.csv_inventory import export_switches_csv, parse_inventory_csv


def test_parse_inventory_csv_accepts_valid_rows() -> None:
    rows, errors = parse_inventory_csv(
        "site,name,host,description,enabled\nHQ,HQ-CORE-01,10.0.0.10,Core,true\n"
    )
    assert errors == []
    assert rows[0].site == "HQ"
    assert rows[0].name == "HQ-CORE-01"
    assert rows[0].enabled is True


def test_parse_inventory_csv_reports_missing_required_fields() -> None:
    rows, errors = parse_inventory_csv("site,name,host\nHQ,,10.0.0.10\n")
    assert rows == []
    assert errors == ["row 2: name is required"]


def test_export_switches_csv_writes_header_and_rows() -> None:
    csv_text = export_switches_csv(
        [{"site": "HQ", "name": "HQ-CORE-01", "host": "10.0.0.10", "description": "Core", "enabled": True}]
    )
    assert "site,name,host,description,enabled" in csv_text
    assert "HQ,HQ-CORE-01,10.0.0.10,Core,true" in csv_text
