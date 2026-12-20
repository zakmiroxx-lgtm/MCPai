from __future__ import annotations

import os
from typing import Any

from mistralai import agents


class AgentBridge:
    def __init__(self, agent_name: str | None = None) -> None:
        self.agent_name = agent_name or os.environ.get(
            "MCPAI_AGENT_NAME", "roblox-studio-assistant"
        )
        self._agent: Any = None
        self._session: Any = None
        self._blocked_state: Any = None

    async def _get_session(self) -> Any:
        if self._session is None:
            if self._agent is None:
                self._agent = agents.Agent.load_from(agent_name=self.agent_name)
            self._session = await self._agent.start_session()
        return self._session

    async def chat(self, text: str) -> dict[str, Any]:
        if self._blocked_state is not None:
            return {"type": "error", "error": "Сначала ответь на запрос одобрения."}
        try:
            session = await self._get_session()
            state = await session.run(text)
            return await self._handle_state(state)
        except Exception as exc:
            return {"type": "error", "error": str(exc)}

    async def _handle_state(self, state: Any) -> dict[str, Any]:
        if isinstance(state, agents.Completed):
            self._blocked_state = None
            return {"type": "message", "text": state.text}
        if isinstance(state, agents.Blocked):
            self._blocked_state = state
            return {"type": "approval", "requests": self._approval_requests(state)}
        if isinstance(state, (agents.Running, agents.Busy)):
            return await self._handle_state(await state.turn.result())
        self._blocked_state = None
        return {"type": "error", "error": f"Turn ended with {type(state).__name__}"}

    @staticmethod
    def _approval_requests(state: Any) -> list[dict[str, Any]]:
        requests = []
        for callback in getattr(state, "callbacks", []):
            request = getattr(callback, "request", None)
            tool = getattr(request, "tool", None)
            requests.append(
                {
                    "callback_id": getattr(callback, "id", None),
                    "title": getattr(callback, "title", "Approval required"),
                    "tool_id": getattr(tool, "id", None),
                    "tool_name": getattr(tool, "name", None),
                    "input": getattr(request, "input", None),
                }
            )
        return requests

    async def answer(self, callback_id: str | None, decision: str | None) -> dict[str, Any]:
        state = self._blocked_state
        if state is None or self._session is None:
            return {"type": "error", "error": "Нет ожидающего одобрения."}
        if not callback_id:
            return {"type": "error", "error": "Не указан callback_id."}
        if decision not in {"allow", "deny"}:
            return {"type": "error", "error": "decision должен быть allow или deny."}
        try:
            answer = agents.AllowApproval() if decision == "allow" else agents.DenyApproval()
            turn = self._session.turn(state.turn_id)
            await turn.answer(callback_id, answer)
            new_state = await turn.result()
            return await self._handle_state(new_state)
        except Exception as exc:
            return {"type": "error", "error": str(exc)}

    async def close(self) -> None:
        if self._session is not None:
            try:
                await self._session.cancel()
            except Exception:
                pass
