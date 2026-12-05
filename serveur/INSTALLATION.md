# Installer l'envoi des e-mails sur l'hébergement de l'IMADS

Sans frais : le programme utilise l'hébergement et la messagerie que l'IMADS possède déjà (imads-mali.net).

## Ce que fait ce dossier

| Fichier | Rôle |
|---|---|
| `envoi.php` | Reçoit les formulaires du site, prévient rc@imads-mali.net et envoie l'accusé de réception au visiteur. Inscrit les abonnés et leur envoie la confirmation. |
| `alertes.php` | Envoie l'alerte « Nouvelle actualité » aux abonnés. Lancé automatiquement toutes les 15 minutes. |
| `desabonnement.php` | Désabonnement en un clic depuis chaque e-mail. |
| `modeles/` | Les modèles des e-mails (copiés depuis `emails/`). |
| `config.php` | Les réglages (adresses, sites autorisés). |
| `donnees/` | Liste des abonnés et suivi des envois. Protégé, jamais lisible depuis le web. |

## Installation (environ 20 minutes, dans l'espace d'hébergement, souvent cPanel)

La personne qui gère l'hébergement se connecte elle-même. Aucun mot de passe n'est à transmettre.

1. **Créer l'adresse d'envoi** : rubrique « Comptes de messagerie », créer `ne-pas-repondre@imads-mali.net`. Les réponses des visiteurs iront à `rc@imads-mali.net`.
2. **Vérifier l'authentification du domaine** : rubrique « Délivrabilité des e-mails » (Email Deliverability). SPF et DKIM doivent être « valides » ; utiliser le bouton de réparation proposé si besoin. Sans cela, les e-mails risquent d'arriver en courrier indésirable.
3. **Déposer le dossier** : « Gestionnaire de fichiers », dans `public_html`, créer le dossier `site-envoi` et y envoyer le contenu de ce dossier (le plus simple : un fichier zip puis « Extraire »).
4. **Vérifier `config.php`** : adresse d'envoi, `adresse_dossier` (`https://imads-mali.net/site-envoi/`), et, au lancement sur le domaine, l'adresse du site et du flux.
5. **Programmer les alertes** : rubrique « Tâches cron », toutes les 15 minutes :
   `php /home/<compte>/public_html/site-envoi/alertes.php`
   Le premier passage ne renvoie pas les actualités déjà publiées : seules les nouvelles partent.
6. **Brancher le site** : dans `content/reglages.json` (sur GitHub), renseigner
   `"formulaire_adresse": "https://imads-mali.net/site-envoi/envoi.php"`.
7. **Tester** chaque formulaire et un abonnement, puis vérifier la réception (Gmail, Outlook, téléphone).

## Limites et réglages

- **Limite d'envoi de l'hébergement** : `max_par_passage` (60 par défaut) étale les alertes sur plusieurs passages si la liste d'abonnés grandit. Demander à l'hébergeur sa limite horaire et l'ajuster.
- **Anti-abus** : champ piège invisible, 5 envois au plus par adresse IP sur 10 minutes, seuls les sites listés dans `origines` peuvent envoyer.
- **Données** : seules les adresses des abonnés sont conservées (`donnees/abonnes.csv`), à des fins d'envoi des actualités. Les demandes elles-mêmes ne sont pas stockées : elles arrivent par e-mail.
- **Suivi** : `donnees/journal.txt` garde la trace des envois (sans le contenu des demandes).
- **Sans ce dossier** (avant installation) : le site continue de fonctionner, le visiteur envoie sa demande depuis sa propre messagerie.
