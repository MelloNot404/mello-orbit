from __future__ import annotations

import sys

from PySide6.QtWidgets import QApplication

from .pet_window import PetWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("MelloPet")
    app.setQuitOnLastWindowClosed(False)

    window = PetWindow()
    window.show()
    return app.exec()
