<?php
declare(strict_types=1);
require dirname(__DIR__) . '/gea-private/bootstrap.php';
function image_fail(int $status): never { http_response_code($status); header('Cache-Control: no-store'); exit; }
$group = $_GET['g'] ?? ''; $name = $_GET['f'] ?? ''; $version = $_GET['v'] ?? ''; $variant = $_GET['s'] ?? 'full';
if (!is_string($group) || !is_string($name) || !is_string($version) || !in_array($variant,['full','thumb'],true)) image_fail(404);
$info = gea_image_info($group,$name);
if (!$info || !hash_equals($info['hash'],$version)) image_fail(404);
$path = $info['path']; $mime = $info['mime'];
$thumbnail = ($_GET['s'] ?? '') === 'thumb';
if (isset($_GET['s']) && $_GET['s'] !== 'thumb') image_fail(404);
$maxDimension = $thumbnail ? 480 : 1440;
$cacheDir = GEA_PRIVATE . '/cache';
$cache = $cacheDir . '/v2-' . $version . '-' . $variant . '.webp';
// Decode only within a conservative memory budget. If GD is unavailable, serve the validated original.
$limit = ini_get('memory_limit');
$memory = $limit === '-1' ? PHP_INT_MAX : (int)$limit * match(strtolower(substr($limit,-1))) {'g'=>1073741824,'m'=>1048576,'k'=>1024,default=>1};
$canOptimize = function_exists('imagewebp') && function_exists('imagecreatefromstring') &&
    $info['width']*$info['height']*8 + 32*1024*1024 < $memory - memory_get_usage(true);
if (is_file($cache) && !is_link($cache)) {
    $path=$cache; $mime='image/webp';
} elseif ($canOptimize && (is_dir($cacheDir) || @mkdir($cacheDir,0700,true))) {
    $bytes = @file_get_contents($path);
    $image = $bytes === false ? false : @imagecreatefromstring($bytes);
    unset($bytes);
    if ($image) {
        if ($info['type'] === IMAGETYPE_JPEG && function_exists('exif_read_data')) {
            $exif = @exif_read_data($path);
            $orientation = (int)($exif['Orientation'] ?? 1);
            if (in_array($orientation,[2,5,7],true)) imageflip($image, IMG_FLIP_HORIZONTAL);
            if ($orientation === 4) imageflip($image, IMG_FLIP_VERTICAL);
            $angle = match($orientation) {3=>180,5=>90,6=>-90,7=>-90,8=>90,default=>0};
            if ($angle && ($rotated = imagerotate($image,$angle,0))) { imagedestroy($image); $image=$rotated; }
        }
        $maxEdge = $variant === 'thumb' ? 480 : 1440;\n        $scale=min(1,$maxEdge/max(imagesx($image),imagesy($image)));
        $resized=imagescale($image,max(1,(int)round(imagesx($image)*$scale)),max(1,(int)round(imagesy($image)*$scale)));
        if ($resized) {
            $tmp=tempnam($cacheDir,'tmp-');
            if ($tmp !== false) {
                if (@imagewebp($resized,$tmp,$variant === 'thumb' ? 78 : 82) && @filesize($tmp)>0 && @rename($tmp,$cache)) { $path=$cache; $mime='image/webp'; }
                else @unlink($tmp);
            }
            imagedestroy($resized);
        }
        imagedestroy($image);
    }
}
header('Content-Type: '.$mime);
header('X-Content-Type-Options: nosniff');
// Revalidate on subsequent visits so a removed file is not served from a stale browser cache.
header('Cache-Control: public, max-age=0, must-revalidate');
header('ETag: "'.$version.'-'.$mime.'"');
if (($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === '"'.$version.'-'.$mime.'"') { http_response_code(304); exit; }
header('Content-Length: '.filesize($path));
readfile($path);
