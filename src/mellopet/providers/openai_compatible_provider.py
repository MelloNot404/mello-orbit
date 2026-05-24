from __future__ import annotations

from .base_provider import BaseProvider, ChatMessage, ProviderStatus, ProviderUnavailable


class OpenAICompatibleProvider(BaseProvider):
    mode = "api"

    def status(self) -> ProviderStatus:
        return ProviderStatus(
            enabled=False,
            mode=self.mode,
            message="OpenAI 兼容 API 入口已预留，第一版不会发起网络请求。",
        )

    def generate_reply(self, messages: list[ChatMessage]) -> str:
        raise ProviderUnavailable("API Provider 第一版仅预留接口，暂未启用。")
