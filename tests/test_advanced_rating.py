import importlib.util
import pathlib
import unittest


PLUGIN_PATH = pathlib.Path(__file__).parents[1] / "plugins" / "advancedRating" / "stashAppAdvancedRating.py"
SPEC = importlib.util.spec_from_file_location("advanced_rating", PLUGIN_PATH)
plugin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin)


class RatingTests(unittest.TestCase):
    def test_default_categories_are_used_when_configuration_is_missing(self):
        self.assertEqual(
            plugin.get_categories(plugin.DEFAULT_SETTINGS),
            ["video", "audio", "decoration", "performance", "chemistry"],
        )

    def test_category_names_are_normalized(self):
        self.assertEqual(plugin.get_categories({"categories": " Video, AUDIO, performance "}), ["video", "audio", "performance"])

    def test_calculates_average_from_present_category_scores(self):
        scene = {"custom_fields": {"advancedRating_acting": 3, "advancedRating_camera": 5}}
        self.assertEqual(plugin.calculate_rating(scene, ["Acting", "Camera", "Story"], 2), 80)

    def test_requires_minimum_number_of_categories(self):
        scene = {"custom_fields": {"advancedRating_acting": 5}}
        self.assertIsNone(plugin.calculate_rating(scene, ["Acting", "Camera"], 2))

    def test_ignores_missing_and_out_of_range_fields(self):
        scene = {"custom_fields": {"advancedRating_acting": 6, "advancedRating_camera": "invalid"}}
        self.assertEqual(plugin.parse_scores(scene, ["Acting", "Camera"]), {})

    def test_uses_stable_field_names(self):
        self.assertEqual(plugin.field_name("Video Quality"), "advancedRating_video_quality")

    def test_updates_only_the_calculated_scene_rating(self):
        class FakeStash:
            def __init__(self):
                self.update = None

            def update_scene(self, update):
                self.update = update

        stash = FakeStash()
        scene = {"id": "1", "custom_fields": {"advancedRating_acting": 3}}
        self.assertTrue(plugin.update_scene_rating(stash, scene, ["Acting"], 1))
        self.assertEqual(stash.update, {"id": "1", "rating100": 60})


if __name__ == "__main__":
    unittest.main()


