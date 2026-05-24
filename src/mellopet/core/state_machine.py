from __future__ import annotations

from enum import Enum


class CharacterState(Enum):
    IDLE = "idle"
    HAPPY = "happy"
    EXCITED = "excited"
    THINKING = "thinking"
    CONFUSED = "confused"
    SLEEPY = "sleepy"
    FOCUSED = "focused"
    DRAG = "drag"
    SHY = "shy"
    SAD = "sad"
    QUIET = "quiet"


TEMPORARY_DURATIONS_MS = {
    CharacterState.HAPPY: 1800,
    CharacterState.EXCITED: 2600,
    CharacterState.THINKING: 3000,
    CharacterState.CONFUSED: 2600,
    CharacterState.FOCUSED: 4000,
    CharacterState.SHY: 3000,
    CharacterState.SAD: 3000,
}


class PetStateMachine:
    def __init__(self, sleep_after_ms: int = 180_000) -> None:
        self.sleep_after_ms = sleep_after_ms
        self.current = CharacterState.IDLE
        self.quiet_mode = False
        self._dragging = False
        self._temporary_until_ms: int | None = None
        self._last_interaction_ms = 0
        self._click_times: list[int] = []

    def set_quiet_mode(self, enabled: bool) -> None:
        self.quiet_mode = enabled
        if not self._dragging:
            self.current = CharacterState.QUIET if enabled else CharacterState.IDLE
            self._temporary_until_ms = None

    def start_drag(self) -> None:
        self._dragging = True
        self.current = CharacterState.DRAG
        self._temporary_until_ms = None

    def end_drag(self, now_ms: int) -> None:
        self._dragging = False
        self._last_interaction_ms = now_ms
        self.set_temporary(CharacterState.HAPPY, now_ms)

    def cancel_drag_for_click(self) -> None:
        self._dragging = False

    def click(self, now_ms: int) -> CharacterState:
        if self._dragging:
            return self.current
        self._last_interaction_ms = now_ms
        self._click_times = [t for t in self._click_times if now_ms - t <= 1600]
        self._click_times.append(now_ms)
        if len(self._click_times) >= 4:
            self._click_times.clear()
            self.set_temporary(CharacterState.SHY, now_ms)
            return self.current
        self.set_temporary(CharacterState.HAPPY, now_ms)
        return self.current

    def set_temporary(self, state: CharacterState, now_ms: int) -> None:
        if self._dragging:
            return
        self.current = state
        self._temporary_until_ms = now_ms + TEMPORARY_DURATIONS_MS.get(state, 2200)

    def preview(self, state: CharacterState, now_ms: int) -> None:
        if state in {CharacterState.IDLE, CharacterState.QUIET, CharacterState.SLEEPY}:
            self.current = state
            self._temporary_until_ms = None
            return
        self.set_temporary(state, now_ms)

    def tick(self, now_ms: int) -> CharacterState:
        if self._dragging:
            return self.current
        if self._temporary_until_ms is not None and now_ms >= self._temporary_until_ms:
            self._temporary_until_ms = None
            self.current = CharacterState.QUIET if self.quiet_mode else CharacterState.IDLE
        if (
            not self.quiet_mode
            and self.current in {CharacterState.IDLE, CharacterState.SLEEPY}
            and now_ms - self._last_interaction_ms >= self.sleep_after_ms
        ):
            self.current = CharacterState.SLEEPY
        return self.current
