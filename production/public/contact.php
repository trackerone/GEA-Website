<?php
declare(strict_types=1);
require dirname(__DIR__) . '/gea-private/bootstrap.php';
use PHPMailer\PHPMailer\PHPMailer;
header('Content-Type: application/json; charset=UTF-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
function respond(int $status, string $message): never {
    http_response_code($status);
    echo json_encode(['ok'=>$status===200,'message'=>$message],JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE);
    exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Allow: POST'); respond(405,'Brug kontaktformularen.'); }
if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0)>32768) respond(413,'Beskeden er for lang.');
gea_session();
$token = $_POST['csrf'] ?? '';
if (!is_string($token) || !hash_equals($_SESSION['csrf'],$token)) { session_write_close(); respond(403,'Opdatér siden og prøv igen.'); }
session_write_close();
if (($_POST['website'] ?? '') !== '') respond(422,'Beskeden kunne ikke valideres.');
$fields = [];
foreach (['name'=>160,'company'=>160,'email'=>254,'phone'=>50,'postcode'=>20,'service'=>80,'message'=>6000] as $key=>$max) {
    $value = $_POST[$key] ?? '';
    if (!is_string($value) || strlen($value)>$max || !preg_match('//u',$value) || str_contains($value,"\0")) respond(422,'Kontrollér felterne i formularen.');
    $fields[$key]=trim($value);
}
if ($fields['name']==='' || $fields['message']==='' || !filter_var($fields['email'],FILTER_VALIDATE_EMAIL)) respond(422,'Udfyld navn, gyldig e-mail og besked.');
if (!in_array($fields['service'],['','Fast serviceaftale','Ejendomsservice','Grøn pleje','Brolægning og anlæg','Andet'],true)) respond(422,'Vælg en gyldig ydelse.');
$config=gea_config(); $smtp=$config['smtp'];
if (!$config['contact_enabled'] || $smtp['password']==='' || strlen($config['rate_secret'])<32 || !filter_var($config['recipient'],FILTER_VALIDATE_EMAIL) || !filter_var($smtp['from'],FILTER_VALIDATE_EMAIL) || !is_file(GEA_PRIVATE.'/vendor/autoload.php')) respond(503,'Formularen er midlertidigt utilgængelig. Ring eller skriv direkte til GEA.');
// Persistent per-IP and global throttling, no message contents or raw IP addresses stored.
$stateDir=GEA_PRIVATE.'/state';
if (!is_dir($stateDir) && !@mkdir($stateDir,0700,true)) respond(503,'Prøv igen senere, eller ring til GEA.');
$fh=@fopen($stateDir.'/rate.json','c+');
if (!$fh || !flock($fh,LOCK_EX)) respond(503,'Prøv igen senere, eller ring til GEA.');
$raw=stream_get_contents($fh);
$events=json_decode($raw ?: '[]',true);
if (!is_array($events)) $events=[];
$now=time(); $ip=hash_hmac('sha256',$_SERVER['REMOTE_ADDR'] ?? 'unknown',$config['rate_secret']);
$events=array_values(array_filter($events,fn($e)=>is_array($e)&&isset($e['t'],$e['ip'])&&$e['t']>$now-3600));
$recent=count(array_filter($events,fn($e)=>$e['ip']===$ip&&$e['t']>$now-600));
if ($recent>=3 || count($events)>=50) { fclose($fh); header('Retry-After: 600'); respond(429,'Der er sendt for mange henvendelser. Prøv senere eller ring til GEA.'); }
$events[]=['t'=>$now,'ip'=>$ip];
rewind($fh); $encoded=json_encode($events);
if (!ftruncate($fh,0) || fwrite($fh,$encoded)!==strlen($encoded) || !fflush($fh)) { fclose($fh); respond(503,'Prøv igen senere, eller ring til GEA.'); }
flock($fh,LOCK_UN); fclose($fh);
try {
    require GEA_PRIVATE.'/vendor/autoload.php';
    $mail=new PHPMailer(true);
    $mail->isSMTP(); $mail->Host=$smtp['host']; $mail->Port=(int)$smtp['port'];
    $mail->SMTPAuth=true; $mail->Username=$smtp['username']; $mail->Password=$smtp['password'];
    $mail->SMTPSecure=PHPMailer::ENCRYPTION_STARTTLS; $mail->Timeout=12;
    $mail->CharSet='UTF-8';
    $mail->setFrom($smtp['from'],'GEA hjemmeside');
    $mail->addAddress($config['recipient']);
    $mail->addReplyTo($fields['email']);
    $mail->Subject='Ny kundehenvendelse – GEA';
    $mail->isHTML(false);
    $labels=['name'=>'Navn','company'=>'Virksomhed','email'=>'E-mail','phone'=>'Telefon','postcode'=>'Postnummer','service'=>'Ydelse','message'=>'Besked'];
    $lines=[]; foreach ($labels as $key=>$label) $lines[]=$label.":\n".$fields[$key];
    $mail->Body=implode("\n\n",$lines);
    $mail->send();
    respond(200,'Tak for din henvendelse. Din besked er sendt til GEA.');
} catch (Throwable $e) {
    // Do not log addresses, credentials or message contents.
    error_log('GEA contact: SMTP submission failed.');
    respond(502,'Beskeden kunne ikke sendes. Prøv igen eller ring til GEA.');
}
