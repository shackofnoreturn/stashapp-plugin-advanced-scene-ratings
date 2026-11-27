import importlib.util
import pathlib
import unittest


PLUGIN_PATH = pathlib.Path(__file__).parents[1] / "plugins" / "advancedRating" / "stashAppAdvancedRating.py"
SPEC = importlib.util.spec_from_file_location("advanced_rating", PLUGIN_PATH)
plugin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin)


class RatingTests(unittest.TestCase):
    def test_calculates_average_from_present_category_scores(self):
        scene = {"tags": [{"name": "Acting: 3"}, {"name": "Camera: 5"}]}
        self.assertEqual(plugin.calculate_rating(scene, ["Acting", "Camera", "Story"], 2), 80)

    def test_requires_minimum_number_of_categories(self):
        scene = {"tags": [{"name": "Acting: 5"}]}
        self.assertIsNone(plugin.calculate_rating(scene, ["Acting", "Camera"], 2))

    def test_last_score_for_a_category_wins(self):
        scene = {"tags": ["Acting: 1", "Acting: 4"]}
        self.assertEqual(plugin.parse_scores(scene, ["Acting"]), {"Acting": 4})

    def test_ignores_similar_or_invalid_tags(self):
        scene = {"tags": ["Acting: 6", "Acting extra: 4", "Camera: 2"]}
        self.assertEqual(plugin.parse_scores(scene, ["Acting", "Camera"]), {"Camera": 2})


if __name__ == "__main__":
    unittest.main()


