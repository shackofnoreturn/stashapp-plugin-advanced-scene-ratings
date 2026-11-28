# Todo

- [x] Completely rebuild this plugin for stashapp. Check the updated README.md file what we want. Also I would like to know about development procedures to quickly test changes because my process at the moment is slow and not automated.
- [x] .vscode task to build the plugin and another to put it on a remote host over ssh probably at /opt/docker/data/testing/stash/stash/? (I forgot how it goes on) I can provide the target, credentials when running the task.

- [x] I had to enter my password multiple times, which sucks. Also got an error: bash: line 1: unzip: command not found
Perhaps it's better to create a legit script for this. The target host is a debian machine by the way.

- [ ] I want defaults already filled in, in the config field "Categories". "video,audio,decoration,performance,chemistry" And set the "Minimum required fields" default to 5. I also need to enter the fields on my own when I'm editing a scene in the pattern of advancedRating_<category>. It's a step forward but I'm not pleased with this. Perhaps this should be on another tab like next to "edit". And in that tab should be the fields based of my "categories" and I can click how many stars I'm giving it. So 5 gray stars and wherever I click is the rating and they go yellow. And then save  the underlying scores ofcourse. Suggest anything else if you have a more intuitive idea.
