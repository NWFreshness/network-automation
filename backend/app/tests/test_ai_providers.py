import pytest

from app.services.ai_providers import build_script_prompt, select_provider


def test_build_script_prompt_includes_required_signature() -> None:
    prompt = build_script_prompt("show version on every device")
    assert "def run(connection, device, variables, logger):" in prompt
    assert "show version on every device" in prompt


def test_select_provider_rejects_unknown_provider() -> None:
    with pytest.raises(ValueError):
        select_provider("unknown", "key")
