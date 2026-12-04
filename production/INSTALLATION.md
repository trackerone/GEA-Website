# GEA – installation på Simply.com (M2, klargøringspakke)

Pakken er uafhængig af GitHub efter installation. PHP 8.3+ med OpenSSL, sessioner, fileinfo og helst GD med WebP samt EXIF. Ingen database. PHPMailer og dets autoloader medfølger i den færdige CI-pakke.

**Installer ikke oven i den eksisterende WordPress-side uden godkendelse.** Tag komplet backup af filer og database. Bevar mail og DNS. Test først på et separat testdomæne/webhotel med samme PHP-miljø.

Upload `public_html` og `gea-private` til domænets rodmappe, så de er søskende. Kun public_html må være tilgængelig via HTTP. Kontrollér at PHP må læse gea-private og skrive cache/state. Brug ikke 777. Eksisterende .htaccess og index-filer skal ikke blandes med WordPress ved endelig udskiftning.

## Kontakt
Kopiér gea-private/config.example.php til gea-private/config.php på webhotellet. Bekræft modtager og afsender, indsæt SMTP-mailkontoens login og adgangskode, og generér rate_secret (mindst 32 tilfældige tegn; fx PHP random_bytes(32) som hex). Simply.com anbefaler websmtp.simply.com:587 med STARTTLS og login til hjemmesidescripts. Aktivér contact_enabled først efter opsætning. Test en reel henvendelse og Reply-To, inkl. fejl ved ugyldig adgangskode; ingen credentials i GitHub. Formularen giver en kvittering på siden efter SMTP-accept, ikke en automatisk mail til en vilkårlig kundeadresse.

## Kim: billeder via SFTP
Gå til gea-private/gallery/ejendomsservice, groen-pleje, anlaeg-brolaegning eller faelles. Tilføj, fjern, erstat og omdøb JPG/JPEG, PNG og WebP. Sorteres efter filnavn. Max 25 MiB og 30 megapixels pr. fil; skjulte, ugyldige og øvrige filer ignoreres. Upload først med en midlertidig filendelse og omdøb efter afsluttet overførsel. Tællerne opdateres ved næste sideindlæsning. Fællesgalleri deduplikerer identisk indhold. Omslagsfotos og hero er separate. GD genererer cachede WebP-billeder ved behov; uden GD vises den validerede original, som kan være stor og indeholde EXIF. Brug kun billeder der må offentliggøres; fjern metadata før upload hvis nødvendigt. Slet udtjente filer i gea-private/cache ved vedligeholdelse; de regenereres. Ved fremtidige kodeopdateringer beholdes gallery, config.php, state og cache; overskriv ikke Kims egne billeder.

## Før lancering
Kontrollér PHP, SMTP, SFTP, WebP/GD, HTTPS, HTTP-adgang til private filer (skal være blokeret), redirects og mobil. Færdiggør privatlivspolitik (bl.a. behandlingsgrundlag, rettigheder og opbevaring), virksomhedsoplysninger og kontrollér canonical/sitemap og indeksering efter godkendelse. Pakken leveres med noindex som standard; sæt indexing til true først efter afsluttet lanceringstjek. Kontrollér backup og mulighed for rollback. Ingen ændringer i eksisterende site, mail eller DNS er foretaget af denne build.

Kilder: https://www.simply.com/dk/support/faq/php/18-stier-og-mapper/ og https://www.simply.com/dk/support/faq/mail/23-udgaende-mailserver-til-scripts/

## M2.6: forenklet navigation og gamle links
M3: Forside, Om GEA, privatlivspolitik og tre faglige kompetencesider har indholdssider. Hovedmenuen indeholder Forside, Om GEA og Kontakt. Kompetencerne vises direkte på forsiden. De gamle WordPress-ydelseslinks omdirigeres via .htaccess til de tilsvarende nye kompetencesider; hello-world returnerer 410. Det tidligere ydelser.php er kun en kompatibilitetsredirect; ingen ydelsesskabelon. Test 301-reglerne på Simply.com (PHP's indbyggede testserver håndhæver ikke .htaccess). Ved opdatering skal eventuelle gamle ydelsesskabeloner og ydelser.html fjernes fra webroden uden at slette Kims mediemapper.

## M3 SEO
Når indexing er false (standard) leveres noindex, ingen canonical eller produktionsschema, og sitemap.php returnerer 404. Når indexing er true, skal https://g-e-a.dk/sitemap.xml svare 200 med de seks canonical-URL'er og robots.txt annoncere sitemap. Kontrollér begge via Apache/.htaccess på Simply.com. Fjern en eventuel gammel fysisk robots.txt eller sitemap.xml fra den tidligere WordPress-installation; overskriv ikke private mediemapper. Registrér sitemap i Search Console, verificér de to aktive adresser og undersøg sikkerhedsproblemer/manuelle handlinger. Se docs/SEO.md i repoet.

## M4 – AI-søgning
Kontrollér robots.txt på webhotellet: når indexing=true, skal OAI-SearchBot have adgang og sitemap være angivet. GPTBot er som standard fravalgt uafhængigt af søgning; ejeren kan ændre allow_ai_training i privat config.php. Kontroller X-Robots-Tag: noindex på klargøring, og at headeren ikke findes på live-sider. Test at faglige svar er læsbare uden JavaScript, og at Service-schema henviser til samme LocalBusiness-ID. Ingen særskilt AI-tracking installeres. Se docs/GEO.md i repoet.

## M4.1
Kompetencesider bruger de samme private gallerimapper som forsiden. Upload, sletning og erstatning af billeder afspejles på begge steder ved ny sideindlæsning. Test billedklik, valg af ydelse i kontaktformularen og troværdighedsbånd på hver ydelsesside.

## M4.2
Kontroller hver kompetencesides direkte link fra forsiden, fælles sektionsbredder og én garantipræsentation. Ved ændring af indexing på det faktiske webhotel skal cacheeffekt kontrolleres; CI genstarter sin disposable PHP-server ved aktivering og kontrollerer fortsat sitemap/robots/canonical.
