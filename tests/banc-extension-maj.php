<?php
// Banc de la mise à jour automatique de l'extension (0.4.4) : WordPress simulé, réseau simulé. Lancer : php banc-extension-maj.php <dossier avec wp-admin/includes/file.php>
define('ABSPATH', rtrim($argv[1], '/') . '/'); define('HOUR_IN_SECONDS', 3600);
$F = []; $T = []; $NET = []; $CALLS = 0; $res = []; $fails = 0;
class WP_Error { public $c; public $m; function __construct($c = '', $m = '') { $this->c = $c; $this->m = $m; } }
function add_filter($h, $f, $p = 10, $n = 1) { global $F; $F[$h][] = $f; } function add_action($h, $f, $p = 10, $n = 1) {}
function register_activation_hook($f, $c) {} function apply_filters($h, $v) { return $v; }
function plugin_basename($f) { return 'fwo-gst-comptes/fwo-gst-comptes.php'; } function is_wp_error($x) { return $x instanceof WP_Error; }
function get_site_transient($k) { global $T; return $T[$k] ?? false; } function set_site_transient($k, $v, $e = 0) { global $T; $T[$k] = $v; $T[$k . ':ttl'] = $e; }
function wp_remote_get($u, $a = []) { global $NET, $CALLS; $CALLS++; return $NET[$u] ?? new WP_Error('x'); }
function wp_remote_retrieve_response_code($r) { return $r['code']; } function wp_remote_retrieve_body($r) { return $r['body']; }
function download_url($u, $t = 300) { global $NET; if (!isset($NET[$u])) { return new WP_Error('dl'); } $f = tempnam(sys_get_temp_dir(), 'z'); file_put_contents($f, $NET[$u]['body']); return $f; }
function ok($n, $c, $i = null) { global $res, $fails; $res[] = ($c ? '✅ ' : '❌ ') . $n . ($i !== null ? ' — ' . json_encode($i) : ''); if (!$c) { $fails++; } }
require __DIR__ . '/../plugin/fwo-gst-comptes/fwo-gst-comptes.php';
$B = 'fwo-gst-comptes/fwo-gst-comptes.php'; $cur = FWO_GST_VERSION; $next = '9.9.9';
function sanitize_text_field($s) { return trim(strip_tags((string) $s)); }
$zip = "contenu du zip"; $zu = FWO_GST_UPD_PFX . "fwo-gst-comptes-$next.zip";
$man = function ($o = []) use ($next, $zu, $zip) { return ['code' => 200, 'body' => json_encode($o + ['version' => $next, 'zip' => $zu, 'sha256' => hash('sha256', $zip)])]; };
$upd = function ($file = null) use (&$F, $B) { return $F['update_plugins_github.com'][0](false, [], $file ?? $B); };
$dl = function ($pkg) use (&$F) { return $F['upgrader_pre_download'][0](false, $pkg); };
$reset = function () { global $T, $NET, $CALLS; $T = []; $NET = []; $CALLS = 0; };
ok('en-tête : version ' . $cur . ' et Update URI sur github.com', (bool) preg_match('/^ \* Version: ' . preg_quote($cur) . '$/m', file_get_contents(__DIR__ . '/../plugin/fwo-gst-comptes/fwo-gst-comptes.php')) && (bool) preg_match('#^ \* Update URI: https://github\.com/#m', file_get_contents(__DIR__ . '/../plugin/fwo-gst-comptes/fwo-gst-comptes.php')));
// manifeste valide
$reset(); $NET[FWO_GST_UPD_URL] = $man(); $u = $upd();
ok('manifeste valide : la version et le zip sont annoncés à WordPress', is_array($u) && $u['version'] === $next && $u['package'] === $zu && $u['slug'] === 'fwo-gst-comptes', $u);
$upd(); $upd(); ok('le manifeste est gardé 6 h : un seul appel réseau pour trois vérifications', $CALLS === 1 && $T['fwo_gst_upd:ttl'] === 21600, $CALLS);
ok('une autre extension n\'est pas concernée', $upd('autre/autre.php') === false);
// réseau en panne, 404
$reset(); ok('réseau en panne : rien n\'est annoncé, nouvel essai dans 1 h', $upd() === false && $T['fwo_gst_upd:ttl'] === 3600);
$reset(); $NET[FWO_GST_UPD_URL] = ['code' => 404, 'body' => $man()['body']]; ok('réponse 404 : rien n\'est annoncé', $upd() === false);
// manifestes refusés
foreach ([
  'zip hors du dépôt' => ['zip' => 'https://exemple.com/fwo-gst-comptes-9.9.9.zip'],
  'zip d\'une autre branche' => ['zip' => str_replace('extension-stable', 'main', $zu)],
  'zip avec remontée de dossier' => ['zip' => FWO_GST_UPD_PFX . '../fwo-gst-comptes-9.9.9.zip'],
  'nom de zip sans rapport avec la version' => ['zip' => FWO_GST_UPD_PFX . 'fwo-gst-comptes-1.0.0.zip'],
  'zip en http' => ['zip' => str_replace('https://', 'http://', $zu)],
  'empreinte trop courte' => ['sha256' => 'abc'], 'empreinte en majuscules' => ['sha256' => strtoupper(hash('sha256', $zip))],
  'version non numérique' => ['version' => '9.9.9-beta'], 'version tableau' => ['version' => [1]], 'zip absent' => ['zip' => null],
] as $n => $o) { $reset(); $NET[FWO_GST_UPD_URL] = $man($o); ok('manifeste refusé : ' . $n, $upd() === false); }
$reset(); $NET[FWO_GST_UPD_URL] = ['code' => 200, 'body' => 'pas du json']; ok('manifeste refusé : pas du JSON', $upd() === false);
$reset(); $NET[FWO_GST_UPD_URL] = ['code' => 200, 'body' => json_encode(['version' => $next, 'zip' => $zu, 'sha256' => hash('sha256', $zip), 'x' => str_repeat('a', 5000)])]; ok('manifeste refusé : trop gros', $upd() === false);
// téléchargement
$reset(); $NET[FWO_GST_UPD_URL] = $man(); $NET[$zu] = ['body' => $zip]; $r = $dl($zu);
ok('zip conforme : accepté, fichier remis à WordPress', is_string($r) && file_get_contents($r) === $zip); if (is_string($r)) { unlink($r); }
$reset(); $NET[FWO_GST_UPD_URL] = $man(); $NET[$zu] = ['body' => $zip . ' modifié']; $r = $dl($zu);
ok('zip modifié : refusé (empreinte différente)', is_wp_error($r) && strpos($r->m, 'empreinte') !== false, is_wp_error($r) ? $r->m : $r);
$reset(); $T['fwo_gst_upd'] = ['version' => $next, 'zip' => $zu, 'sha256' => hash('sha256', $zip)]; $NET[FWO_GST_UPD_URL] = $man(['sha256' => hash('sha256', 'autre')]); $NET[$zu] = ['body' => $zip]; $r = $dl($zu);
ok('le manifeste est relu au moment d\'installer (la copie gardée ne suffit pas)', is_wp_error($r) && $CALLS === 1);
$reset(); $NET[$zu] = ['body' => $zip]; ok('manifeste injoignable au moment d\'installer : refusé', is_wp_error($dl($zu)));
$old = FWO_GST_UPD_PFX . "fwo-gst-comptes-0.0.1.zip"; $reset(); $NET[FWO_GST_UPD_URL] = $man(['version' => '0.0.1', 'zip' => $old]); $NET[$old] = ['body' => $zip];
ok('retour à une version plus ancienne : refusé', is_wp_error($dl($old)));
$same = FWO_GST_UPD_PFX . "fwo-gst-comptes-$cur.zip"; $reset(); $NET[FWO_GST_UPD_URL] = $man(['version' => $cur, 'zip' => $same]); $NET[$same] = ['body' => $zip];
ok('même version : refusé', is_wp_error($dl($same)));
$reset(); ok('le téléchargement des autres extensions n\'est pas touché', $dl('https://downloads.wordpress.org/plugin/x.zip') === false && $CALLS === 0);
// installation automatique
$au = $F['auto_update_plugin'][0];
ok('installation automatique activée pour cette extension seulement', $au(null, (object) ['plugin' => $B]) === true && $au(null, (object) ['plugin' => 'autre/autre.php']) === null && $au(false, (object) ['plugin' => 'autre/autre.php']) === false && $au(null, null) === null);
// 0.4.5 : nettoyage des dispersions par client
$cv = fwo_gst_cv_clean(['sites' => ['Client A' => ['pages vues' => ['v' => 1.0504, 't' => 'Test <b>x</b>', 'd' => '2026-12-02'], 'trop' => ['v' => 500], 'bas' => ['v' => 0.01], '' => ['v' => 2], 'texte' => ['v' => 'abc'], 'date' => ['v' => '2,5', 'd' => 'hier'], 'ok' => ['v' => '2.5', 'd' => 'hier']], '<script>x</script>' => ['c' => ['v' => 3]], 'vide' => [], 'pasliste' => 'x']]);
ok('dispersions : valeurs hors bornes, clés vides et textes non numériques écartés ; arrondi à 3 décimales ; balises retirées ; date invalide vidée', array_keys($cv) === ['Client A', 'x'] && array_keys($cv['Client A']) === ['pages vues', 'ok'] && $cv['Client A']['pages vues'] === ['v' => 1.05, 't' => 'Test x', 'd' => '2026-12-02'] && $cv['Client A']['ok'] === ['v' => 2.5, 't' => '', 'd' => ''], $cv);
$many = []; for ($i = 0; $i < 60; $i++) { $cols = []; for ($k = 0; $k < 60; $k++) { $cols['c' . $k] = ['v' => 1]; } $many['s' . $i] = $cols; }
$cm = fwo_gst_cv_clean(['sites' => $many]); ok('dispersions : 40 clients et 40 colonnes par client au plus', count($cm) === 40 && count($cm['s0']) === 40);
ok('dispersions : entrée absente ou mal formée donne une liste vide', fwo_gst_cv_clean(null) === [] && fwo_gst_cv_clean(['sites' => 'x']) === []);
echo implode("\n", $res) . "\n" . ($fails ? "❌ $fails échec(s) sur " . count($res) : '✅ ' . count($res) . '/' . count($res)) . "\n"; exit($fails ? 1 : 0);
