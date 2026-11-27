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


# How to use
Go to Settings. In the Tasks tab scroll down to section "Plugin Tasks".
You'll find this plugin under the header "Advanced Rating System".

  Here you'll find a couple of buttons to trigger some functionalities.

Configure the category names in the plugin settings and create matching Stash scene number fields using the `advancedRating_<category>` names. For example, the `Video Quality` category uses `advancedRating_video_quality`. Enter values from 0 to 5 in those fields; the plugin writes the calculated result to the scene rating.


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

VS Code provides two tasks for a faster test loop. Run `Build plugin` to create the zip, or run `Deploy plugin over SSH` to build first and copy the zip to a prompted remote directory. The deploy task asks for the SSH host, user, and remote directory; it uses your normal SSH agent or key configuration for authentication.





## Rating criteria example

  Calculated rating here should be 3.6 (3.5 stars depending on your settings)

- Acting number field: 3
- Camera number field: 4
- Story number field: 5
- Intensity number field: 2
- Chemistry number field: 4


## Deploy (not intuitive)
```rm stable/stashAppAdvancedRating.zip && zip -j "stable/stashAppAdvancedRating.zip" "stashAppAdvancedRating.py" "stashAppAdvancedRating.yml" && sha256sum stable/stashAppAdvancedRating.zip```
