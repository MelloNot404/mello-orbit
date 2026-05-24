from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QWidget


class Bubble(QWidget):
    def __init__(self) -> None:
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnTopHint,
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.label = QLabel(self)
        self.label.setStyleSheet(
            """
            QLabel {
                color: #3b2f2f;
                background: rgba(255, 250, 242, 235);
                border: 1px solid rgba(120, 92, 72, 100);
                border-radius: 10px;
                padding: 8px 12px;
                font-size: 14px;
                font-family: "Microsoft YaHei";
            }
            """
        )
        self.hide_timer = QTimer(self)
        self.hide_timer.setSingleShot(True)
        self.hide_timer.timeout.connect(self.hide)

    def show_text(self, text: str, x: int, y: int) -> None:
        self.label.setText(text)
        self.label.adjustSize()
        self.resize(self.label.size())
        self.move(x, y)
        self.show()
        self.raise_()
        self.hide_timer.start(2600)
