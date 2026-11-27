import json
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
FIELD_PREFIX = f"{PLUGIN_ID}_"
DEFAULT_SETTINGS = {
    "categories": "Video Quality, Audio Fidelity, Chemistry, Decoration, Storytelling",
    "minimum_required_fields": 5,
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
    return [category.strip() for category in categories if str(category).strip()]


def get_minimum_required_fields(settings, category_count):
    try:
        minimum = int(settings.get("minimum_required_fields", category_count))
    except (TypeError, ValueError):
        minimum = category_count
    return max(1, min(minimum, category_count)) if category_count else 0


def field_name(category):
    return f"{FIELD_PREFIX}{category.strip().lower().replace(' ', '_')}"


def parse_scores(scene, categories):
    custom_fields = scene.get("custom_fields", {}) or {}
    scores = {}
    for category in categories:
        value = custom_fields.get(field_name(category))
        if value is None:
            continue
        try:
            score = int(value)
        except (TypeError, ValueError):
            continue
        if 0 <= score <= 5:
            scores[category] = score
    return scores


def calculate_rating(scene, categories, minimum_required_fields):
    if not categories:
        return None
    scores = parse_scores(scene, categories)
    if len(scores) < minimum_required_fields:
        return None
    return round(sum(scores.values()) / len(scores) * 20)


def update_scene_rating(stash, scene, categories, minimum_required_fields):
    rating = calculate_rating(scene, categories, minimum_required_fields)
    if rating is None:
        return False
    if scene.get("rating100") == rating:
        return False
    stash.update_scene({"id": scene["id"], "rating100": rating})
    return True


def find_scenes(stash, unrated=False):
    filters = {}
    if unrated:
        filters["rating100"] = {"modifier": "IS_NULL"}
    result = stash.find_scenes(f=filters, filter={"per_page": -1})
    return result[1] if isinstance(result, tuple) else result


def process_scenes(stash, categories, minimum_required_fields, unrated=False):
    scenes = find_scenes(stash, unrated=unrated)
    updated = 0
    for scene in scenes:
        try:
            updated += update_scene_rating(stash, scene, categories, minimum_required_fields)
        except Exception as error:
            log.error(f"SCENE {scene.get('id')}: Failed to update rating: {error}")
    return updated


def handle_input(payload, stash):
    settings = get_settings(stash)
    categories = get_categories(settings)
    minimum = get_minimum_required_fields(settings, len(categories))
    args = payload.get("args", {})
    mode = args.get("mode")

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


