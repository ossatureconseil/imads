<?php
// Réglages du programme d'envoi des e-mails du site de l'IMADS.
// À vérifier à l'installation (voir INSTALLATION.md).
return [
  // Adresse qui reçoit les demandes du site
  'destinataire'   => 'rc@imads-mali.net',
  // Adresse d'envoi (à créer dans l'hébergement), et nom affiché
  'expediteur'     => 'ne-pas-repondre@imads-mali.net',
  'nom_expediteur' => 'IMADS',
  // Adresse à laquelle le visiteur répond
  'repondre_a'     => 'rc@imads-mali.net',
  // Sites autorisés à envoyer des formulaires
  'origines'       => ['https://ossatureconseil.github.io', 'https://imads-mali.net', 'https://www.imads-mali.net'],
  // Adresse du site et de son flux d'actualités
  'site'           => 'https://ossatureconseil.github.io/imads/',
  'flux'           => 'https://ossatureconseil.github.io/imads/flux.xml',
  // Adresse web de ce dossier sur l'hébergement de l'IMADS (liens de désabonnement)
  'adresse_dossier'=> 'https://imads-mali.net/site-envoi/',
  // Dossier des données (abonnés, envois). Hors du dossier public si possible.
  'donnees'        => __DIR__ . '/donnees',
  // Alertes : nombre maximum d'e-mails par passage (limite d'envoi de l'hébergement)
  'max_par_passage'=> 60,
  // Anti-abus : nombre maximum d'envois de formulaire par adresse IP sur 10 minutes
  'max_par_ip'     => 5,
];
