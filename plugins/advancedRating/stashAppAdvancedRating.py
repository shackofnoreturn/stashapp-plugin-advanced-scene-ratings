import json
import re
import sys

try:
    import stashapi.log as log
    from stashapi.stashapp import StashInterface
except ModuleNotFoundError:
    class _Log:
        def __getattr__(self, _name):
            return lambda *args, **kwargs: None

    log = _Log()
    StashInterface = None


PLUGIN_ID = "advancedRating"
ROOT_TAG_NAME = "Advanced Rating System"
SCORE_RANGE = range(6)
SCORE_TAG_PATTERN = re.compile(r"^(.+?)\s*:\s*([0-5])$")
DEFAULT_SETTINGS = {
    "categories": "video,audio,decoration,performance,chemistry",
    "minimum_required_tags": 5,
}


def read_stdin_json(stream=None):
    raw_input = (stream or sys.stdin).read()
    if not raw_input.strip():
        raise ValueError("No input received from stdin")
    try:
        value = json.loads(raw_input)
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON input: {error}") from error
    if not isinstance(value, dict):
        raise ValueError("JSON input must be an object")
    return value


def get_settings(stash):
    settings = DEFAULT_SETTINGS.copy()
    try:
        configured = stash.get_configuration().get("plugins", {})
        plugin_settings = configured.get(PLUGIN_ID) or configured.get("stashAppAdvancedRating", {})
        if isinstance(plugin_settings, dict):
            settings.update(plugin_settings)
    except Exception as error:
        log.error(f"PLUGIN CONFIGURATION: Failed to load settings: {error}")
    return settings


def get_categories(settings):
    categories = settings.get("categories", "")
    if isinstance(categories, str):
        categories = categories.split(",")
    return [category.strip().lower() for category in categories if str(category).strip()]


def get_minimum_required_tags(settings, category_count):
    value = settings.get("minimum_required_tags", settings.get("minimum_required_fields", category_count))
    try:
        minimum = int(value)
    except (TypeError, ValueError):
        minimum = category_count
    return max(1, min(minimum, category_count)) if category_count else 0


def category_tag_name(category):
    return category.strip().lower()


def score_tag_name(category, score):
    return f"{category_tag_name(category)}: {score}"


def tag_description(category, score=None):
    if score is None:
        return f"Rating category: {category_tag_name(category)}"
    return f"Advanced rating for {category_tag_name(category)}: {score} out of 5"


def parse_scores(scene, categories):
    category_names = {category_tag_name(category) for category in categories}
    scores = {}
    for tag in scene.get("tags", []):
        tag_name = tag.get("name", "") if isinstance(tag, dict) else str(tag)
        match = SCORE_TAG_PATTERN.fullmatch(tag_name.strip())
        if match and match.group(1).strip().lower() in category_names:
            scores[match.group(1).strip().lower()] = int(match.group(2))
    return scores


def calculate_rating(scene, categories, minimum_required_tags):
    if not categories:
        return None
    scores = parse_scores(scene, categories)
    if len(scores) < minimum_required_tags:
        return None
    return round(sum(scores.values()) / len(scores) * 20)


def update_scene_rating(stash, scene, categories, minimum_required_tags):
    rating = calculate_rating(scene, categories, minimum_required_tags)
    if rating is None or scene.get("rating100") == rating:
        return False
    stash.update_scene({"id": scene["id"], "rating100": rating})
    return True


def find_scenes(stash, unrated=False):
    filters = {}
    if unrated:
        filters["rating100"] = {"modifier": "IS_NULL"}
    result = stash.find_scenes(f=filters, filter={"per_page": -1})
    return result[1] if isinstance(result, tuple) else result


def process_scenes(stash, categories, minimum_required_tags, unrated=False):
    updated = 0
    for scene in find_scenes(stash, unrated=unrated):
        try:
            updated += update_scene_rating(stash, scene, categories, minimum_required_tags)
        except Exception as error:
            log.error(f"SCENE {scene.get('id')}: Failed to update rating: {error}")
    return updated


def upsert_tag(stash, name, description, parent_id=None):
    tag = stash.find_tag(name, create=False)
    if tag is None:
        tag = stash.create_tag({"name": name})
    if tag is None:
        raise RuntimeError(f"Unable to create tag '{name}'")
    update = {"id": tag["id"], "description": description, "sort_name": f"#{name}"}
    if parent_id:
        update["parent_ids"] = [parent_id]
    stash.update_tag(update)
    return tag


def create_rating_tags(stash, categories):
    root = upsert_tag(stash, ROOT_TAG_NAME, "Parent tag for Advanced Rating System categories")
    created = 1
    for category in categories:
        category_tag = upsert_tag(
            stash,
            category_tag_name(category),
            tag_description(category),
            root["id"],
        )
        created += 1
        for score in SCORE_RANGE:
            upsert_tag(
                stash,
                score_tag_name(category, score),
                tag_description(category, score),
                category_tag["id"],
            )
            created += 1
    return created


def handle_input(payload, stash):
    settings = get_settings(stash)
    categories = get_categories(settings)
    minimum = get_minimum_required_tags(settings, len(categories))
    args = payload.get("args", {})
    mode = args.get("mode")

    if mode == "create_tags":
        return create_rating_tags(stash, categories)
    if mode == "process_scenes":
        return process_scenes(stash, categories, minimum)
    if mode == "process_scenes_unrated":
        return process_scenes(stash, categories, minimum, unrated=True)
    if args.get("hookContext", {}).get("type") == "Scene.Update.Post":
        scene_id = args["hookContext"].get("id")
        if scene_id:
            scene = stash.find_scene(scene_id)
            return update_scene_rating(stash, scene, categories, minimum) if scene else False
    return None


def main(stream=None):
    try:
        payload = read_stdin_json(stream)
        if StashInterface is None:
            raise RuntimeError("Install stashapp-tools before running the plugin")
        stash = StashInterface(payload["server_connection"])
        handle_input(payload, stash)
    except (KeyError, RuntimeError, ValueError) as error:
        log.error(f"PLUGIN: {error}")


if __name__ == "__main__":
    main()


