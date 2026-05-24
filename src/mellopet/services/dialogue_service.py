from __future__ import annotations

import json
import random
from collections import deque
from pathlib import Path

from mellopet.core.state_machine import CharacterState
from mellopet.paths import resource_path


FALLBACK_DIALOGUE = {
    "idle": ["我在这里。", "今天也慢慢推进。", "开始一小步就好。"],
    "happy": ["嘿，被你发现了。", "今天状态不错。", "一起继续。"],
    "focused": ["安静陪你一会儿。", "这一段先专心做完。", "保持节奏。"],
    "sleepy": ["我先眯一小会儿。", "需要休息一下吗？"],
    "shy": ["你点得我有点不好意思了。", "我一直都在啦。"],
    "quiet": ["我会安静待着。", "需要我的时候再叫我。"],
    "drag": ["我跟着你走。", "换个舒服的位置吧。"],
    "greeting": ["嗨，今天也在一起。", "欢迎回来。"],
    "task_complete": ["这一段做完了。", "可以稍微歇一下。"],
}


class DialogueService:
    def __init__(self, path: Path | None = None, history_size: int = 8) -> None:
        self.path = path or resource_path("assets", "dialogue", "zh_cn.json")
        self._dialogue = self._load()
        self._history: deque[str] = deque(maxlen=history_size)

    def _load(self) -> dict[str, list[str]]:
        if not self.path.exists():
            return FALLBACK_DIALOGUE
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return FALLBACK_DIALOGUE
        if not isinstance(data, dict):
            return FALLBACK_DIALOGUE
        result: dict[str, list[str]] = {}
        for key, values in data.items():
            if isinstance(values, list):
                clean = [str(v) for v in values if str(v).strip()]
                if clean:
                    result[key] = clean
        return result or FALLBACK_DIALOGUE

    def random_line(self, state: CharacterState | str, avoid_repeat: bool = True) -> str:
        key = state.value if isinstance(state, CharacterState) else str(state)
        pool = self._dialogue.get(key) or self._dialogue.get("idle") or FALLBACK_DIALOGUE["idle"]

        if avoid_repeat and len(pool) > 2:
            # Try to pick a line not recently shown
            fresh = [line for line in pool if line not in self._history]
            if not fresh:
                fresh = pool
            choice = random.choice(fresh)
        else:
            choice = random.choice(pool)

        self._history.append(choice)
        return choice

    def recent_lines(self) -> list[str]:
        return list(self._history)
