from __future__ import annotations

import os
from typing import Any

from mistralai import agents

from roblox_mcp import (
    EDIT_TOOLS,
    EXECUTE_TOOLS,
    GENERATION_TOOLS,
    READ_TOOLS,
    call_roblox_tool,
    ensure_allowed,
    list_roblox_tools as fetch_roblox_tools,
)

INSTRUCTIONS = """
Ты локальный assistant для Roblox Studio и Luau. Отвечай по-русски.

Сначала вызывай roblox_list_tools, чтобы получить точные schemas инструментов Roblox MCP.
Используй roblox_read только для чтения. Для изменения скриптов и создания UI через Luau-скрипты
используй roblox_edit с multi_edit. Для прямого создания UI в Studio и playtest используй
roblox_execute с execute_luau или start_stop_play. Для моделей, mesh, анимаций, аватаров и materials
используй roblox_generate. Для вставки ассета используй roblox_insert.

Всегда передавай studio_id, полученный через list_roblox_studios. Если Studio instances несколько,
уточни у пользователя, какую выбрать. Не пытайся вызывать инструменты вне этих категорий.
Каждая запись, генерация, вставка, execute и playtest требуют одобрения пользователя.
Не публикуй игру и не утверждай, что действие выполнено, пока не получен результат tool call.
""".strip()


@agents.tool(namespace="roblox", annotations=agents.ToolAnnotations(read_only_hint=True))
async def roblox_list_tools() -> list[dict[str, Any]]:
    """List allowed Roblox Studio MCP tools with their input schemas."""
    try:
        return await fetch_roblox_tools()
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(namespace="roblox", annotations=agents.ToolAnnotations(read_only_hint=True))
async def roblox_read(
    tool_name: str,
    arguments: dict[str, Any],
    studio_id: str | None = None,
) -> dict[str, Any]:
    """Call a read-only Roblox Studio MCP tool."""
    ensure_allowed(tool_name, READ_TOOLS, "read")
    payload = dict(arguments)
    if studio_id is not None:
        payload["studio_id"] = studio_id
    try:
        return await call_roblox_tool(tool_name, payload)
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(namespace="roblox")
async def roblox_edit(studio_id: str, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Edit scripts or save the open place. Requires user approval."""
    ensure_allowed(tool_name, EDIT_TOOLS, "edit")
    payload = dict(arguments)
    payload["studio_id"] = studio_id
    try:
        return await call_roblox_tool(tool_name, payload)
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(namespace="roblox")
async def roblox_generate(studio_id: str, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Generate a model, mesh, animation, avatar or material. Requires user approval."""
    ensure_allowed(tool_name, GENERATION_TOOLS, "generate")
    payload = dict(arguments)
    payload["studio_id"] = studio_id
    try:
        return await call_roblox_tool(tool_name, payload)
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(namespace="roblox")
async def roblox_insert(studio_id: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Insert a Roblox asset into the open place. Requires user approval."""
    payload = dict(arguments)
    payload["studio_id"] = studio_id
    try:
        return await call_roblox_tool("insert_asset", payload)
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


@agents.tool(namespace="roblox")
async def roblox_execute(studio_id: str, tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute Luau or start/stop playtest in Studio. Requires user approval."""
    ensure_allowed(tool_name, EXECUTE_TOOLS, "execute")
    payload = dict(arguments)
    payload["studio_id"] = studio_id
    try:
        return await call_roblox_tool(tool_name, payload)
    except Exception as exc:
        raise agents.ToolError(str(exc)) from exc


permission_policy = agents.PermissionPolicy(
    default="deny",
    rules=[
        agents.PermissionRule(
            tools=["roblox.roblox_list_tools", "roblox.roblox_read"], decision="allow"
        ),
        agents.PermissionRule(
            tools=[
                "roblox.roblox_edit",
                "roblox.roblox_generate",
                "roblox.roblox_insert",
                "roblox.roblox_execute",
            ],
            decision="ask",
        ),
    ],
)

agent = agents.Agent(
    model=os.environ.get("MCPAI_MODEL", "mistral-large-latest"),
    name=os.environ.get("MCPAI_AGENT_NAME", "roblox-studio-assistant"),
    instructions=INSTRUCTIONS,
    tools=[
        roblox_list_tools,
        roblox_read,
        roblox_edit,
        roblox_generate,
        roblox_insert,
        roblox_execute,
    ],
    permission_mode="auto",
    permission_policy=permission_policy,
)
