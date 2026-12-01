# Extension 0.4.3 : garde les indicateurs descriptifs (totaux ramenés au visiteur, sans test) et leurs valeurs.
p='repo/plugin/fwo-gst-comptes/fwo-gst-comptes.php';s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:60],s.count(a));s=s.replace(a,b)
rep(" * Version: 0.4.2"," * Version: 0.4.3")
rep("'v' => '0.4.2'];","'v' => '0.4.3'];")
rep("""    $arm = function ($x) use ($ids) {""","""    // 0.4.3 : indicateurs descriptifs (15 au plus, identifiant, colonne d'origine et nom en texte seul) ; leurs valeurs sont rangées avec celles des métriques.
    $descr = [];
    foreach (array_slice(is_array($s['descr'] ?? null) ? $s['descr'] : [], 0, 15) as $m) {
        if (!is_array($m) || !is_string($m['id'] ?? null) || !preg_match('/^[A-Za-z0-9_-]{1,40}\\z/', $m['id']) || isset($ids[$m['id']])) { continue; }
        $ids[$m['id']] = true;
        $descr[] = ['id' => $m['id'], 'src' => mb_substr(sanitize_text_field((string) ($m['src'] ?? '')), 0, 160), 'name' => mb_substr(sanitize_text_field((string) ($m['name'] ?? '')), 0, 120)];
    }
    $arm = function ($x) use ($ids) {""")
rep("""'weeks' => $weeks] + ($map ? ['map' => $map] : []);""","""'weeks' => $weeks] + ($map ? ['map' => $map] : []) + ($descr ? ['descr' => $descr] : []);""")
open(p,'w').write(s)
