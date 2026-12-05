<?php
// Désabonnement en un clic depuis le lien des e-mails.
require __DIR__ . '/lib.php';
$e = propre($_GET['e'] ?? $_POST['e'] ?? '', 254);
$t = propre($_GET['t'] ?? $_POST['t'] ?? '', 128);
$valide = $e !== '' && hash_equals(hash_hmac('sha256', strtolower($e), cle_secrete()), $t);
if ($valide) {
  verrou(function () use ($e) { $l = abonnes(); $k = strtolower($e); if (isset($l[$k])) { $l[$k][2] = 'desabonne'; $l[$k][1] = date('Y-m-d H:i'); enregistrer_abonnes($l); } });
  journal('desabonnement ' . $e);
}
header('Content-Type: text/html; charset=utf-8');
$site = esc($C['site']);
$titre = $valide ? 'Vous êtes désabonné' : 'Lien non valide';
$texte = $valide ? 'Vous ne recevrez plus les actualités de l’IMADS à l’adresse ' . esc($e) . '. Vous pouvez vous réabonner à tout moment depuis le site.' : 'Ce lien de désabonnement n’est pas reconnu. Écrivez à ' . esc($C['repondre_a']) . ' et nous vous retirerons de la liste.';
echo '<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>' . $titre . ' · IMADS</title></head>'
 . '<body style="margin:0;background:#e9ece5;font-family:Arial,Helvetica,sans-serif;color:#0e2a17"><div style="max-width:560px;margin:48px auto;background:#fff;border-top:4px solid #1c7118;padding:32px">'
 . '<img src="' . $site . 'img/email/logo-imads.png" width="140" alt="IMADS" style="display:block;width:140px;height:auto;margin-bottom:24px">'
 . '<h1 style="font-size:24px;margin:0 0 12px">' . $titre . '</h1><p style="font-size:15px;line-height:1.6;margin:0 0 20px">' . $texte . '</p>'
 . '<a href="' . $site . '" style="display:inline-block;background:#1c7118;color:#fff;text-decoration:none;font-weight:bold;padding:12px 20px">Retour au site</a></div></body></html>';
