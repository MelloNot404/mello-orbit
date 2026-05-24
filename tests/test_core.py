import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path
import sys

from mellopet.assets import find_pet_frames
from mellopet.config import PetSettings
from mellopet.messages import BUBBLE_MESSAGES
from mellopet.paths import resource_path


class CoreBehaviorTests(unittest.TestCase):
    def test_resource_path_points_inside_project_when_not_frozen(self):
        resolved = resource_path("assets")

        self.assertTrue(resolved.name == "assets")
        self.assertTrue(resolved.exists())

    def test_resource_path_prefers_external_assets_next_to_exe_when_frozen(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            app_dir = Path(temp_dir) / "MelloPet"
            external_assets = app_dir / "assets"
            bundled_assets = app_dir / "_internal" / "assets"
            external_assets.mkdir(parents=True)
            bundled_assets.mkdir(parents=True)
            exe = app_dir / "MelloPet.exe"
            exe.write_bytes(b"fake")

            with (
                mock.patch.object(sys, "frozen", True, create=True),
                mock.patch.object(sys, "executable", str(exe)),
                mock.patch.object(sys, "_MEIPASS", str(app_dir / "_internal"), create=True),
            ):
                self.assertEqual(resource_path("assets"), external_assets)

    def test_pet_settings_saves_and_loads_position(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "settings.json"
            settings = PetSettings(settings_path)

            settings.save_position(320, 240)
            reloaded = PetSettings(settings_path)

            self.assertEqual(reloaded.position(), (320, 240))

    def test_pet_settings_recovers_from_broken_json(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "settings.json"
            settings_path.write_text("{broken", encoding="utf-8")

            settings = PetSettings(settings_path)

            self.assertIsNone(settings.position())

    def test_find_pet_frames_uses_numbered_local_pngs_first(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            assets = Path(temp_dir)
            (assets / "pet_2.png").write_bytes(b"fake")
            (assets / "pet_1.png").write_bytes(b"fake")
            (assets / "other.png").write_bytes(b"fake")

            frames = find_pet_frames(assets)

            self.assertEqual([frame.name for frame in frames], ["pet_1.png", "pet_2.png"])

    def test_bubble_messages_are_local_chinese_texts(self):
        self.assertGreaterEqual(len(BUBBLE_MESSAGES), 3)
        serialized = json.dumps(BUBBLE_MESSAGES, ensure_ascii=False)
        self.assertIn("今天也要加油", serialized)


if __name__ == "__main__":
    unittest.main()
