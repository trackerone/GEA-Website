# GEA Website — MASTER v1.15
Status: arbejdsgrundlag, afventer endelig godkendelse af Kim
Dato: 2026-12-01

## 1. Formål
Redesign g-e-a.dk til en moderne, troværdig og hurtig virksomhedshjemmeside på 2027-niveau. Primært mål: kvalificerede henvendelser fra erhvervskunder og faste serviceaftaler. Erhverv og private er begge målgrupper; faste serviceaftaler er det primære salgsbudskab. GEA positioneres som regional servicevirksomhed, der ønsker at servicere hele Region Syddanmark, med adresser i Vejle og Middelfart; de afgrænser ikke markedet.

## 2. Bekræftet projektgrundlag
- Repository: trackerone/GEA-Website, offentligt.
- Udvikling og testhosting: GitHub Pages. Ingen Cloudflare eller HP-server; NextGN holdes adskilt. Den færdige hjemmeside skal køre selvstændigt på GEA's eget webhotel uden GitHub-konto, API, CI, adgangsnøgle eller ekstern tjeneste til daglig administration.
- Adresser: Porschevej 14, 7100 Vejle (bekræftet) og Hovedvejen 7, 5500 Middelfart (tilføjet efter Kims tilbagemelding). Vis begge i footer og kontaktoplysninger; afklar den formelle lokationstype før produktions-SEO.
- GEA ejer ifølge projektejeren billederne fra den eksisterende side og har godkendt genbrug. Billedimporten fandt 124 referencer, 73 unikke billedfiler, 0 fejl. Se docs/image-import.json. Tredjepartslogoer og eventuelle personoplysninger vurderes særskilt.
- Kim har valgt et tidligere visuelt designforslag. Brugeren har vist den sandsynlige valgte reference i samtalen; den er endnu ikke gemt i repoet. Gæt ikke på uafklarede detaljer.

## 3. Indhold og informationsarkitektur
Tre primære, sidestillede forretningsområder i hele Region Syddanmark: ejendomsservice (herunder faste serviceaftaler), grøn pleje og gråt anlæg (brolægning og anlægsarbejde). Gravearbejde indgår i gråt anlæg, hvor det er en dokumenteret ydelse. Brolægning og anlægsarbejde må ikke behandles som sekundære ydelser i navigation, visuel prioritering, indhold eller SEO. Den godkendte H1 og det centrale budskab om faste serviceaftaler bevares.
Arbejdshypotese: højst tre primære sider plus privatlivspolitik. Ingen separat kontaktside eller galleriside. Forsidens tre kompetencebilleder åbner hvert sit galleri i en tilgængelig billeddialog; samlet galleri kan også åbnes direkte fra samme sektion. Hele kompetencekortet (billede, overskrift og beskrivelse) åbner samme galleri; ydelsessiden tilgås via hovedmenuen. Ingen navigation væk fra forsiden ved klik på kort. Pile, swipe, tastaturnavigation, billedtæller og lukning tilbage til samme sted. Forindlæs galleriernes første billeder kort efter forsiden, derefter øvrige billeder i baggrunden med begrænset samtidighed. Respektér datasparetilstand og langsomme forbindelser. Behold det gamle billede indtil det nye er klar, og fasthold visningsfeltets størrelse. Tre kompetencemapper: ejendomsservice, groen-pleje og anlaeg-brolaegning; faelles indeholder billeder uden sikker kategorisering. Alle gyldige JPG/JPEG, PNG og WebP-filer indgår automatisk; rækkefølge efter filnavn, optimerede WebP-derivater, tællere fra de faktiske mapper, samlet galleri uden dubletter. På GitHub Pages genereres galleridata ved build fra assets/gallery (kun udvikling og test). I produktion administrerer Kim billedmapperne direkte på eget webhotel via SFTP, med egen adgang begrænset til mediemapperne hvor muligt. Gallerilister og billedtællere skal afspejle filsystemets aktuelle indhold ved næste sideindlæsning uden build, GitHub eller kodeændringer. Foretrukken løsning er en lille lokal PHP-funktion med sikker mappeafgrænsning, validerede billedtyper og eventuelt automatisk optimeret billedcache; forudsætter verificeret PHP-/billedbiblioteksunderstøttelse på webhotellet. Ved erstatning af en fil skal billedcache opdateres; ved sletning skal billedet forsvinde fra galleriet. Produktionsgalleriernes originale uploads skal bevares ved senere kodeopdateringer. Ingen database eller CMS er nødvendigt til dette formål. Forsidekortets faste forsidebilleder og hero er separate fra gallerierne. Tomme og enkeltbilledgallerier understøttes. Originalarkivet ændres ikke.
| Side | Indhold |
| --- | --- |
| Forside | Værditilbud, erhvervsservice, faste aftaler, geografisk dækning, kort ydelsesoverblik, udvalgte billeder og verificeret social proof, direkte kontakt |
| Ydelser | Faste serviceaftaler, ejendomsservice, anlægsgartner og brolægning, pleje og vedligehold. Vinterservice kun efter bekræftelse. Integrer billeder og relevante cases. |
| Om GEA | Faguddannelser, brancheerfaring, kundegrupper, fire serviceprincipper, garanti, Gazelle 2017, Vejen Golfklub, Trustpilot, Facebook, Kims LinkedIn, præsentationsfilm og kontakt/CVR. |
| Privatlivspolitik | Nødvendige oplysninger om behandling af henvendelser, hosting og eventuelle eksterne tjenester |

