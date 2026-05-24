from __future__ import annotations

from .base_provider import BaseProvider, ChatMessage, ProviderStatus


class NoneProvider(BaseProvider):
    mode = "none"

    def status(self) -> ProviderStatus:
        return ProviderStatus(
            enabled=False,
            mode=self.mode,
            message="AI 功能暂未启用；当前为 none 模式，使用本地语句和基础互动。",
        )

    def generate_reply(self, messages: list[ChatMessage]) -> str:
        return "当前未启用 AI，我会继续使用本地语句陪伴你。"
