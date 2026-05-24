from __future__ import annotations

from .base_provider import BaseProvider, ChatMessage, ProviderStatus, ProviderUnavailable


class LocalProvider(BaseProvider):
    mode = "local"

    def status(self) -> ProviderStatus:
        return ProviderStatus(
            enabled=False,
            mode=self.mode,
            message="本地模型入口已预留，第一版暂未启用。",
        )

    def generate_reply(self, messages: list[ChatMessage]) -> str:
        raise ProviderUnavailable("本地模型 Provider 第一版仅预留接口，暂未启用。")
