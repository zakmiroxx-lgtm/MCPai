import pytest

from roblox_mcp import (
    READ_TOOLS,
    RobloxMCPError,
    category_for,
    ensure_allowed,
    server_parameters,
)


def test_server_parameters_from_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROBLOX_STUDIO_MCP_COMMAND", "cmd.exe")
    monkeypatch.setenv("ROBLOX_STUDIO_MCP_ARGS", "/c test.bat")
    params = server_parameters()
    assert params.command == "cmd.exe"
    assert params.args == ["/c", "test.bat"]


def test_ensure_allowed() -> None:
    ensure_allowed("script_read", READ_TOOLS, "read")
    with pytest.raises(RobloxMCPError):
        ensure_allowed("execute_luau", READ_TOOLS, "read")


def test_category_for() -> None:
    assert category_for("script_read") == "read"
    assert category_for("multi_edit") == "edit"
    assert category_for("generate_mesh") == "generate"
    assert category_for("execute_luau") == "execute"
    assert category_for("insert_asset") == "insert"
    assert category_for("upload_image") == "unknown"
