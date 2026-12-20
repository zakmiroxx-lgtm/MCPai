from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from .agent_client import AgentBridge
from .native_messaging import read_message, write_message


async def handle_message(bridge: AgentBridge, message: dict[str, Any]) -> dict[str, Any]:
    kind = message.get("type")
    if kind == "ping":
        return {"type": "message", "text": "MCPai bridge is running"}
    if kind == "chat":
        text = message.get("text")
        if not isinstance(text, str) or not text.strip():
            return {"type": "error", "error": "Пустое сообщение."}
        return await bridge.chat(text.strip())
    if kind == "approval":
        return await bridge.answer(message.get("callback_id"), message.get("decision"))
    return {"type": "error", "error": f"Unknown message type: {kind}"}


async def amain() -> None:
    bridge = AgentBridge()
    try:
        while True:
            message = await asyncio.to_thread(read_message, sys.stdin.buffer)
            if message is None:
                break
            try:
                response = await handle_message(bridge, message)
            except Exception as exc:
                response = {"type": "error", "error": str(exc)}
            await asyncio.to_thread(write_message, sys.stdout.buffer, response)
    finally:
        await bridge.close()


def main() -> None:
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    asyncio.run(amain())


if __name__ == "__main__":
    main()
