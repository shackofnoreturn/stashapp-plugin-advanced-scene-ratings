import importlib.util
import pathlib
import unittest


PLUGIN_PATH = pathlib.Path(__file__).parents[1] / "plugins" / "advancedRating" / "stashAppAdvancedRating.py"
SPEC = importlib.util.spec_from_file_location("advanced_rating", PLUGIN_PATH)
plugin = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(plugin)


class RatingTests(unittest.TestCase):
    def test_default_categories_are_used(self):
        self.assertEqual(
            plugin.get_categories(plugin.DEFAULT_SETTINGS),
            ["video", "audio", "decoration", "performance", "chemistry"],
        )

    def test_calculates_average_from_score_tags(self):
        scene = {"tags": [{"name": "acting: 3"}, {"name": "camera: 5"}]}
        self.assertEqual(plugin.calculate_rating(scene, ["Acting", "Camera", "Story"], 2), 80)

    def test_ignores_invalid_and_unconfigured_tags(self):
        scene = {"tags": ["acting: 6", "other: 4", "camera: 2"]}
        self.assertEqual(plugin.parse_scores(scene, ["Acting", "Camera"]), {"camera": 2})

    def test_create_tags_builds_described_hierarchy(self):
        class FakeStash:
            def __init__(self):
                self.tags = {}
                self.updates = []

            def find_tag(self, name, create=False):
                return self.tags.get(name)

            def create_tag(self, data):
                tag = {"id": str(len(self.tags) + 1), "name": data["name"]}
                self.tags[tag["name"]] = tag
                return tag

            def update_tag(self, data):
                self.updates.append(data)

        stash = FakeStash()
        self.assertEqual(plugin.create_rating_tags(stash, ["video"]), 8)
        self.assertEqual(len(stash.tags), 8)
        root_update = next(update for update in stash.updates if update["id"] == "1")
        self.assertEqual(root_update["description"], "Parent tag for Advanced Rating System categories")
        score_update = next(update for update in stash.updates if update["id"] == "3")
        self.assertEqual(score_update["parent_ids"], ["2"])
        self.assertEqual(score_update["description"], "Advanced rating for video: 0 out of 5")


if __name__ == "__main__":
    unittest.main()


