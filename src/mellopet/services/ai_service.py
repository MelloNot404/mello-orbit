from __future__ import annotations

from mellopet.ai_config import AiMode, ModelSettings
from mellopet.providers.base_provider import ChatMessage, ProviderStatus, ProviderUnavailable
from mellopet.providers.local_provider import LocalProvider
from mellopet.providers.none_provider import NoneProvider
from mellopet.providers.openai_compatible_provider import OpenAICompatibleProvider


class AiService:
    def __init__(self, settings: ModelSettings | None = None) -> None:
        self.settings = settings or ModelSettings()

    def status(self) -> ProviderStatus:
        config = self.settings.model_config()
        if config.mode is AiMode.NONE:
            return NoneProvider().status()
        return self._provider_for_mode(config.mode).status()

    def generate_reply(self, messages: list[ChatMessage]) -> str:
        config = self.settings.model_config()
        if config.mode is AiMode.NONE:
            return NoneProvider().generate_reply(messages)
        return self._provider_for_mode(config.mode).generate_reply(messages)

    def _provider_for_mode(self, mode: AiMode):
        if mode is AiMode.LOCAL:
            return LocalProvider()
        if mode is AiMode.API:
            return OpenAICompatibleProvider()
        raise ProviderUnavailable("未知模型模式。")
