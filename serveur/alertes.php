<?php
// Envoie l'alerte « Nouvelle actualité » aux abonnés. À lancer par une tâche planifiée (toutes les 15 minutes).
// Ligne de commande : php alertes.php    (ou par l'adresse web : alertes.php?cle=<contenu de donnees/cle.txt>)
require __DIR__ . '/lib.php';
if (PHP_SAPI !== 'cli') {
  if (!hash_equals(cle_secrete(), (string)($_GET['cle'] ?? ''))) { http_response_code(403); exit('Accès refusé'); }
  header('Content-Type: text/plain; charset=utf-8');
}
$fe = $C['donnees'] . '/alertes-envoyees.txt';
$fq = $C['donnees'] . '/file-attente.json';
verrou(function () use ($C, $fe, $fq) {
  $xml = @file_get_contents($C['flux'], false, stream_context_create(['http' => ['timeout' => 20]]));
  if (!$xml) { journal('flux indisponible'); echo "Flux indisponible\n"; return; }
  libxml_use_internal_errors(true);
  $rss = simplexml_load_string($xml);
  if (!$rss) { journal('flux illisible'); echo "Flux illisible\n"; return; }
  $items = [];
  foreach ($rss->channel->item as $it) {
    $ns = $it->children('https://ossatureconseil.github.io/imads/');
    $img = ''; if (isset($it->enclosure)) { $img = (string)$it->enclosure['url']; }
    $items[] = ['guid' => (string)$it->guid, 'titre' => (string)$it->title, 'lien' => (string)$it->link, 'resume' => (string)$it->description,
      'categorie' => (string)$it->category, 'date' => (string)($ns->date ?? ''), 'image' => $img];
  }
  $deja = is_file($fe) ? array_filter(array_map('trim', file($fe))) : null;
  if ($deja === null) {  // première mise en route : rien n'est envoyé pour les actualités déjà en ligne
    file_put_contents($fe, implode("\n", array_column($items, 'guid')) . "\n");
    journal('mise en route des alertes : ' . count($items) . ' actualités existantes ignorées');
    echo "Mise en route : aucune alerte envoyée pour les actualités déjà publiées.\n"; return;
  }
  $q = is_file($fq) ? (json_decode(file_get_contents($fq), true) ?: []) : [];
  foreach (array_reverse($items) as $it) {
    if (in_array($it['guid'], $deja, true)) continue;
    $dest = [];
    foreach (abonnes() as $r) { if ($r[2] === 'actif') $dest[] = $r[0]; }
    $q[] = ['item' => $it, 'reste' => $dest];
    file_put_contents($fe, $it['guid'] . "\n", FILE_APPEND); $deja[] = $it['guid'];
    journal('nouvelle actualité en file : ' . $it['titre'] . ' (' . count($dest) . ' abonnés)');
  }
  $budget = (int)$C['max_par_passage']; $envoyes = 0;
  foreach ($q as $i => &$job) {
    while ($job['reste'] && $budget > 0) {
      $a = array_shift($job['reste']);
      $lien = lien_desabonnement($a);
      $h = remplir(modele('alerte-actualite'), $job['item'], ['lien_desabonnement' => esc($lien), 'lien' => esc($job['item']['lien']), 'image' => esc($job['item']['image'])]);
      if (envoyer($a, 'Nouvelle actualité : ' . $job['item']['titre'], $h, null, ['List-Unsubscribe: <' . $lien . '>', 'List-Unsubscribe-Post: List-Unsubscribe=One-Click'])) { $envoyes++; }
      $budget--;
    }
  }
  unset($job);
  $q = array_values(array_filter($q, fn($j) => !empty($j['reste'])));
  file_put_contents($fq, json_encode($q, JSON_UNESCAPED_UNICODE));
  if ($envoyes) journal("alertes envoyées : $envoyes");
  echo "Alertes envoyées : $envoyes ; en attente : " . array_sum(array_map(fn($j) => count($j['reste']), $q)) . "\n";
});
