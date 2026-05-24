from __future__ import annotations

import math
import random
import time
from enum import Enum

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QAction, QCursor, QMouseEvent
from PySide6.QtWidgets import QApplication, QLabel, QMenu, QWidget

from .bubble import Bubble
from .character import CharacterAssetManager, ExpressionController
from .config import PetSettings
from .core import CharacterState, PetStateMachine
from .services.dialogue_service import DialogueService
from .services.preference_service import PreferenceService


# ---------------------------------------------------------------------------
# Animation parameter set – one dict per state, easy to tune
# ---------------------------------------------------------------------------
ANIM = {
    "idle": {
        "orbit_speed": 0.013,       # phase per tick, ~77 ticks/cycle (~7.7s)
        "breath_period": 22,        # ticks per breath cycle
        "breath_min": 0.28,
        "breath_max": 0.78,
        "float_period": 7.5,        # ticks per float cycle
        "float_amp": 4.0,           # pixel amplitude
        "blink_min": 38,
        "blink_max": 95,
        "blink_dur": 2,
        "orbit_brightness": 1.0,
    },
    "happy": {
        "orbit_speed": 0.018,
        "breath_period": 18,
        "breath_min": 0.35,
        "breath_max": 0.85,
        "float_period": 6.0,
        "float_amp": 5.0,
        "blink_min": 28,
        "blink_max": 70,
        "blink_dur": 2,
        "orbit_brightness": 1.15,
    },
    "focused": {
        "orbit_speed": 0.007,
        "breath_period": 28,
        "breath_min": 0.30,
        "breath_max": 0.65,
        "float_period": 12.0,
        "float_amp": 1.5,
        "blink_min": 55,
        "blink_max": 120,
        "blink_dur": 2,
        "orbit_brightness": 0.85,
    },
    "sleepy": {
        "orbit_speed": 0.0,
        "breath_period": 35,
        "breath_min": 0.15,
        "breath_max": 0.38,
        "float_period": 16.0,
        "float_amp": 2.0,
        "blink_min": 60,
        "blink_max": 150,
        "blink_dur": 4,
        "orbit_brightness": 0.0,
    },
    "drag": {
        "orbit_speed": 0.025,
        "breath_period": 20,
        "breath_min": 0.30,
        "breath_max": 0.72,
        "float_period": 0,          # no float while dragging
        "float_amp": 0,
        "blink_min": 80,
        "blink_max": 160,
        "blink_dur": 1,
        "orbit_brightness": 1.05,
    },
    "shy": {
        "orbit_speed": 0.010,
        "breath_period": 24,
        "breath_min": 0.30,
        "breath_max": 0.70,
        "float_period": 8.0,
        "float_amp": 3.0,
        "blink_min": 35,
        "blink_max": 75,
        "blink_dur": 2,
        "orbit_brightness": 0.9,
    },
}


class IdleMode(Enum):
    STILL = "静止"
    FLOAT = "轻微上下浮动"
    EXPRESSIONS = "随机切换表情"


