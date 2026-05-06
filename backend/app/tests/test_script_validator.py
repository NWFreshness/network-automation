from app.services.script_validator import ScriptValidationError, validate_script_source


def test_validate_script_accepts_required_run_signature() -> None:
    source = "def run(connection, device, variables, logger):\n    logger.info('ok')\n"
    validate_script_source(source)


def test_validate_script_rejects_missing_run_function() -> None:
    source = "def main():\n    pass\n"
    try:
        validate_script_source(source)
    except ScriptValidationError as exc:
        assert "run" in str(exc)
    else:
        raise AssertionError("Expected validation error")


def test_validate_script_rejects_wrong_run_arguments() -> None:
    source = "def run(connection):\n    pass\n"
    try:
        validate_script_source(source)
    except ScriptValidationError as exc:
        assert "connection, device, variables, logger" in str(exc)
    else:
        raise AssertionError("Expected validation error")
