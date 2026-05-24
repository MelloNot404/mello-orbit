from __future__ import annotations

import math

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap, QTransform
from PySide6.QtSvg import QSvgRenderer

from mellopet.character.asset_manager import CharacterAssetManager, SkinDefinition
from mellopet.core.state_machine import CharacterState


class ExpressionController:
    def __init__(self, skin: SkinDefinition | None = None, size: int = 160) -> None:
        self.size = size
        self.skin = skin or CharacterAssetManager().load_skin("lumo_v2")

    def render(
        self,
        state: CharacterState,
        tick: int = 0,
        blink: bool = False,
        orbit_phase: float = 0.0,
        breath: float = 0.5,
        float_offset: float = 0.0,
        orbit_brightness: float = 1.0,
    ) -> QPixmap:
        pixmap = QPixmap(self.size, self.size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        if blink and state in {CharacterState.IDLE, CharacterState.SLEEPY}:
            idle_def = self.skin.states.get(state.value) or self.skin.states.get("idle", {})
            layers = []
            for group in ("base", "expressions", "effects"):
                for name in idle_def.get(group, []):
                    if "eyes" in name.lower():
                        continue
                    path = self.skin.layer_path(group, name)
                    if path.exists():
                        layers.append((group, name, path))
                if group == "expressions":
                    blink_path = self.skin.layer_path("expressions", "eyes_blink")
                    if blink_path.exists():
                        layers.append(("expressions", "eyes_blink", blink_path))
        else:
            state_def = self.skin.states.get(state.value) or self.skin.states.get("idle") or {}
            layers = []
            for group in ("base", "expressions", "effects"):
                for name in state_def.get(group, []):
                    path = self.skin.layer_path(group, name)
                    if path.exists():
                        layers.append((group, name, path))

        rendered_any = False
        cx, cy = float(self.size) / 2, float(self.size) * 0.44

        for group, name, path in layers:
            renderer = QSvgRenderer(str(path))
            if not renderer.isValid():
                continue

            painter.save()

            # Orbit animation: rotation around body center
            if "orbit" in name.lower():
                angle = orbit_phase * 360.0
                t = QTransform()
                t.translate(cx, cy)
                t.rotate(angle)
                if "back" in name.lower():
                    t.rotate(180)
                t.translate(-cx, -cy)
                painter.setTransform(t, True)
                painter.setOpacity(max(0.15, orbit_brightness))

            # Inner glow breathing
            elif "inner_glow" in name.lower():
                alpha = 0.35 + breath * 0.55
                painter.setOpacity(max(0.12, min(1.0, alpha)))

            # Shadow: scale and opacity tied to float height
            elif "shadow" in name.lower():
                shadow_scale = 1.0 - abs(float_offset) * 0.05
                shadow_opacity = 0.70 + float_offset * 0.04
                painter.setOpacity(max(0.30, min(1.0, shadow_opacity)))
                t = QTransform()
                t.translate(cx, 135)
                t.scale(shadow_scale, shadow_scale * 0.7)
                t.translate(-cx, -135)
                painter.setTransform(t, True)

            # Body: subtle scale modulation with breath for organic feel
            elif "body" in name.lower() and "orbit" not in name.lower():
                body_scale = 1.0 + (breath - 0.5) * 0.03
                t = QTransform()
                t.translate(cx, cy)
                t.scale(body_scale, body_scale)
                t.translate(-cx, -cy)
                painter.setTransform(t, True)

            renderer.render(painter, QRectF(0, 0, self.size, self.size))
            rendered_any = True
            painter.restore()

        if not rendered_any:
            self._draw_fallback(painter, state, tick)

        painter.end()
        return pixmap

    def _draw_fallback(self, painter: QPainter, state: CharacterState, tick: int) -> None:
        bob = math.sin(tick / 10) * 2
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(140, 170, 166, 210))
        painter.drawEllipse(QRectF(32, 34 + bob, 96, 90))
        painter.setBrush(QColor(255, 255, 255, 25))
        painter.drawEllipse(QRectF(52, 42 + bob, 28, 16))
        painter.setBrush(QColor(26, 24, 40))
        if state is CharacterState.SLEEPY:
            painter.drawRoundedRect(QRectF(56, 75 + bob, 18, 4), 2, 2)
            painter.drawRoundedRect(QRectF(88, 75 + bob, 18, 4), 2, 2)
        else:
            painter.drawEllipse(QRectF(57, 68 + bob, 12, 16))
            painter.drawEllipse(QRectF(93, 68 + bob, 12, 16))
        painter.setBrush(QColor(70, 66, 76))
        painter.drawRoundedRect(QRectF(70, 98 + bob, 22, 5), 3, 3)
