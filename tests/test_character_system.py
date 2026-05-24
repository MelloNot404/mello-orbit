import tempfile
import unittest
from pathlib import Path

from mellopet.character.asset_manager import CharacterAssetManager
from mellopet.core.state_machine import CharacterState, PetStateMachine
from mellopet.services.dialogue_service import DialogueService
from mellopet.services.preference_service import PreferenceService


class CharacterSystemTests(unittest.TestCase):
    def test_default_lumo_v2_skin_loads_layered_assets(self):
        manager = CharacterAssetManager()

        skin = manager.load_skin()

        self.assertEqual(skin.skin_id, "lumo_v2")
        self.assertEqual(skin.display_name, "Mello")
        self.assertTrue(skin.layer_path("base", "body").exists())
        self.assertTrue(skin.layer_path("base", "orbit_front").exists())
        self.assertTrue(skin.layer_path("base", "inner_glow").exists())
        self.assertTrue(skin.layer_path("expressions", "eyes_idle").exists())
        self.assertTrue(skin.layer_path("effects", "sparkle").exists())

    def test_broken_skin_falls_back_to_default_lumo_v2(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            broken = root / "skins" / "broken"
            broken.mkdir(parents=True)
            (broken / "skin.json").write_text("{broken", encoding="utf-8")

            manager = CharacterAssetManager(root)
            skin = manager.load_skin("broken")

            self.assertEqual(skin.skin_id, "lumo_v2")

    def test_dialogue_service_reads_local_state_texts(self):
        service = DialogueService()

        idle_text = service.random_line(CharacterState.IDLE)

        self.assertIsInstance(idle_text, str)
        self.assertTrue(idle_text)
        self.assertTrue(any("安静" in text for text in service._dialogue["quiet"]))

    def test_preference_service_saves_local_preferences_and_stats(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "user_preferences.json"
            service = PreferenceService(path)

            service.set_quiet_mode(True)
            service.set_skin("custom_skin")
            service.record_interaction("click")
            reloaded = PreferenceService(path)

            self.assertTrue(reloaded.preferences().quiet_mode)
            self.assertEqual(reloaded.preferences().current_skin, "custom_skin")
            self.assertEqual(reloaded.preferences().interaction_counts["click"], 1)

    def test_state_machine_priorities_and_timeouts(self):
        machine = PetStateMachine(sleep_after_ms=5000)

        self.assertEqual(machine.current, CharacterState.IDLE)
        machine.start_drag()
        self.assertEqual(machine.current, CharacterState.DRAG)
        machine.click(now_ms=10)
        self.assertEqual(machine.current, CharacterState.DRAG)
        machine.end_drag(now_ms=20)
        self.assertEqual(machine.current, CharacterState.HAPPY)
        machine.tick(now_ms=4000)
        self.assertEqual(machine.current, CharacterState.IDLE)
        machine.tick(now_ms=6000)
        self.assertEqual(machine.current, CharacterState.SLEEPY)
        machine.click(now_ms=6100)
        self.assertEqual(machine.current, CharacterState.HAPPY)

    def test_state_machine_continuous_clicks_trigger_shy(self):
        machine = PetStateMachine()

        machine.click(now_ms=100)
        machine.click(now_ms=350)
        machine.click(now_ms=600)
        machine.click(now_ms=850)

        self.assertEqual(machine.current, CharacterState.SHY)

    def test_quiet_mode_lowers_disturbance_but_allows_click_feedback(self):
        machine = PetStateMachine()

        machine.set_quiet_mode(True)
        self.assertTrue(machine.quiet_mode)
        self.assertEqual(machine.current, CharacterState.QUIET)
        machine.click(now_ms=100)
        self.assertEqual(machine.current, CharacterState.HAPPY)
        machine.tick(now_ms=5000)
        self.assertEqual(machine.current, CharacterState.QUIET)


if __name__ == "__main__":
    unittest.main()
