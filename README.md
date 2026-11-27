# Stashapp Plugin: Advanced Rating System
*This plugin allows you to automatically calculate a scenes rating based on different sub-criteria.*

# What
Curate scenes on audio and video quality, performance or any other categories you desire.
  
Each scene gets an additional couple of integer fields, from 1 up to 10 kinds. When viewing a scene, enter a number from 0 to 5 (range customizable) in each category. When you save the scene an average calculation is made and the rating of that scene is set.


# Why
I created this plugin because I used to do this all manually and like to afterwards sort out my videos not only based on a single general rating factor.
If you want to for example remove all the scenes which didn't look very good image wise. You can now filter for "Video: 1" subrating and make room for others.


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





## Rating criteria example

  Calculated rating here should be 3.6 (3.5 stars depending on your settings)

- Acting: 3
- Camera: 4
- Story: 5
- Intensity: 2
- Chemistry: 4


## Deploy (not intuitive)
```rm stable/stashAppAdvancedRating.zip && zip -j "stable/stashAppAdvancedRating.zip" "stashAppAdvancedRating.py" "stashAppAdvancedRating.yml" && sha256sum stable/stashAppAdvancedRating.zip```
