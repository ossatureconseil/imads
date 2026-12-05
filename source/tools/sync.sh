#!/bin/sh
# Reconstruit le site et le copie dans le dépôt publié, puis régénère les pages par adresse.
set -e
cd /home/claude/imads21 && python3 build.py >/dev/null && python3 tools/cms.py >/dev/null
P=/home/claude/pub-imads
cp index.html $P/tools/template.html && cp tools/pages.py $P/tools/
cp -r fonts js $P/ && cp -r content/. $P/content/ && cp admin/config.yml admin/index.html admin/theme.css admin/tableau.js $P/admin/
cp -r img/. $P/img/
cd $P && python3 tools/pages.py
