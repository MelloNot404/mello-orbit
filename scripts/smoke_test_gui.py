from __future__ import annotations

import tempfile
from pathlib import Path

from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from mellopet.config import PetSettings
from mellopet.core import CharacterState
from mellopet.pet_window import IdleMode, PetWindow
from mellopet.services.preference_service import PreferenceService


def main() -> int:
    app = QApplication([])
    with tempfile.TemporaryDirectory() as temp_dir:
        settings = PetSettings(Path(temp_dir) / "settings.json")
        preferences = PreferenceService(Path(temp_dir) / "user_preferences.json")
        window = PetWindow(settings, preferences)
        window.show()
        QTest.qWaitForWindowExposed(window)

        if window.state_machine.current not in {CharacterState.IDLE, CharacterState.QUIET}:
            raise AssertionError("初始状态不正确")

        start = window.pos()
        QTest.mousePress(window, Qt.MouseButton.LeftButton, pos=QPoint(50, 50))
        QApplication.processEvents()
        if window.state_machine.current is not CharacterState.DRAG:
            raise AssertionError("按住拖动时没有进入 drag 状态")
        QTest.mouseMove(window, QPoint(92, 84), delay=80)
        QTest.mouseRelease(window, Qt.MouseButton.LeftButton, pos=QPoint(92, 84))
        QApplication.processEvents()
        if window.pos() == start:
            raise AssertionError("拖拽后窗口位置没有变化")
        if settings.position() != (window.x(), window.y()):
            raise AssertionError("拖拽后位置没有保存到配置")

        window.say_random_message()
        QApplication.processEvents()
        if not window.bubble.isVisible():
            raise AssertionError("气泡文本没有显示")

        QTest.mouseClick(window, Qt.MouseButton.LeftButton, pos=QPoint(50, 50))
        QApplication.processEvents()
        if window.state_machine.current is not CharacterState.HAPPY:
            raise AssertionError("单击没有触发 happy 状态")

        for _ in range(3):
            window.handle_click()
        QApplication.processEvents()
        if window.state_machine.current is not CharacterState.SHY:
            raise AssertionError("连续点击没有触发 shy 状态")

        before = window.idle_mode
        window.switch_idle_mode()
        QApplication.processEvents()
        if window.idle_mode == before or window.idle_mode not in list(IdleMode):
            raise AssertionError("待机动作没有切换")

        menu = window.build_context_menu()
        menu_texts = [action.text() for action in menu.actions() if not action.isSeparator()]
        expected = ["打招呼", "暂时隐藏", "退出程序", "恢复默认位置", "重置本地偏好"]
        if not all(text in menu_texts for text in expected):
            raise AssertionError(f"右键菜单缺少必要项：{menu_texts}")
        if not any(text.startswith("切换待机动作") for text in menu_texts):
            raise AssertionError(f"右键菜单缺少切换待机动作项：{menu_texts}")
        if not any(text.startswith("安静模式") for text in menu_texts):
            raise AssertionError(f"右键菜单缺少安静模式项：{menu_texts}")
        preview_menu = next((action.menu() for action in menu.actions() if action.menu()), None)
        if preview_menu is None:
            raise AssertionError("右键菜单缺少表情预览二级菜单")
        preview_texts = [action.text() for action in preview_menu.actions()]
        if "预览 疑惑" not in preview_texts or "预览 专注" not in preview_texts:
            raise AssertionError(f"表情预览缺少必要状态：{preview_texts}")

        window.toggle_quiet_mode()
        QApplication.processEvents()
        if not preferences.preferences().quiet_mode:
            raise AssertionError("安静模式偏好没有保存")

        window.preview_state(CharacterState.CONFUSED)
        QApplication.processEvents()
        if window.state_machine.current is not CharacterState.CONFUSED:
            raise AssertionError("表情预览没有切换状态")

        window.hide_temporarily()
        QApplication.processEvents()
        if window.isVisible():
            raise AssertionError("暂时隐藏没有生效")
        QTest.qWait(5200)
        if not window.isVisible():
            raise AssertionError("暂时隐藏后没有自动恢复")

        quit_action = next(action for action in menu.actions() if action.text() == "退出程序")
        QTimer.singleShot(0, quit_action.trigger)
        app.exec()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
