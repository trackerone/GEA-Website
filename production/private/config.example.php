<?php
declare(strict_types=1);
// Copy to config.php, outside public_html. Do not commit credentials.
return [
    'indexing' => false, // enable only after final approval, privacy/SEO and migration checks
    'allow_ai_training' => false, // independent of AI search; opt in only by owner decision
    'contact_enabled' => false,
    'recipient' => 'info@g-e-a.dk',
    'smtp' => [
        'host' => 'websmtp.simply.com',
        'port' => 587,
        'username' => 'info@g-e-a.dk',
        'password' => '',
        'from' => 'info@g-e-a.dk',
    ],
    'rate_secret' => '', // generate a random secret of at least 32 characters
];
