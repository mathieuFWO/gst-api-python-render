# Extension 0.4.4 : mise à jour automatique depuis la branche extension-stable du dépôt (manifeste + zip dont l'empreinte SHA-256 est contrôlée).
p='repo/plugin/fwo-gst-comptes/fwo-gst-comptes.php';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:60],s.count(a));s=s.replace(a,b)
rep(" * Version: 0.4.3\n"," * Version: 0.4.4\n * Update URI: https://github.com/mathieuFWO/gst-api-python-render\n")
rep("'v' => '0.4.3'];","'v' => FWO_GST_VERSION];")
rep("const FWO_GST_NS        = 'fwo-gst/v1';","const FWO_GST_VERSION   = '0.4.4';\nconst FWO_GST_NS        = 'fwo-gst/v1';")
s=s.rstrip('\n')+r"""

/* ---------- Mise à jour automatique (0.4.4) ----------
 * Source unique : la branche « extension-stable » du dépôt. Un manifeste y annonce la version, le zip et son empreinte SHA-256.
 * Le zip n'est installé que si son adresse est dans dist/ de cette branche et si son empreinte est celle du manifeste.
 * Pour couper : define('FWO_GST_NO_AUTOUPDATE', true); dans wp-config.php (la mise à jour reste proposée, à installer d'un clic).
 */
const FWO_GST_UPD_URL = 'https://raw.githubusercontent.com/mathieuFWO/gst-api-python-render/extension-stable/fwo-gst-comptes.json';
const FWO_GST_UPD_PFX = 'https://raw.githubusercontent.com/mathieuFWO/gst-api-python-render/extension-stable/dist/';

function fwo_gst_upd_parse($body) {
    if (!is_string($body) || strlen($body) > 4000) { return null; }
    $j = json_decode($body, true);
    if (!is_array($j)) { return null; }
    $v = $j['version'] ?? null; $z = $j['zip'] ?? null; $h = $j['sha256'] ?? null;
    if (!is_string($v) || !preg_match('/^\d{1,3}\.\d{1,3}\.\d{1,3}\z/', $v)) { return null; }
    if (!is_string($h) || !preg_match('/^[a-f0-9]{64}\z/', $h)) { return null; }
    if (!is_string($z) || strpos($z, FWO_GST_UPD_PFX) !== 0 || substr($z, strlen(FWO_GST_UPD_PFX)) !== 'fwo-gst-comptes-' . $v . '.zip') { return null; }
    return ['version' => $v, 'zip' => $z, 'sha256' => $h];
}
function fwo_gst_upd_manifest($fresh = false) {
    $c = get_site_transient('fwo_gst_upd');
    if (!$fresh && is_array($c)) { return empty($c['version']) ? null : $c; }
    $r = wp_remote_get(FWO_GST_UPD_URL, ['timeout' => 8, 'redirection' => 0]);
    $m = (!is_wp_error($r) && 200 === (int) wp_remote_retrieve_response_code($r)) ? fwo_gst_upd_parse(wp_remote_retrieve_body($r)) : null;
    set_site_transient('fwo_gst_upd', $m ?: ['version' => ''], $m ? 6 * HOUR_IN_SECONDS : HOUR_IN_SECONDS);
    return $m;
}
add_filter('update_plugins_github.com', function ($update, $data, $file) {
    if ($file !== plugin_basename(__FILE__)) { return $update; }
    $m = fwo_gst_upd_manifest();
    if (!$m) { return $update; }
    return ['id' => 'https://github.com/mathieuFWO/gst-api-python-render', 'slug' => 'fwo-gst-comptes', 'version' => $m['version'], 'url' => 'https://github.com/mathieuFWO/gst-api-python-render', 'package' => $m['zip']];
}, 10, 3);
add_filter('auto_update_plugin', function ($update, $item) {
    if (!is_object($item) || ($item->plugin ?? '') !== plugin_basename(__FILE__)) { return $update; }
    return !(defined('FWO_GST_NO_AUTOUPDATE') && FWO_GST_NO_AUTOUPDATE);
}, 10, 2);
// Le téléchargement de ce zip passe par ici : empreinte contrôlée avant toute installation.
add_filter('upgrader_pre_download', function ($reply, $package) {
    if (false !== $reply || !is_string($package) || strpos($package, FWO_GST_UPD_PFX) !== 0) { return $reply; }
    $m = fwo_gst_upd_manifest(true);
    if (!$m || $m['zip'] !== $package || !version_compare($m['version'], FWO_GST_VERSION, '>')) { return new WP_Error('fwo_gst_upd', 'Mise à jour refusée : le manifeste ne correspond pas à ce fichier.'); }
    require_once ABSPATH . 'wp-admin/includes/file.php';
    $tmp = download_url($package, 60);
    if (is_wp_error($tmp)) { return $tmp; }
    if (!hash_equals($m['sha256'], (string) hash_file('sha256', $tmp))) { @unlink($tmp); return new WP_Error('fwo_gst_upd', 'Mise à jour refusée : empreinte du fichier différente de celle annoncée.'); }
    return $tmp;
}, 10, 2);
"""
open(p,'w').write(s)
