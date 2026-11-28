# Stashapp Plugin: Advanced Rating System
*This plugin allows you to automatically calculate a scenes rating based on different sub-criteria.*

# What
Curate scenes on audio and video quality, performance or any other categories you desire.
  
Each scene can be rated by assigning one score tag from 0 to 5 for every configured category. When enough category score tags are present, an average calculation is made and the scene rating is set.


# Why
I created this plugin because I used to do this all manually and like to afterwards sort out my videos not only based on a single general rating factor.
If you want to remove all scenes which did not look very good image wise, you can filter for the `video: 1` score tag and make room for others.


# How to install
1. Go to settings page (cog wheel icon top-right)
2. Go to plugins section (left menu)
3. Under "Available Plugins" click on "Add Source" button
4. Fill in these fields and click "Confirm"
- Name: Advanced Rating System
- Source URL: https://shackofnoreturn.github.io/stashapp-plugin-advanced-scene-ratings/main/index.yml
5. Unfold "Advanced Rating System" under "Available Plugins" and click the checkmark next to the desired plugins
6. Click "Install" button in the upper right corner

## Manual installation and local testing

The plugin is read from a directory containing exactly these two files:

```text
advancedRating/
  stashAppAdvancedRating.py
  stashAppAdvancedRating.yml
```

The directory name is not important, but both files must be in the same directory. The YAML file tells Stash to execute the Python file. Do not copy the repository's `plugins` directory itself into the Stash plugin directory, and do not leave the files inside the downloaded zip after extracting it.

For a manual installation, copy the `advancedRating` directory to the `plugins` directory configured by your Stash instance. A typical Linux or Docker-host layout is:

```text
/opt/docker/data/testing/stash/stash/plugins/advancedRating/
  stashAppAdvancedRating.py
  stashAppAdvancedRating.yml
```

On Windows, use the equivalent `plugins\advancedRating` directory inside the Stash data directory. The exact location is the directory configured by Stash's plugin path setting, not necessarily the repository directory.

After copying the files:

1. Open Stash Settings and open the Plugins page.
2. Reload plugins, or restart Stash if your version does not provide a reload action.
3. Confirm that `Advanced Rating System` appears in the installed plugins and that its tasks are available.
4. Configure the categories and minimum required tags in the plugin settings.
5. Run the **Create Rating Tags** task.
6. Assign one score tag per category to a scene and save it. The `Scene.Update.Post` hook calculates and writes the scene's normal rating.

For repository development, run the build first:

```bash
./build_site.sh
```

This creates `_site/stashAppAdvancedRating.zip`. That zip contains `stashAppAdvancedRating.py` and `stashAppAdvancedRating.yml` at its root. Extract those two files into the `advancedRating` directory under the Stash plugin path, then reload plugins. In VS Code, the `Build plugin` task performs the same build, and `Deploy plugin over SSH` builds and runs `scripts/deploy_plugin.sh`.


# How to use
Go to Settings. In the Tasks tab scroll down to section "Plugin Tasks".
You'll find this plugin under the header "Advanced Rating System".

  Here you'll find a couple of buttons to trigger some functionalities.

The default categories are `video,audio,decoration,performance,chemistry`, and the default minimum is `5`. Run **Create Rating Tags** after changing the category list. It creates this hierarchy:

```text
Advanced Rating System/
  video/
    video: 0
    video: 1
    ...
    video: 5
  audio/
    audio: 0
    ...
```

Assign one score tag per category to a scene. Stash can then filter directly for tags such as `video: 2`. The plugin calculates the overall scene rating on `Scene.Update.Post` and through the processing tasks.

The plugin is a backend `raw` plugin, so it uses Stash's native tag editor and filtering rather than adding a custom scene editor tab.


## Development

The rating rules are covered by the standard-library test suite, so changes can be checked without a running Stash instance:

```bash
python -m unittest discover -s tests -v
```

To build the installable plugin index locally, use a Bash shell with Git and Zip available:

```bash
./build_site.sh
```

The generated `_site` directory contains the same zip and `index.yml` files used by the GitHub Pages deployment. Install the local zip in a disposable Stash instance to verify API integration and hooks.

VS Code provides two tasks for a faster test loop. Run `Build plugin` to create the zip, or run `Deploy plugin over SSH` to build and install it remotely. The deploy task asks for the SSH host, user, and remote `plugins` directory, then streams the archive through one SSH session. The Debian host uses its built-in `python3` `zipfile` module to create `advancedRating` and extract the files, so `unzip` is not required and the password is requested only once. The task uses your normal SSH agent or key configuration for authentication.





## Rating criteria example

  Calculated rating here should be 3.6 (3.5 stars depending on your settings)

- `acting: 3`
- `camera: 4`
- `story: 5`
- `intensity: 2`
- `chemistry: 4`


## Deploy (not intuitive)
```rm stable/stashAppAdvancedRating.zip && zip -j "stable/stashAppAdvancedRating.zip" "stashAppAdvancedRating.py" "stashAppAdvancedRating.yml" && sha256sum stable/stashAppAdvancedRating.zip```