class PetWindow(QWidget):
    def __init__(
        self,
        settings: PetSettings | None = None,
        preferences: PreferenceService | None = None,
        dialogue: DialogueService | None = None,
    ) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.DefaultContextMenu)

        self.settings = settings or PetSettings()
        self.preferences = preferences or PreferenceService()
        self.dialogue = dialogue or DialogueService()
        self.state_machine = PetStateMachine()
        self.state_machine.set_quiet_mode(self.preferences.preferences().quiet_mode)
        skin = CharacterAssetManager().load_skin(self.preferences.preferences().current_skin)
        self.expression = ExpressionController(skin)
        self.bubble = Bubble()
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.idle_mode = IdleMode.FLOAT
        self.tick_count = 0
        self.blink_ticks = 0
        self.blink_double = False       # occasional double-blink
        self.next_blink_at = random.randint(40, 80)
        self.drag_offset: QPoint | None = None
        self.drag_started_at: QPoint | None = None

        # Dev-only: orbit highlight mode for verifying movement
        self.orbit_dev_mode = False

        # Shy blush fade-in tracking
        self._shy_start_tick = 0

        self.resize(150, 150)
        self._render_character()
        self._restore_position()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(100)

    # ------------------------------------------------------------------
    # Animation helpers
    # ------------------------------------------------------------------
    def _anim(self, key: str):
        """Return animation params for current state, falling back to idle."""
        state_key = self.state_machine.current.value
        return ANIM.get(state_key, ANIM["idle"]).get(key, ANIM["idle"][key])

    def _ease_sin(self, phase: float) -> float:
        """Smooth sine easing with a touch of flattening at extremes."""
        raw = math.sin(phase * 2 * math.pi)
        return raw * (1.0 - 0.08 * abs(raw))

    def _restore_position(self) -> None:
        saved = self.settings.position()
        if saved:
            self.move(*saved)
            return
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 80, screen.bottom() - self.height() - 80)

    # ------------------------------------------------------------------
    # Tick pipeline
    # ------------------------------------------------------------------
    def _tick(self) -> None:
        self.tick_count += 1
        self.state_machine.tick(self._now_ms())
        self._update_blink()
        self._render_character()

    def _update_blink(self) -> None:
        state = self.state_machine.current
        if state not in {CharacterState.IDLE, CharacterState.SLEEPY}:
            self.blink_ticks = 0
            self.blink_double = False
            return

        if self.idle_mode is IdleMode.STILL:
            self.blink_ticks = 0
            return

        if self.blink_ticks > 0:
            self.blink_ticks -= 1

        if self.blink_double and self.blink_ticks == 0:
            # Second blink in double-blink sequence
            self.blink_ticks = self._anim("blink_dur")
            self.blink_double = False

        if self.blink_ticks > 0:
            return

        if self.tick_count >= self.next_blink_at:
            self.blink_ticks = self._anim("blink_dur")
            if state is CharacterState.SLEEPY:
                self.blink_ticks = max(3, self._anim("blink_dur"))
            # Occasionally do a double-blink
            if random.random() < 0.18:
                self.blink_double = True
            lo = self._anim("blink_min")
            hi = self._anim("blink_max")
            self.next_blink_at = self.tick_count + random.randint(lo, hi)

    # ------------------------------------------------------------------
    # Main render
    # ------------------------------------------------------------------
    def _render_character(self) -> None:
        state = self.state_machine.current
        blink = self.blink_ticks > 0
        a = lambda k: self._anim(k)

        # --- orbit phase ---
        orbit_phase = (self.tick_count * a("orbit_speed")) % 1.0

        # happy flutter on click
        if state is CharacterState.HAPPY:
            flutter = math.sin(self.tick_count / 3.5) * 0.06
            orbit_phase += flutter

        # drag tilt
        orbit_tilt = 0.0
        if state is CharacterState.DRAG:
            orbit_tilt = math.sin(self.tick_count / 5.0) * 3.0
            orbit_phase += orbit_tilt * 0.002

        # dev mode: double speed and brightness
        orbit_brightness = a("orbit_brightness")
        if self.orbit_dev_mode:
            orbit_phase = (orbit_phase * 2.5) % 1.0
            orbit_brightness = max(1.0, orbit_brightness + 0.4)

        # --- breath ---
        breath_raw = self._ease_sin(self.tick_count / a("breath_period"))
        breath = a("breath_min") + (breath_raw + 1.0) / 2.0 * (a("breath_max") - a("breath_min"))

        # --- float / bob ---
        visual_width = 140
        visual_height = 140
        y = 0

        if a("float_amp") > 0 and self.idle_mode is not IdleMode.STILL:
            # Organic float: primary sin + secondary harmonic to avoid mechanical feel
            primary = math.sin(self.tick_count / a("float_period"))
            secondary = math.sin(self.tick_count / (a("float_period") * 2.3) + 1.8) * 0.35
            y = int((primary + secondary) * a("float_amp"))

        # Per-state size / animation overrides
        if state is CharacterState.DRAG:
            visual_width = 144
            visual_height = 136
        elif state in {CharacterState.HAPPY, CharacterState.SHY}:
            # Soft bounce
            bounce = self.tick_count % 4
            if bounce in {0, 1}:
                visual_width = 146
                visual_height = 134
            y = 4
        elif state is CharacterState.EXCITED:
            y = int(math.sin(self.tick_count / 3) * 6)

        float_offset = y

        # --- render ---
        pixmap = self.expression.render(
            state, self.tick_count, blink,
            orbit_phase=orbit_phase,
            breath=breath,
            float_offset=float_offset,
            orbit_brightness=orbit_brightness,
        )

        scaled = pixmap.scaled(
            visual_width, visual_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.label.setPixmap(scaled)
        self.label.resize(self.size())
        self.label.move((self.width() - visual_width) // 2, y)

    # ------------------------------------------------------------------
    # Mouse events
    # ------------------------------------------------------------------
    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            self.drag_started_at = event.globalPosition().toPoint()
            self.state_machine.start_drag()
            self.preferences.record_interaction("drag_start")
            self._render_character()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self.drag_offset is not None and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.settings.save_position(self.x(), self.y())
            if self._is_click(event):
                self.state_machine.cancel_drag_for_click()
                self.handle_click()
            else:
                self.state_machine.end_drag(self._now_ms())
            self.drag_offset = None
            self.drag_started_at = None
            self._render_character()
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _is_click(self, event: QMouseEvent) -> bool:
        if self.drag_started_at is None:
            return True
        distance = event.globalPosition().toPoint() - self.drag_started_at
        return abs(distance.x()) < 4 and abs(distance.y()) < 4

    # ------------------------------------------------------------------
    # Context menu
    # ------------------------------------------------------------------
    def build_context_menu(self) -> QMenu:
        menu = QMenu(self)
        hello = QAction("打招呼", self)
        switch_idle = QAction(
            f"切换待机动作：{self._next_idle_mode().value}", self
        )
        quiet = QAction(
            "安静模式：关" if self.state_machine.quiet_mode
            else "安静模式：开", self
        )
        restore_position = QAction("恢复默认位置", self)
        reset_preferences = QAction("重置本地偏好", self)
        hide_pet = QAction("暂时隐藏", self)
        quit_app = QAction("退出程序", self)

        hello.triggered.connect(self.say_random_message)
        switch_idle.triggered.connect(self.switch_idle_mode)
        quiet.triggered.connect(self.toggle_quiet_mode)
        restore_position.triggered.connect(self.restore_default_position)
        reset_preferences.triggered.connect(self.reset_local_preferences)
        hide_pet.triggered.connect(self.hide_temporarily)
        quit_app.triggered.connect(QApplication.instance().quit)

        menu.addAction(hello)
        menu.addAction(switch_idle)
        menu.addAction(quiet)
        menu.addAction(restore_position)
        menu.addSeparator()

        # --- State preview sub-menu (improved) ---
        preview_menu = QMenu("表情预览", menu)
        menu.addMenu(preview_menu)

        preview_states = [
            (CharacterState.IDLE, "待机"),
            (CharacterState.HAPPY, "开心"),
            (CharacterState.FOCUSED, "专注"),
            (CharacterState.SLEEPY, "困倦"),
            (CharacterState.DRAG, "拖拽"),
            (CharacterState.SHY, "害羞"),
            (CharacterState.EXCITED, "兴奋"),
            (CharacterState.THINKING, "思考"),
            (CharacterState.CONFUSED, "疑惑"),
            (CharacterState.SAD, "难过"),
        ]
        for cs, label in preview_states:
            action = QAction(f"预览 {label}", self)
            action.triggered.connect(lambda checked=False, s=cs: self.preview_state(s))
            preview_menu.addAction(action)

        # --- Dev tools sub-menu ---
        dev_menu = QMenu("开发工具", menu)
        menu.addMenu(dev_menu)
        dev_orbit = QAction(
            "轨道增强预览: ON" if self.orbit_dev_mode
            else "轨道增强预览: OFF", self
        )
        dev_orbit.triggered.connect(self._toggle_orbit_dev)
        dev_menu.addAction(dev_orbit)

        menu.addSeparator()
        menu.addAction(reset_preferences)
        menu.addAction(hide_pet)
        menu.addAction(quit_app)
        return menu

    def contextMenuEvent(self, event) -> None:
        menu = self.build_context_menu()
        menu.exec(QCursor.pos())

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _toggle_orbit_dev(self) -> None:
        self.orbit_dev_mode = not self.orbit_dev_mode
        status = "已开启" if self.orbit_dev_mode else "已关闭"
        self.bubble.show_text(
            f"轨道增强预览 {status}（仅开发用）",
            self.x() + self.width() - 12, self.y() + 18,
        )

    def say_random_message(self) -> None:
        self.preferences.record_interaction("greet")
        state = CharacterState.QUIET if self.state_machine.quiet_mode else CharacterState.IDLE
        text = self.dialogue.random_line(state)
        self.bubble.show_text(text, self.x() + self.width() - 12, self.y() + 18)

    def handle_click(self) -> None:
        state = self.state_machine.click(self._now_ms())
        self.preferences.record_interaction("click")
        self._render_character()
        self.bubble.show_text(
            self.dialogue.random_line(state),
            self.x() + self.width() - 12,
            self.y() + 18,
        )

    def switch_idle_mode(self) -> None:
        self.idle_mode = self._next_idle_mode()
        self.label.move(0, 0)
        self.say_random_message()

    def _next_idle_mode(self) -> IdleMode:
        modes = list(IdleMode)
        return modes[(modes.index(self.idle_mode) + 1) % len(modes)]

    def hide_temporarily(self) -> None:
        self.hide()
        QTimer.singleShot(5000, self.show)

    def toggle_quiet_mode(self) -> None:
        enabled = not self.state_machine.quiet_mode
        self.state_machine.set_quiet_mode(enabled)
        self.preferences.set_quiet_mode(enabled)
        self._render_character()
        self.bubble.show_text(
            self.dialogue.random_line(CharacterState.QUIET if enabled else CharacterState.IDLE),
            self.x() + self.width() - 12,
            self.y() + 18,
        )

    def preview_state(self, state: CharacterState) -> None:
        self.state_machine.preview(state, self._now_ms())
        self.preferences.record_interaction(f"preview_{state.value}")
        self._render_character()
        self.bubble.show_text(
            self.dialogue.random_line(state),
            self.x() + self.width() - 12,
            self.y() + 18,
        )

    def restore_default_position(self) -> None:
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 80, screen.bottom() - self.height() - 80)
        self.settings.save_position(self.x(), self.y())

    def reset_local_preferences(self) -> None:
        self.preferences.reset()
        self.state_machine.set_quiet_mode(False)
        self.bubble.show_text(
            "本地偏好已重置。",
            self.x() + self.width() - 12, self.y() + 18,
        )

    def _now_ms(self) -> int:
        return int(time.monotonic() * 1000)
