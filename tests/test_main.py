from main import (
    agent,
    permission_policy,
    roblox_edit,
    roblox_execute,
    roblox_generate,
    roblox_insert,
    roblox_list_tools,
    roblox_read,
)


def test_agent_tools() -> None:
    tools = [
        roblox_list_tools,
        roblox_read,
        roblox_edit,
        roblox_generate,
        roblox_insert,
        roblox_execute,
    ]
    assert {tool.namespace for tool in tools} == {"roblox"}
    assert {tool.name for tool in tools} == {
        "roblox_list_tools",
        "roblox_read",
        "roblox_edit",
        "roblox_generate",
        "roblox_insert",
        "roblox_execute",
    }
    assert agent.name == "roblox-studio-assistant"


def test_permission_policy_default_deny() -> None:
    assert permission_policy.default == "deny"
    assert len(permission_policy.rules) == 2
