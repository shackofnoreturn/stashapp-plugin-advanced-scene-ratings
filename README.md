# Stashapp Plugin: Advanced Rating System
*This plugin allows you to automatically calculate a scenes rating based on different sub-criteria.*

# What
Curate scenes on audio and video quality, performance or any other categories you desire.
  
Each scene gets an additional numeric custom field for every configured category. When viewing a scene, enter a number from 0 to 5 in each field. When you save the scene an average calculation is made and the rating of that scene is set.


# Why
I created this plugin because I used to do this all manually and like to afterwards sort out my videos not only based on a single general rating factor.
If you want to remove all scenes which did not look very good image wise, you can filter for the numeric video field and make room for others.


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
4. Configure the categories and minimum required fields in the plugin settings.
5. Create one Stash scene number field for each category, using the names described below.
6. Enter values from `0` to `5` in the scene fields and save the scene. The `Scene.Update.Post` hook calculates and writes the scene's normal rating.

For repository development, run the build first:

```bash
./build_site.sh
```

This creates `_site/stashAppAdvancedRating.zip`. That zip contains `stashAppAdvancedRating.py` and `stashAppAdvancedRating.yml` at its root. Extract those two files into the `advancedRating` directory under the Stash plugin path, then reload plugins. In VS Code, the `Build plugin` task performs the same build, and `Deploy plugin over SSH` builds and runs `scripts/deploy_plugin.sh`.


# How to use
Go to Settings. In the Tasks tab scroll down to section "Plugin Tasks".
You'll find this plugin under the header "Advanced Rating System".

  Here you'll find a couple of buttons to trigger some functionalities.

The default categories are `video,audio,decoration,performance,chemistry`, and the default minimum is `5`. Configure the category names in the plugin settings and create matching Stash scene number fields using the `advancedRating_<category>` names. For example, the default `video` category uses `advancedRating_video`. Enter values from 0 to 5 in those fields; the plugin writes the calculated result to the scene rating.

The current plugin is a backend `raw` plugin, so it cannot add a new scene editor tab or clickable star controls to the Stash frontend. The supported workflow is to create the number fields in Stash and edit their values on the scene. A future frontend extension could provide star controls while continuing to store the same `advancedRating_<category>` values.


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

- Acting number field: 3
- Camera number field: 4
- Story number field: 5
- Intensity number field: 2
- Chemistry number field: 4


## Deploy (not intuitive)
```rm stable/stashAppAdvancedRating.zip && zip -j "stable/stashAppAdvancedRating.zip" "stashAppAdvancedRating.py" "stashAppAdvancedRating.yml" && sha256sum stable/stashAppAdvancedRating.zip```
