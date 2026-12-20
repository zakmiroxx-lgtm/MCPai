from __future__ import annotations

import os
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

READ_TOOLS = frozenset(
    {
        "list_roblox_studios",
        "script_read",
        "script_search",
        "script_grep",
        "search_game_tree",
        "inspect_instance",
        "get_studio_state",
        "get_console_output",
        "wait_job_finished",
        "search_asset",
        "http_get",
        "skill",
        "list_place",
    }
)
EDIT_TOOLS = frozenset({"multi_edit", "save_place"})
GENERATION_TOOLS = frozenset(
    {
        "generate_procedural_model",
        "generate_mesh",
        "generate_animation",
        "generate_avatar",
        "generate_material",
    }
)
EXECUTE_TOOLS = frozenset({"execute_luau", "start_stop_play"})
INSERT_TOOLS = frozenset({"insert_asset"})
ALL_TOOLS = READ_TOOLS | EDIT_TOOLS | GENERATION_TOOLS | EXECUTE_TOOLS | INSERT_TOOLS


class RobloxMCPError(RuntimeError):
    pass


def server_parameters() -> StdioServerParameters:
    command = os.environ.get("ROBLOX_STUDIO_MCP_COMMAND")
    if command:
        args = os.environ.get("ROBLOX_STUDIO_MCP_ARGS", "")
        return StdioServerParameters(command=command, args=args.split() if args else [])
    if os.name == "nt":
        bat = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\mcp.bat")
        return StdioServerParameters(command="cmd.exe", args=["/c", bat])
    raise RobloxMCPError(
        "Roblox Studio MCP is configured for Windows; set ROBLOX_STUDIO_MCP_COMMAND for other environments"
    )


def ensure_allowed(tool_name: str, allowed: frozenset[str], category: str) -> None:
    if tool_name not in allowed:
        raise RobloxMCPError(f"{tool_name} is not allowed in {category}")


def category_for(tool_name: str) -> str:
    if tool_name in READ_TOOLS:
        return "read"
    if tool_name in EDIT_TOOLS:
        return "edit"
    if tool_name in GENERATION_TOOLS:
        return "generate"
    if tool_name in EXECUTE_TOOLS:
        return "execute"
    if tool_name in INSERT_TOOLS:
        return "insert"
    return "unknown"


def _dump(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return value.model_dump(by_alias=True)
    if hasattr(value, "dict"):
        return value.dict(by_alias=True)
    return value


async def call_roblox_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    if tool_name not in ALL_TOOLS:
        raise RobloxMCPError(f"{tool_name} is not exposed by MCPai")
    async with stdio_client(server_parameters()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
    return _dump(result)


async def list_roblox_tools() -> list[dict[str, Any]]:
    async with stdio_client(server_parameters()) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
    tools = []
    for tool in result.tools:
        data = _dump(tool)
        name = data.get("name")
        if name in ALL_TOOLS:
            data["category"] = category_for(name)
            tools.append(data)
    return tools
