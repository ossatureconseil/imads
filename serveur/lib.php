<?php
// Fonctions communes du programme d'envoi de l'IMADS.
date_default_timezone_set('Africa/Bamako');
$C = require __DIR__ . '/config.php';
if (!is_dir($C['donnees'])) { @mkdir($C['donnees'], 0700, true); }

function cle_secrete(): string {
  global $C;
  $f = $C['donnees'] . '/cle.txt';
  if (!is_file($f)) { file_put_contents($f, bin2hex(random_bytes(32))); @chmod($f, 0600); }
  return trim(file_get_contents($f));
}
function propre(string $s, int $max = 5000): string {
  $s = str_replace("\0", '', $s);
  $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? '';
  return mb_substr(trim($s), 0, $max);
}
function entete(string $s): string { return trim(preg_replace('/[\r\n]+/', ' ', $s)); }
function esc(string $s): string { return htmlspecialchars($s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }

function modele(string $nom): string {
  $f = __DIR__ . '/modeles/' . basename($nom) . '.html';
  if (!is_file($f)) { throw new RuntimeException("Modèle introuvable : $nom"); }
  return file_get_contents($f);
}
// Remplit un modèle ; les lignes du récapitulatif sans valeur sont retirées.
function remplir(string $html, array $v, array $brut = []): string {
  $html = preg_replace_callback('#<tr><td class="lab"[^>]*>[^<]*</td><td class="val"[^>]*>\{\{(\w+)\}\}</td></tr>#u',
    function ($m) use ($v) { return (isset($v[$m[1]]) && $v[$m[1]] !== '') ? $m[0] : ''; }, $html);
  return preg_replace_callback('/\{\{(\w+)\}\}/', function ($m) use ($v, $brut) {
    $k = $m[1];
    if (array_key_exists($k, $brut)) return $brut[$k];
    return isset($v[$k]) ? nl2br(esc($v[$k]), false) : '';
  }, $html);
}
function texte_seul(string $html): string {
  $t = preg_replace('#<(style|head)[^>]*>.*?</\1>#is', '', $html);
  $t = preg_replace('#<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>#is', '$2 ($1)', $t);
  $t = preg_replace('#<(br|/p|/tr|/h1|/h2|/div)[^>]*>#i', "\n", $t);
  $t = html_entity_decode(strip_tags($t), ENT_QUOTES, 'UTF-8');
  return trim(preg_replace("/\n\s*\n\s*\n+/", "\n\n", preg_replace('/[ \t]+/', ' ', $t)));
}
function envoyer(string $a, string $objet, string $html, ?string $repondre = null, array $extra = []): bool {
  global $C;
  $a = entete($a);
  if (!filter_var($a, FILTER_VALIDATE_EMAIL)) return false;
  $sep = 'imads-' . bin2hex(random_bytes(8));
  $h = [
    'From: ' . mb_encode_mimeheader($C['nom_expediteur'], 'UTF-8') . ' <' . $C['expediteur'] . '>',
    'Reply-To: ' . entete($repondre && filter_var($repondre, FILTER_VALIDATE_EMAIL) ? $repondre : $C['repondre_a']),
    'MIME-Version: 1.0',
    'Content-Type: multipart/alternative; boundary="' . $sep . '"',
  ];
  foreach ($extra as $x) { $h[] = entete($x); }
  $corps = "--$sep\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
    . chunk_split(base64_encode(texte_seul($html)))
    . "--$sep\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n"
    . chunk_split(base64_encode($html)) . "--$sep--\r\n";
  return mail($a, mb_encode_mimeheader(entete($objet), 'UTF-8'), $corps, implode("\r\n", $h), '-f' . $C['expediteur']);
}
function lien_desabonnement(string $email): string {
  global $C;
  return rtrim($C['adresse_dossier'], '/') . '/desabonnement.php?e=' . rawurlencode($email) . '&t=' . hash_hmac('sha256', strtolower($email), cle_secrete());
}
// Liste des abonnés : un fichier CSV (adresse, date, état)
function abonnes(): array {
  global $C;
  $f = $C['donnees'] . '/abonnes.csv'; $l = [];
  if (is_file($f) && ($h = fopen($f, 'r'))) { while (($r = fgetcsv($h, 0, ',', '"', '')) !== false) { if (count($r) >= 3) $l[strtolower($r[0])] = $r; } fclose($h); }
  return $l;
}
function enregistrer_abonnes(array $l): void {
  global $C;
  $f = $C['donnees'] . '/abonnes.csv'; $tmp = $f . '.tmp';
  $h = fopen($tmp, 'w'); foreach ($l as $r) { fputcsv($h, $r, ',', '"', ''); } fclose($h); rename($tmp, $f);
}
function verrou(callable $fn) {
  global $C;
  $h = fopen($C['donnees'] . '/verrou', 'c'); flock($h, LOCK_EX);
  try { return $fn(); } finally { flock($h, LOCK_UN); fclose($h); }
}
function date_fr(?int $t = null): string {
  $t = $t ?? time();
  $m = ['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'];
  return (int)date('j', $t) . ' ' . $m[(int)date('n', $t) - 1] . ' ' . date('Y', $t) . ' à ' . date('G', $t) . ' h ' . date('i', $t);
}
function journal(string $msg): void {
  global $C;
  @file_put_contents($C['donnees'] . '/journal.txt', date('Y-m-d H:i:s') . ' ' . $msg . "\n", FILE_APPEND);
}
