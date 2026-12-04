<?php
declare(strict_types=1);
const GEA_PRIVATE = __DIR__;
const GEA_GROUPS = ['property'=>'ejendomsservice','green'=>'groen-pleje','paving'=>'anlaeg-brolaegning','shared'=>'faelles'];
function gea_config(): array {
    static $config = null;
    if ($config === null) {
        $config = require GEA_PRIVATE . '/config.example.php';
        if (is_file(GEA_PRIVATE . '/config.php')) {
            $config = array_replace_recursive($config, require GEA_PRIVATE . '/config.php');
        }
    }
    return $config;
}
function gea_session(): void {
    if (session_status() === PHP_SESSION_ACTIVE) return;
    ini_set('session.use_strict_mode', '1');
    ini_set('session.use_only_cookies', '1');
    session_name('gea_contact');
    session_set_cookie_params(['lifetime'=>0,'path'=>'/','secure'=>!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off','httponly'=>true,'samesite'=>'Strict']);
    session_start();
    $_SESSION['csrf'] ??= bin2hex(random_bytes(32));
}
function gea_image_info(string $group, string $name): ?array {
    if (!isset(GEA_GROUPS[$group]) || $name === '' || $name[0] === '.' || basename($name) !== $name || str_contains($name, '\\') || str_contains($name, "\0")) return null;
    $allowed = ['jpg'=>IMAGETYPE_JPEG,'jpeg'=>IMAGETYPE_JPEG,'png'=>IMAGETYPE_PNG,'webp'=>IMAGETYPE_WEBP];
    $extension = strtolower(pathinfo($name, PATHINFO_EXTENSION));
    if (!isset($allowed[$extension])) return null;
    $root = realpath(GEA_PRIVATE . '/gallery');
    $dir = GEA_PRIVATE . '/gallery/' . GEA_GROUPS[$group];
    $path = $dir . '/' . $name;
    if ($root === false || is_link($dir) || realpath($dir) !== $root . '/' . GEA_GROUPS[$group] || is_link($path) || !is_file($path) || !is_readable($path)) return null;
    $size = @filesize($path);
    if ($size === false || $size < 1 || $size > 25 * 1024 * 1024) return null;
    $info = @getimagesize($path);
    if (!$info || $info[2] !== $allowed[$extension] || $info[0] < 1 || $info[1] < 1 || $info[0] * $info[1] > 30_000_000) return null;
    $hash = @hash_file('sha256', $path);
    if (!$hash) return null;
    return ['path'=>$path,'hash'=>$hash,'mime'=>$info['mime'],'width'=>$info[0],'height'=>$info[1],'type'=>$info[2]];
}
function gea_gallery(): array {
    $data = []; $unique = [];
    foreach (GEA_GROUPS as $group => $folder) {
        $data[$group] = [];
        $names = @scandir(GEA_PRIVATE . '/gallery/' . $folder) ?: [];
        usort($names, fn($a,$b) => strcasecmp($a,$b) ?: strcmp($a,$b));
        foreach ($names as $name) {
            $info = gea_image_info($group, $name);
            if (!$info) continue;
            $url = 'gallery-image.php?' . http_build_query(['g'=>$group,'f'=>$name,'v'=>$info['hash']], '', '&', PHP_QUERY_RFC3986);
            $data[$group][] = $url;
            $unique[$info['hash']] ??= $url;
        }
    }
    unset($data['shared']);
    $data['all'] = array_values($unique);
    return $data;
}
function gea_render(string $page): void {
    if (!in_array($page, ['index','om-gea','privatliv','ejendomsservice','groen-pleje','anlaeg-og-brolaegning'], true)) { http_response_code(404); return; }
    gea_session();
    $token = $_SESSION['csrf'];
    session_write_close();
    $config = gea_config();
    header('Content-Type: text/html; charset=UTF-8');
    header('Cache-Control: no-store');
    header('X-Content-Type-Options: nosniff');
    if (!$config['indexing']) header('X-Robots-Tag: noindex, nofollow');
    $html = file_get_contents(GEA_PRIVATE . '/templates/' . $page . '.html');
    if ($html === false) { http_response_code(500); return; }
    $replace = [
        '%%GEA_CSRF%%' => htmlspecialchars($token, ENT_QUOTES, 'UTF-8'),
        '%%GEA_ROBOTS%%' => $config['indexing'] ? 'index, follow' : 'noindex, nofollow',
        '%%GEA_STAGE%%' => $config['indexing'] ? '' : ' · Klargøring',
    ];
    $serviceGroups = ['ejendomsservice'=>['property',"Billeder fra GEA's ejendomsservice"],'groen-pleje'=>['green',"Billeder fra GEA's grønne arbejde"],'anlaeg-og-brolaegning'=>['paving',"Billeder fra GEA's anlægsarbejde"]];
    if ($page === 'index' || isset($serviceGroups[$page])) {
        $gallery = gea_gallery();
        $replace['%%GEA_GALLERY%%'] = json_encode($gallery, JSON_HEX_TAG|JSON_HEX_AMP|JSON_HEX_APOS|JSON_HEX_QUOT|JSON_INVALID_UTF8_SUBSTITUTE|JSON_THROW_ON_ERROR);
        if (isset($serviceGroups[$page])) {
            [$group,$label] = $serviceGroups[$page];
            $thumbs = '';
            $safeLabel = htmlspecialchars($label, ENT_QUOTES, 'UTF-8');
            foreach ($gallery[$group] as $i=>$url) {
                $src = htmlspecialchars($url . '&s=thumb', ENT_QUOTES, 'UTF-8');
                $n = $i + 1;
                $thumbs .= '<button type="button" class="service-thumb" data-gallery="'.$group.'" data-gallery-index="'.$i.'" aria-label="Åbn '.$safeLabel.' – billede '.$n.'" aria-haspopup="dialog"><img src="'.$src.'" alt="'.$safeLabel.' – billede '.$n.'" loading="lazy" decoding="async" width="480" height="360"></button>';
            }
            $replace['%%GEA_SERVICE_THUMBS%%'] = $thumbs ?: '<p>Der er endnu ingen billeder i dette galleri.</p>';
        }
        foreach (['property','green','paving'] as $group) {
            $count = count($gallery[$group]);
            $replace['%%GEA_COUNT_'.$group.'%%'] = $count . ($count === 1 ? ' billede' : ' billeder');
        }
    }
    if ($config['indexing']) {
        $html = str_replace(['%%GEA_SEO_START%%','%%GEA_SEO_END%%'], '', $html);
    } else {
        $html = preg_replace('/%%GEA_SEO_START%%.*?%%GEA_SEO_END%%/s', '', $html);
    }
    echo strtr($html, $replace);
}
