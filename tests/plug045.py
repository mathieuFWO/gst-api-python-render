# Extension 0.4.5 : dispersions par client enregistrées dans le compte (routes GET et PUT /cv), nettoyées côté serveur.
p='repo/plugin/fwo-gst-comptes/fwo-gst-comptes.php';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:60],s.count(a));s=s.replace(a,b)
rep(" * Version: 0.4.4\n"," * Version: 0.4.5\n")
rep("const FWO_GST_VERSION   = '0.4.4';","const FWO_GST_VERSION   = '0.4.5';")
rep("""function fwo_gst_num($v, $d) {""","""/** 0.4.5 : dispersions par client. 40 clients au plus, 40 colonnes par client, valeurs entre 0,05 et 50, textes seuls. */
function fwo_gst_cv_clean($in) {
    $out = []; $in = (is_array($in) && is_array($in['sites'] ?? null)) ? $in['sites'] : [];
    foreach ($in as $sn => $cols) {
        $name = mb_substr(trim(sanitize_text_field((string) $sn)), 0, 80);
        if (count($out) >= 40 || !is_array($cols) || isset($out[$name])) { continue; }
        $c = [];
        foreach ($cols as $k => $x) {
            $key = mb_substr(trim(sanitize_text_field((string) $k)), 0, 160); $v = is_array($x) ? fwo_gst_num($x['v'] ?? null, 0) : 0;
            if (count($c) >= 40 || $key === '' || $v < 0.05 || $v > 50) { continue; }
            $d = is_string($x['d'] ?? null) && preg_match('/^\\d{4}-\\d{2}-\\d{2}\\z/', $x['d']) ? $x['d'] : '';
            $c[$key] = ['v' => round($v, 3), 't' => mb_substr(sanitize_text_field((string) ($x['t'] ?? '')), 0, 80), 'd' => $d];
        }
        if ($c) { $out[$name] = $c; }
    }
    return $out;
}
function fwo_gst_num($v, $d) {""")
rep("""    // Demande d'un lien de connexion. Réponse identique que le compte existe ou non.""","""    // 0.4.5 : dispersions par client du compte connecté.
    register_rest_route(FWO_GST_NS, '/cv', [
        ['methods' => 'GET', 'permission_callback' => 'fwo_gst_auth', 'callback' => function () {
            $j = json_decode((string) get_user_meta(get_current_user_id(), 'fwo_gst_cv', true), true);
            return ['sites' => (object) fwo_gst_cv_clean(['sites' => is_array($j) ? $j : []])];
        }],
        ['methods' => 'PUT', 'permission_callback' => 'fwo_gst_auth', 'callback' => function (WP_REST_Request $r) {
            $c = fwo_gst_cv_clean(['sites' => $r->get_param('sites')]); $json = wp_json_encode($c);
            if (!is_string($json) || strlen($json) > 60000) { return new WP_Error('fwo_gst_cv', 'Trop de dispersions enregistrées.', ['status' => 413]); }
            update_user_meta(get_current_user_id(), 'fwo_gst_cv', wp_slash($json));
            return ['sites' => (object) $c];
        }],
    ]);

    // Demande d'un lien de connexion. Réponse identique que le compte existe ou non.""")
open(p,'w').write(s)
p='repo/plugin/fwo-gst-comptes/uninstall.php';s=open(p).read()
a="delete_site_transient('fwo_gst_upd');";assert s.count(a)==1
s=s.replace(a,a+"\ndelete_metadata('user', 0, 'fwo_gst_cv', '', true);");open(p,'w').write(s)
