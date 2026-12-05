#!/bin/sh
# Reconstruit le site et le copie dans le dépôt publié, puis régénère les pages par adresse.
# Le contenu fait foi dans le dépôt publié (modifications de l'IMADS) : il est rapatrié ici avant tout, jamais écrasé.
set -e
P=/home/claude/pub-imads
cd /home/claude/imads21
if [ -n "$(git -C $P status --porcelain content)" ]; then echo "Contenu modifié localement dans le dépôt publié : arrêt."; exit 1; fi
git -C $P pull --rebase --autostash -q
rm -rf content && cp -r $P/content content
cp $P/site.json site.json
python3 build.py >/dev/null && python3 tools/cms.py >/dev/null
cp index.html $P/tools/template.html && cp tools/pages.py tools/cms.py tools/fields.json tools/emails.py $P/tools/
cp -r fonts js $P/ && cp admin/config.yml admin/index.html admin/theme.css admin/tableau.js $P/admin/
cp -r img/. $P/img/
rm -rf $P/serveur && mkdir -p $P/serveur && cp -r serveur/. $P/serveur/ && find $P/serveur/donnees -type f ! -name .htaccess -delete
mkdir -p $P/source/tools $P/source/admin
cp -r src $P/source/ && cp build.py $P/source/ && cp tools/cms.py tools/sync.sh tools/fields.json tools/emails.py $P/source/tools/ && cp admin/theme.css admin/tableau.js $P/source/admin/
cd $P && python3 tools/cms.py >/dev/null && python3 tools/emails.py >/dev/null && python3 tools/pages.py
