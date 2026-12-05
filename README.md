# Site internet de l'IMADS

Institut Malien des Administrateurs et Dirigeants Sociaux, Bamako.
Note technique pour toute personne qui reprend le site.

## En bref

- Site statique, hébergé sur GitHub Pages. Il n'y a ni serveur ni base de données à entretenir.
- Les contenus sont dans des fichiers JSON (`content/`). L'équipe de l'IMADS les modifie depuis l'espace de gestion (`/admin/`, Sveltia CMS), sans connaissance technique.
- Chaque page a sa propre adresse (`/formations/`, `/agenda/`…), avec son titre, sa description et son image de partage.

## Organisation des fichiers

| Dossier ou fichier | Rôle |
| --- | --- |
| `index.html`, `<page>/index.html`, `404.html` | Pages publiées, générées par `tools/pages.py` à partir de `tools/template.html` |
| `content/` | Contenus du site (sessions, formations, actualités, textes, coordonnées) |
| `img/` | Photos (WebP). `img/uploads/` : photos ajoutées depuis l'espace de gestion. `img/partage/` : images de partage générées |
| `fonts/`, `js/` | Polices et bibliothèque d'animation, hébergées sur le site (aucun appel à un service tiers) |
| `admin/` | Espace de gestion : `config.yml` (rubriques et champs proposés à l'équipe), habillage IMADS dans `index.html`, Sveltia CMS, ses polices et sa traduction française hébergés sur le site |
| `source/` | Code source : `src/` (HTML, CSS, JS), `build.py`, `tools/cms.py` |
| `site.json` | Adresse du site, dépôt, relais de connexion et ouverture aux moteurs de recherche |
| `.github/workflows/` | Régénération automatique des pages et veille du site |
| `option-1/` | Version 1 de la proposition (comparaison) |

## Modifier le code

```
python3 source/build.py                    # assemble source/src en source/index.html
cp source/index.html tools/template.html
python3 tools/cms.py                       # régénère admin/config.yml (fait aussi par l'action)
python3 tools/pages.py                     # régénère les pages, le plan du site et robots.txt
```

Règle : le contenu (`content/`) fait foi dans ce dépôt, car l'IMADS le modifie depuis l'espace de gestion. Une copie de travail ne doit jamais l'écraser : toujours récupérer `content/` d'ici avant de reconstruire (c'est ce que fait `source/tools/sync.sh`).

Les contenus sont lus au chargement (`content/*.json`). Une copie de secours est intégrée à la page, au cas où ces fichiers ne répondent pas.

## Ce qui se passe quand l'équipe modifie un contenu

1. L'espace de gestion enregistre le changement dans `content/` (un commit par modification, avec l'historique complet).
2. Mode de publication : brouillon, puis « prêt ». La personne peut aussi publier directement.
3. L'action « Pages par adresse » :
   - donne une adresse aux éléments ajoutés sans adresse (calculée à partir du titre ; les mêmes règles sont appliquées dans le site en attendant) ;
   - régénère `admin/config.yml`, pour que les listes de pages proposées dans les liens soient à jour ;
   - régénère les titres, descriptions, images de partage et le plan du site, retire les pages des éléments supprimés, puis relance la publication.
   Elle tourne aussi chaque nuit, pour mettre en ligne le jour J les actualités datées dans le futur.
4. Le site en ligne est à jour en une à deux minutes.

## Espace de gestion

- **Accueil :** à l'ouverture, une page d'accueil (`admin/tableau.js`) présente les chiffres du site et les ajouts courants. Elle lit les contenus publiés et l'API publique de GitHub (brouillons ouverts, dernières modifications ; 60 appels par heure et par adresse, résultats gardés 2 minutes).
- **Habillage :** `admin/theme.css`. Libellés de Sveltia renommés : `admin/locales/fr.json` (liste des changements dans `tools/libelles-espace-gestion.json`, à réappliquer après une mise à jour de Sveltia).
- **Champs :** pensés sans vocabulaire technique (choix dans des listes, adresses de page automatiques). Les réglages techniques (formulaires, mesure d'audience) sont masqués : ils se modifient directement dans `content/reglages.json` sur GitHub.
- **Création puis lien :** un élément tout juste créé (formation, actualité) n'est proposé dans les listes de liens qu'après le passage de l'action, environ deux minutes plus tard.

## Formulaires

- **Sans service configuré :** le formulaire ouvre la messagerie du visiteur, avec la demande pré-remplie et adressée à l'e-mail des Coordonnées.
- **Avec un service** (Formspree, Web3Forms ou équivalent) : renseigner son adresse dans `content/reglages.json`, champ `formulaire_adresse` (et `formulaire_cle` si le service le demande), directement sur GitHub. Les demandes arrivent alors directement par e-mail.
- **E-mails :** les modèles (accusés de réception, notification à l'IMADS, confirmation d'abonnement, alerte à chaque nouvelle actualité) sont dans `emails/`, avec leur mode d'emploi `emails/LISEZMOI.md`. Le flux `flux.xml` permet l'envoi automatique des alertes aux abonnés. L'envoi se fait sans frais depuis l'hébergement de l'IMADS : programme dans `serveur/`, installation dans `serveur/INSTALLATION.md`.
- **Anti-spam :** un champ piège invisible. Les envois qui le remplissent sont ignorés.
- **Erreur :** si l'envoi échoue, un message propose le téléphone et l'e-mail de l'institut.

## Mesure d'audience

Elle est désactivée par défaut. Pour l'activer :
1. Créer un compte GoatCounter au nom de l'IMADS (gratuit, sans cookie).
2. Dans ses réglages, autoriser l'affichage public des compteurs : sans cela, la carte « Visites du site » de l'espace de gestion reste vide.
3. Renseigner `https://<nom>.goatcounter.com/count` dans `content/reglages.json`, champ `mesure_audience`.
4. Mentionner la mesure dans la politique de confidentialité.

Chaque formulaire envoyé est compté comme l'événement `demande-envoyee` : c'est la carte « Demandes reçues ».

## Veille

L'action « Veille du site » vérifie toutes les 6 heures l'accueil, trois pages, les contenus et l'espace de gestion. En cas d'échec, GitHub prévient par e-mail le propriétaire du dépôt.

## Connexion à l'espace de gestion

- **Principe :** connexion par compte GitHub, via un relais d'authentification Cloudflare Worker (`cms-auth`).
- **Réglages du relais :** le Worker a besoin de `GITHUB_CLIENT_ID`, de `GITHUB_CLIENT_SECRET` (secret) et de `ALLOWED_DOMAINS`.
- **Accès d'une personne :** elle doit être collaboratrice du dépôt, avec le droit d'écriture.

## Mise en ligne sur le domaine de l'IMADS

Avant de toucher au nom de domaine, **relever tous les réglages DNS actuels** (enregistrements MX, SPF, DKIM, DMARC, A, CNAME) et les conserver. Les adresses e-mail `@imads-mali.net` en dépendent : il ne faut modifier que l'entrée du site.

1. Dans `site.json`, renseigner `"base": "/"`, `"url": "https://www.imads-mali.net/"` et `"indexer": true`.
2. Ajouter un fichier `CNAME` contenant `www.imads-mali.net`, puis déclarer le domaine dans Settings › Pages et activer HTTPS.
3. Chez le gestionnaire du domaine :
   - un CNAME `www` vers `<compte>.github.io` ;
   - les adresses A de GitHub Pages pour le domaine nu.

   Ne pas toucher aux enregistrements de messagerie.
4. Ajouter le nouveau domaine à `ALLOWED_DOMAINS` dans le Worker `cms-auth`. Si le dépôt change de compte (transfert à l'IMADS), mettre à jour `repo` dans `site.json` et l'application OAuth GitHub ; l'action régénère alors `admin/config.yml`.
5. Dans les mentions légales, retirer la mention « maquette » et compléter les informations de l'institut.
6. Lancer `python3 tools/pages.py`, publier, puis déclarer `sitemap.xml` dans Google Search Console.

## Propriété

Le dépôt, le relais d'authentification et le nom de domaine doivent être au nom de l'IMADS. Le prestataire y garde un accès délégué. La liste des accès est tenue à jour par l'IMADS.

## Calendrier d'entretien

| Fréquence | Action |
| --- | --- |
| Chaque mois | Vérifier la veille, les formulaires (envoi test) et l'agenda |
| Chaque trimestre | Mettre à jour Sveltia CMS (`admin/`, puis `python3 tools/sveltia_local.py` pour ses polices et traductions) et GSAP (`js/`), relancer les tests |
| Chaque année | Revoir les mentions légales, la politique de confidentialité et la liste des accès |
