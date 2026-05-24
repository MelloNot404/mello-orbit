from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ProviderStatus:
    enabled: bool
    mode: str
    message: str


class ProviderUnavailable(RuntimeError):
    pass


class BaseProvider(ABC):
    mode = "none"

    @abstractmethod
    def status(self) -> ProviderStatus:
        raise NotImplementedError

    @abstractmethod
    def generate_reply(self, messages: list[ChatMessage]) -> str:
        raise NotImplementedError
