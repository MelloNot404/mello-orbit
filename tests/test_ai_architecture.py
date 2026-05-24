import tempfile
import unittest
from pathlib import Path

from mellopet.ai_config import AiMode, ModelSettings
from mellopet.providers.base_provider import ChatMessage, ProviderUnavailable
from mellopet.providers.local_provider import LocalProvider
from mellopet.providers.none_provider import NoneProvider
from mellopet.providers.openai_compatible_provider import OpenAICompatibleProvider
from mellopet.services.ai_service import AiService


class AiArchitectureTests(unittest.TestCase):
    def test_model_settings_default_to_offline_none_mode(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            settings = ModelSettings(Path(temp_dir) / "model_settings.json")

            config = settings.model_config()

            self.assertEqual(config.mode, AiMode.NONE)
            self.assertEqual(config.model_name, "")
            self.assertEqual(config.base_url, "")
            self.assertEqual(config.api_key_env, "MELLOPET_API_KEY")

    def test_model_settings_save_without_plain_api_key(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "model_settings.json"
            settings = ModelSettings(path)

            settings.save_model_config(
                mode=AiMode.API,
                model_name="future-model",
                base_url="user-configured-base-url",
                api_key_env="CUSTOM_KEY",
            )

            raw = path.read_text(encoding="utf-8")
            self.assertIn("future-model", raw)
            self.assertIn("CUSTOM_KEY", raw)
            self.assertNotIn('"api_key":', raw)
            self.assertNotIn("secret-token", raw)

    def test_ai_service_none_mode_is_disabled_and_local_only(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            service = AiService(ModelSettings(Path(temp_dir) / "model_settings.json"))

            status = service.status()

            self.assertFalse(status.enabled)
            self.assertEqual(status.mode, AiMode.NONE.value)
            self.assertIn("暂未启用", status.message)

    def test_future_providers_are_stubs_without_network_calls(self):
        none = NoneProvider()
        local = LocalProvider()
        api = OpenAICompatibleProvider()
        message = ChatMessage(role="user", content="你好")

        self.assertFalse(none.status().enabled)
        self.assertFalse(local.status().enabled)
        self.assertFalse(api.status().enabled)
        self.assertIn("本地语句", none.generate_reply([message]))
        with self.assertRaises(ProviderUnavailable):
            local.generate_reply([message])
        with self.assertRaises(ProviderUnavailable):
            api.generate_reply([message])


if __name__ == "__main__":
    unittest.main()
