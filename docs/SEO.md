# GEA — SEO M3
Dato: 2026-12-01. Mandat: bruger har givet frie tøjler til SEO; Porschevej 14 er aktiv, sammen med Hovedvejen 7.
 
## Informationsarkitektur
Forside og Om GEA bevarer layout, menupunkter, film og popup-gallerier. Tre crawlbare kompetencesider tilføjes via diskret link ved gallerierne og indbyrdes links. Ingen bysider uden unikt dokumenteret indhold.
 
| Side | Primær søgeintention | Produktions-URL |
|---|---|---|
| Forside | Anlægsgartner og ejendomsservice i Region Syddanmark | / |
| Ejendomsservice | Fast serviceaftale, erhverv og boligforeninger, vintervedligeholdelse | /ejendomsservice.php |
| Grøn pleje | Græsslåning, beskæring, vedligeholdelse | /groen-pleje.php |
| Anlæg og brolægning | Belægninger, erhvervsarealer, materialer | /anlaeg-og-brolaegning.php |
| Om GEA | Erfaring, faglighed, lokationer og tillid | /om-gea.php |
| Privatliv | Kontakt og behandling af oplysninger | /privatliv.php |
 
Ingen påstand om målte søgevolumener; brug Search Console-data efter lancering. PHP-filruter er valgt for kompatibilitet med eksisterende Simply.com-pakke og tests; filendelse er ikke i sig selv en SEO-fejl. Undgå nye URL-skift uden behov. Brug begge adresser konsistent. Hovedvejen er foreløbig schema-adresse; verificér juridiske virksomhedsdata og lokationstype før lancering. Ingen falske anmeldelsesstjerner eller døgnvagt/autorisation.
 
## Migration
| Gammel sti | Destination | Status |
|---|---|---|
| /index.php/ejendomsservice/ | /ejendomsservice.php | 301 |
| /index.php/brolaegning/ | /anlaeg-og-brolaegning.php | 301 |
| /index.php/pleje-og-vedligehold/ | /groen-pleje.php | 301 |
| /index.php/om-os/ | /om-gea.php | 301 |
| /index.php/galleri/ | /index.php#kompetencer | 301 |
| /index.php/kontakt/ | /index.php#kontaktoplysninger | 301 |
| /index.php/2025/02/13/hello-world/ og underveje | Fjernes | 410 |
 
Kortlæg yderligere URL'er fra Search Console, tidligere sitemap, logfiler og backlink-data før migrering. Ingen wildcard til forsiden. Ukendte slettede sider returnerer 404. Kommentarspam er ikke bevis for kompromittering: sikkerhedsvurdering, backup, fjern gamle filer, kontrollér brugere, skift relevante legitimationsoplysninger hvis kompromittering konstateres. Search Console-removals er midlertidig skjulning, ikke permanent sletning.
 
## Produktionskontrol
- Bevar noindex i GitHub Pages og klargøringspakke; samme indexing-switch styrer live meta, canonical, Open Graph, LocalBusiness og sitemap/robots. Ingen blokerende robots-regler som forhindrer crawler i at se noindex.
- Verificér alle faktiske statuskoder, canonical-domæne, XML, HTTPS og redirects på Simply.com. Test kontakt, privatliv, backup/rollback, PHP, SFTP og mail før release. Kontroller mobil, viewport, accessibility, Core Web Vitals og billedindlæsning.
- Gennemgå Google Search Console: sikkerhedsproblemer, manuelle handlinger, indeksering, URL-inspektion, sitemaps, gamle adresser og søgeperformance. Indsend sitemap.xml efter lancering. Ingen garanti for rangering.
- Google Business Profile, Trustpilot, Krak og De Gule Sider: opdater verificerede kontaktoplysninger. To profiler kun hvis lokationerne opfylder Googles krav til bl.a. særskilt bemanding og serviceområder; vis ikke besøgsadresse hvis kunder ikke modtages.
- Efter lancering: etabler baseline i Search Console; følg indekserede sider, visninger, klik, søgeord og relevante henvendelser. Kontrollér 404/410, redirects og spam. Vurdér reelle projektcases før nye lokale landingssider.
 
Officielle kilder: https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes ; https://developers.google.com/search/docs/fundamentals/get-started-developers ; https://support.google.com/business/answer/3038177 .

## M4
SEO videreføres sammen med GEO og AEO. Se [GEO.md](GEO.md) for indhold, crawlerregler og måleplan. Ingen ændring i de seks canonical-URL'er eller sitemapets omfang.

## M4.1 content differentiation
Unique title/H1, local text, CTA and private-customer section per service. Keep regional scope and use local anchors where natural; no doorway pages. Gallery thumbnails and trust band appear directly on each service page, with existing contact dialog and preselected service. Assess actual search-query overlap in Search Console after launch rather than assuming cannibalization.

## M4.2
Forsiden får læsbar fagtekst i hero og kompetencekort samt lokal forankring. Tre direkte HTML-links til kompetencerne. Ingen minimumsordgrænse eller skjult SEO-tekst. Service-sektioner flugter med hele indholdsbredden. Bevar noindex i preview. Før release verificeres faktiske 301/410 og 404 på webhotel, fuld URL-inventarliste og Search Console.