Kontakt skal være tilgængelig direkte på alle primære sider. Korteste mulige vej til telefon, e-mail og formular. Undgå klikhelvede. Ingen brugerlogin, kundeportal, database eller unødvendige funktioner.

## 4. Design
- Godkendt designretning: mørkegrøn bund, limegrønne CTA'er, kompakt navigation, stor fotobaseret hero og to visuelle anlægskort, jf. det designforslag brugeren har vist. Den præcise billedreference er endnu ikke gemt i repoet.
- Kompakt troværdighedsbånd på forsiden er need-to-have: Børsen Gazelle 2017 (historisk udmærkelse), sponsorat i Vejen Golfklub (bekræftet af brugeren 2026-11-29), Trustpilot (4,7/5; profil viste 25 anmeldelser, nyere kategoriliste 26 ved opslag 2026-11-29; link til https://dk.trustpilot.com/review/www.g-e-a.dk; undlad fast antal indtil kilderne stemmer overens, og opdater score før lancering) og erfaring siden 2008 (bekræftes). Vis på én vandret linje på desktop, responsivt på mobil. Brug kun tredjepartslogoer med passende brugsret; ingen opdigtede oplysninger.
- Fast H1 på forsiden, godkendt formulering: **Fast ejendomsservice til erhverv og private i hele Region Syddanmark**. Geografidelen kan fremhæves i limegrøn på en separat visuel linje, men er del af samme H1.
- Hero: GEA's egne billeder i en vandret slider med fast overskrift og kontaktknap. Brugerens forslag om flere billeder uden sideskift er accepteret som designretning. Tilgængelige manuelle kontroller, pause, swipe og respekt for reduceret bevægelse; automatisk skift er en foreløbig implementeringsbeslutning.
- Følg Kims valgte reference; professionelt grønt visuelt udtryk, GEA's originale logo og autentiske projektbilleder. Undgå overdrevne hvide flader og generiske stockfotos.
- Fuld bredde, sammenhængende layout.
- Forsidens kerneindhold og primære handling skal kunne ses uden scrolling på almindelige desktopskærme. Ingen tvungen viewport-låsning eller beskæring af nødvendigt indhold. Mobil må scrolle naturligt.
- God læsbarhed, tydelig navigation, responsivitet og tilgængelighed.

- To godkendte film: Mød Kim (ca. 40 sek.) ved heroens kontaktknap og på Om GEA; anlægsfilm (ca. 20 sek.) ved siden af Mød Kim på forsiden og på ydelsessiden. Begge filmknapper skal være synlige og må ikke overlappe gallerikort. Åbnes i videodialog med native kontroller og starter fra begyndelsen med lyd direkte ved brugerens aktive klik på filmknappen. Ingen automatisk afspilning ved sideindlæsning. Ved browserblokering bevares manuel afspilning. Ingen ny underside eller eksterne videoplatforme. Direkte MP4-hosting; metadata forberedes efter forsiden, undtagen ved datasparetilstand/langsom forbindelse. Lukning stopper afspilning. Begge film er obligatoriske ved build; publicering må ikke gennemføres med manglende film. Bevar tidligere versionshash-assets for cachede HTML-sider, og gentag galleriernes og filmenes browsertests på den publicerede URL.

## 5. Kontakt og konvertering
Need-to-have: fungerende kontaktformular i produktion, klikbar telefon/e-mail, tydelig kontaktknap, spambeskyttelse, validering, fejl- og succesbeskeder. Felter: navn, e-mail, telefon, virksomhed, besked; foreslåede supplerende felter: postnummer og ydelse. Minimer persondata.
GitHub Pages er statisk: testformular må ikke foregive afsendelse. M2-produktionspakken anvender PHP 8.3+, privat config.php, PHPMailer via Simply.com websmtp.simply.com:587 STARTTLS, konfigurerbar modtager (foreløbig info@g-e-a.dk), fast afsender og kundens adresse i Reply-To. Servervalidering, CSRF, honeypot og vedvarende begrænsning pr. pseudonymiseret IP og samlet. Kvittering på siden først ved SMTP-accept; ingen automatiske svarmails til ubekræftede adresser. Ingen nøgler eller persondata i repoet. Public_html og gea-private er separate; galleri, cache, konfiguration og mailbibliotek ligger uden for webroden. Produktionspakke bygges og testes særskilt, ingen automatisk produktionsdeploy.

## 6. SEO og migration
- Prioritér ejendomsservice, erhvervsservice, faste serviceaftaler, grønne områder, anlægsgartner, brolægning og anlægsarbejde som primære søgeemner med regional relevans for hele Region Syddanmark. Beskriv naturligt dækning af Trekantområdet, Fyn, Sydvestjylland og Sønderjylland. Bynavne kan bruges som eksempler, ikke som påståede afdelinger eller dokumenterede kundecases. Ingen næsten identiske by- eller SEO-landingssider. Brug den bekræftede adresse i virksomhedsdata og Region Syddanmark som serviceområde (areaServed); ingen falske adresser eller løfter om lokal tilstedeværelse.
- Unikke sidetitler og beskrivelser, semantiske overskrifter, interne links, billed-alt-tekster, optimerede billeder, sitemap, canonical og relevante strukturerede data.
- Ingen opdigtede lokationer, anmeldelser, referencer eller tjenester. Brug ikke anmeldelsesmarkup til at love stjerner i søgeresultater.
- Bevar eller kortlæg de gamle URL'er med relevante 301-viderestillinger ved produktionslancering: /index.php/ejendomsservice/, /index.php/brolaegning/, /index.php/pleje-og-vedligehold/, /index.php/om-os/, /index.php/galleri/, /index.php/kontakt/. 301 afhænger af endelig hosting.
- Testversion må ikke konkurrere med den nuværende hjemmeside i søgemaskiner; noindex i test, fjernes kontrolleret ved lancering. Offentlig test er ikke adgangsbeskyttet.

## 7. Godkendelse og release
1. Visuelt grundlayout efter godkendt designreference.
2. Indhold og billeder, få sider og kontaktflow.
3. Funktionel, responsiv og visuel test på GitHub Pages.
4. Kim godkender indhold og design.
5. Produktionshosting, formular, privatlivspolitik, omdirigeringer, SEO og DNS afklares og testes. Eksisterende side må ikke ændres uden udtrykkelig godkendelse.

## 8. Udeståender
- M2.1: Om GEA er udvidet efter den eksisterende Om os-side (https://g-e-a.dk/index.php/om-os/, gennemgået 2026-12-01). Den beskriver faguddannede ejendomsserviceteknikere/anlægsgartnere, mere end 15 års brancheerfaring, kundegrupper, pris/service/kvalitet/tid, Gazelle 2017, sponsorat, Facebook og Trustpilot. Kims LinkedIn tilføjes efter brugerens ønske som direkte link https://www.linkedin.com/in/kimolsengea uden sporingsparametre. Ingen nye eksterne embeds eller ændring af forsiden. Den gamle side oplyser CVR 39009307 og Håndværkergaranti op til 150.000 kr.; garantien beskrives foreløbigt med tydeligt forbehold. Bekræft aktuelt medlemskab, dækningsvilkår, juridisk virksomhedsnavn/CVR og historik inden lancering. Bekræft øvrige kontaktdata og navngivne kundereferencer mod Kim. Sponsoratet er allerede bekræftet. Trustpilot-tal hentes fra den offentlige profil; ingen yderligere bekræftelse fra Kim kræves. Trustpilot viser en ældre Odense-adresse, som ikke skal genbruges på hjemmesiden; anbefal at GEA opdaterer profilen til den bekræftede Vejle-adresse.
- Afklar vinterservice og konkrete serviceaftaler. Regionalt dækningsmål er bekræftet; eventuelle praktiske begrænsninger på specifikke opgaver afklares med Kim.
- Visuel vurdering og kategorisering af de importerede billeder; tredjepartslogoer er ikke automatisk GEA-ejede.
- GitHub Pages er aktiveret og live-testes automatisk. Bekræft webhotellets SFTP, PHP-version og GD/Imagick/WebP-understøttelse, og implementér og test selvstændig produktionsløsning før overdragelse. GitHub-baseret galleri er kun preview og må ikke være Kims driftsløsning.
- Simply.com er valgt som målmiljø. Kontaktformularens SMTP-konto, faktiske afsendelse, modtageradresse, GDPR-/SEO-lanceringstjek og installationsgodkendelse udestår. M2-koden er en klargøringspakke, ikke en live-installation.
