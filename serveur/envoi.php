<?php
// Reçoit les formulaires du site : prévient l'IMADS et envoie l'accusé de réception au visiteur.
require __DIR__ . '/lib.php';
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origine !== '') {
  if (!in_array($origine, $C['origines'], true)) { http_response_code(403); echo '{"ok":false}'; exit; }
  header('Access-Control-Allow-Origin: ' . $origine);
  header('Vary: Origin');
  header('Access-Control-Allow-Methods: POST, OPTIONS');
  header('Access-Control-Allow-Headers: Accept, Content-Type');
}
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') { http_response_code(204); exit; }
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }
function fin(int $code, bool $ok, string $msg = '') { http_response_code($code); echo json_encode(['ok' => $ok, 'message' => $msg], JSON_UNESCAPED_UNICODE); exit; }

// Piège à robots : champ invisible rempli = envoi ignoré (mais réponse normale)
if (trim($_POST['site_web'] ?? '') !== '') fin(200, true);

// Limite par adresse IP
$ip = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . cle_secrete());
$trop = verrou(function () use ($C, $ip) {
  $f = $C['donnees'] . '/limites.json';
  $d = is_file($f) ? (json_decode(file_get_contents($f), true) ?: []) : [];
  $now = time();
  foreach ($d as $k => $l) { $d[$k] = array_values(array_filter($l, fn($t) => $t > $now - 600)); if (!$d[$k]) unset($d[$k]); }
  $d[$ip][] = $now;
  file_put_contents($f, json_encode($d));
  return count($d[$ip]) > $C['max_par_ip'];
});
if ($trop) fin(429, false, 'Trop de demandes. Réessayez dans quelques minutes.');

$type = preg_replace('/[^a-z-]/', '', $_POST['_form'] ?? '');
$titre_form = propre($_POST['formulaire'] ?? 'Message depuis le site', 120);
$k = fn($n) => propre($_POST['k_' . $n] ?? '');
$v = [
  'nom' => $k('nom'), 'email' => $k('email'), 'telephone' => $k('tel'), 'formation' => $k('formation'),
  'objet' => $k('type') ?: $k('sujet'), 'fonction' => $k('fonction'), 'organisation' => $k('organisation') ?: $k('structure'),
  'participants' => $k('nb'), 'message' => $k('message'), 'secteur' => $k('secteur'), 'themes' => $k('themes'),
  'periode' => $k('periode'), 'echeance' => $k('echeance'), 'competences' => $k('competences'),
  'public' => $k('public'), 'format' => $k('format'), 'mandat' => $k('mandat'),
];
if ($v['email'] !== '' && !filter_var($v['email'], FILTER_VALIDATE_EMAIL)) fin(422, false, 'Adresse e-mail non valide.');
if ($v['email'] === '' && $v['telephone'] === '') fin(422, false, 'Indiquez un e-mail ou un téléphone.');

// --- Abonnement aux actualités ---
if ($type === 'newsletter') {
  if ($v['email'] === '') fin(422, false, 'Adresse e-mail manquante.');
  $nouveau = verrou(function () use ($v) {
    $l = abonnes(); $e = strtolower($v['email']);
    $deja = isset($l[$e]) && $l[$e][2] === 'actif';
    $l[$e] = [$v['email'], date('Y-m-d H:i'), 'actif'];
    enregistrer_abonnes($l);
    return !$deja;
  });
  if ($nouveau) {
    $h = remplir(modele('confirmation-abonnement'), $v, ['lien_desabonnement' => esc(lien_desabonnement($v['email']))]);
    envoyer($v['email'], 'Votre abonnement aux actualités de l’IMADS', $h, null,
      ['List-Unsubscribe: <' . lien_desabonnement($v['email']) . '>']);
    journal('abonnement ' . $v['email']);
  }
  fin(200, true);
}

// --- Notification à l'IMADS : tous les champs reçus ---
$lib = ['nom' => 'Nom', 'formation' => 'Formation', 'objet' => 'Objet', 'fonction' => 'Fonction', 'organisation' => 'Organisation',
  'secteur' => 'Secteur', 'public' => 'Public', 'format' => 'Format', 'themes' => 'Thèmes', 'competences' => 'Compétences',
  'participants' => 'Participants', 'periode' => 'Période', 'echeance' => 'Échéance', 'mandat' => 'Mandat',
  'email' => 'E-mail', 'telephone' => 'Téléphone', 'message' => 'Message'];
$lignes = '';
foreach ($lib as $c => $l) {
  if ($v[$c] === '') continue;
  $val = $c === 'email' ? '<a href="mailto:' . esc($v[$c]) . '" style="color:#1c7118">' . esc($v[$c]) . '</a>' : nl2br(esc($v[$c]), false);
  $lignes .= '<tr><td width="150" valign="top" style="width:150px;padding:10px 12px 10px 0;border-top:1px solid #d6dcd3;font-family:Arial,Helvetica,sans-serif;font-size:13px;color:#4a5a4e">' . esc($l) . '</td><td valign="top" style="padding:10px 0;border-top:1px solid #d6dcd3;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.5;color:#0e2a17">' . $val . '</td></tr>';
}
$tableau = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">' . $lignes . '</table>';
$n = remplir(modele('notification-imads'), $v + ['formulaire' => $titre_form, 'date_reception' => date_fr()], ['tous_les_champs' => $tableau]);
if ($v['email'] === '') $n = preg_replace('#<table role="presentation"[^>]*style="display:inline-table[^"]*"><tr><td[^>]*><a href="mailto:[^"]*"[^>]*>Répondre</a></td></tr></table>#u', '', $n);
if ($v['telephone'] === '') $n = preg_replace('#<table role="presentation"[^>]*style="display:inline-table[^"]*"><tr><td[^>]*><a href="tel:[^"]*"[^>]*>Appeler</a></td></tr></table>#u', '', $n);
if ($v['nom'] === '') $n = preg_replace('#(<h1[^>]*>)\s*a envoyé une demande</h1>#u', '$1Nouvelle demande reçue</h1>', $n);
$ok = envoyer($C['destinataire'], '[Site IMADS] ' . $titre_form . ($v['nom'] ? ' · ' . $v['nom'] : ''), $n, $v['email'] ?: null);
if (!$ok) { journal('ÉCHEC notification ' . $type); fin(500, false, 'L’envoi n’a pas abouti.'); }

// --- Accusé de réception au visiteur ---
$modeles = ['inscription' => ['accuse-inscription', 'Votre demande d’inscription est bien reçue'],
  'contact' => ['accuse-contact', 'Nous avons bien reçu votre message'],
  'sur-mesure' => ['accuse-sur-mesure', 'Votre demande de formation sur mesure est bien reçue'],
  'vivier' => ['accuse-administrateur', 'Votre recherche d’administrateur est bien reçue']];
if ($v['email'] !== '' && isset($modeles[$type])) {
  [$m, $objet] = $modeles[$type];
  $vv = $v; if ($vv['nom'] === '') $vv['nom'] = 'Madame, Monsieur';
  envoyer($v['email'], $objet, remplir(modele($m), $vv));
}
journal('demande ' . $type);
fin(200, true);
