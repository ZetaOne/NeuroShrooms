#!/bin/sh
# Publish the committed web/ folder to the gh-pages branch.
set -e
touch web/.nojekyll; git add web
git diff --cached --quiet || { echo "Commit web/ first"; exit 1; }
git push origin "$(git subtree split --prefix web main)":refs/heads/gh-pages
