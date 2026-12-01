<?php
declare(strict_types=1);
// Compatibility only; a fragment on an incoming URL is inherited by the browser.
header('Location: index.php', true, 301);
exit;
