<p align="center"><img src="web/logo.svg" width="120" alt="NeuroShrooms logo: a red mushroom whose cap is a network"></p>

# NeuroShrooms

A rotatable map of neuroscience methods and the software that implements them.

**[Open the map](https://zetaone.github.io/NeuroShrooms/)**

## Editing

- `taxonomy/tree.txt` holds the topics as an indented outline.
- `taxonomy/links.txt` holds cross-links between topics.
- `taxonomy/tools.txt` attaches packages and repos to topics.
- `python3 taxonomy/check_tools.py` checks every tool link and fetches live GitHub details.
- `python3 taxonomy/build.py` rebuilds `web/index.html`.

Pushing to `main` redeploys the site.
