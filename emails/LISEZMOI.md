# E-mails des formulaires et des abonnés

Modèles prêts à coller dans le service d'envoi choisi par l'IMADS. Ils sont régénérés automatiquement (coordonnées à jour) par `tools/emails.py`.
Maquettes commentées : canevas « IMADS · E-mails des formulaires ».

## Quel modèle pour quel formulaire

| Formulaire du site | Le visiteur reçoit | L'IMADS reçoit |
|---|---|---|
| Inscription | `accuse-inscription.html` | `notification-imads.html` |
| Contact | `accuse-contact.html` | `notification-imads.html` |
| Formation sur mesure | `accuse-sur-mesure.html` | `notification-imads.html` |
| Trouver un administrateur | `accuse-administrateur.html` | `notification-imads.html` |
| Abonnement aux actualités | `confirmation-abonnement.html` | (la liste des abonnés) |
| Demande de rappel | rien (pas d'adresse e-mail demandée) | `notification-imads.html` |
| Nouvelle actualité publiée | `alerte-actualite.html` (tous les abonnés) | |

## Champs à remplacer

Écrits `{{nom}}` dans les modèles ; à adapter à la syntaxe du service (par exemple `{{ params.nom }}`).

- Formulaires : `nom`, `email`, `telephone`, `formation`, `objet`, `fonction`, `organisation`, `participants`, `message`, `secteur`, `themes`, `periode`, `echeance`, `competences`.
- Notification IMADS : `formulaire` (nom de la demande), `date_reception`, `tous_les_champs` (tableau fourni par le service).
- Alerte actualité : `titre`, `resume`, `categorie`, `date`, `lien`, `image`, `lien_desabonnement`.

Le site envoie aussi `email`, `_replyto` et `replyto` : le service répond donc au visiteur, et l'IMADS peut répondre d'un clic.

## Alertes automatiques aux abonnés

Le site publie le flux des actualités : `flux.xml` (titre, résumé, catégorie, date en toutes lettres, lien, image JPEG). Un outil de lettre d'information qui sait « envoyer un e-mail à chaque nouvel article d'un flux RSS » envoie alors `alerte-actualite.html` tout seul, le jour de la publication. Une actualité datée dans le futur entre dans le flux le jour J (passage chaque nuit).

## À faire par l'IMADS (comptes à son nom)

1. Choisir le service de formulaires (avec accusé de réception automatique) et l'outil de lettre d'information (avec envoi depuis un flux RSS).
2. Ossature branche ensuite : adresse du service dans `content/reglages.json` (`formulaire_adresse`), modèles collés, flux relié, liste des abonnés.
3. Envoyer un test de chaque formulaire et vérifier la réception sur Gmail, Outlook et téléphone.
