import ast


class ScriptValidationError(ValueError):
    pass


EXPECTED_ARGS = ["connection", "device", "variables", "logger"]


def validate_script_source(source: str) -> None:
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        raise ScriptValidationError(f"Script has invalid Python syntax: {exc}") from exc

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == "run":
            args = [argument.arg for argument in node.args.args]
            if args != EXPECTED_ARGS:
                raise ScriptValidationError(
                    "Script run function must use arguments: connection, device, variables, logger"
                )
            return

    raise ScriptValidationError("Script must define run(connection, device, variables, logger)")
