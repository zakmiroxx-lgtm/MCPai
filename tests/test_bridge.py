import asyncio
from types import SimpleNamespace

from bridge.agent_client import AgentBridge
from bridge.host import handle_message


class FakeBridge:
    async def chat(self, text: str):
        return {"type": "message", "text": text}

    async def answer(self, callback_id: str | None, decision: str | None):
        return {"type": "message", "text": f"{callback_id}:{decision}"}


def test_ping() -> None:
    response = asyncio.run(handle_message(FakeBridge(), {"type": "ping"}))
    assert response["type"] == "message"


def test_chat() -> None:
    response = asyncio.run(handle_message(FakeBridge(), {"type": "chat", "text": " hello "}))
    assert response == {"type": "message", "text": "hello"}


def test_empty_chat() -> None:
    response = asyncio.run(handle_message(FakeBridge(), {"type": "chat", "text": " "}))
    assert response["type"] == "error"


def test_approval_routing() -> None:
    response = asyncio.run(
        handle_message(
            FakeBridge(),
            {"type": "approval", "callback_id": "cb1", "decision": "allow"},
        )
    )
    assert response == {"type": "message", "text": "cb1:allow"}


def test_unknown_message() -> None:
    response = asyncio.run(handle_message(FakeBridge(), {"type": "unknown"}))
    assert response["type"] == "error"


def test_approval_requests() -> None:
    tool = SimpleNamespace(id="roblox.edit", name="roblox_edit")
    request = SimpleNamespace(tool=tool, input={"path": "game.Script"})
    callback = SimpleNamespace(id="cb1", title="Allow edit?", request=request)
    state = SimpleNamespace(callbacks=[callback])
    requests = AgentBridge._approval_requests(state)
    assert requests == [
        {
            "callback_id": "cb1",
            "title": "Allow edit?",
            "tool_id": "roblox.edit",
            "tool_name": "roblox_edit",
            "input": {"path": "game.Script"},
        }
    ]
