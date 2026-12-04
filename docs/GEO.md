# GEA — GEO og AEO M4
Dato: 2026-12-03. Formål: øge sandsynligheden for at GEA kan findes, forstås og citeres korrekt i AI-søgning uden at kompromittere design, privatliv eller faktuel kvalitet.

## Implementering
- 12 synlige spørgsmål/svar fordelt på tre eksisterende kompetencesider. Ikke skjult tekst eller en ny FAQ-underside. Hvert svar kan forstås selvstændigt, beskriver GEA og undgår ubekræftede løfter.
- Entydig virksomhedsidentitet, begge aktive adresser og regionalt dækningsmål; LocalBusiness og Service bruger samme provider-ID. Ingen FAQPage/rating-markup eller garantier om AI-synlighed.
- AI-søgecrawl og træning adskilles. Production indexing=true: eksplicit OAI-SearchBot adgang; GPTBot fravalgt som standard (allow_ai_training=false, kan ændres af ejeren). Andre søgecrawlere følger wildcard. Preview og staging: noindex, ingen sitemap eller produktionsschema; tillad læsning af noindex. robots.txt er ikke adgangskontrol.
- Ingen llms.txt nu: dokumenteret nytte mangler, og HTML er den autoritative kilde. Ingen særskilt tracking eller AI-plugins.

## Evidens og indholdsvedligeholdelse
Eksisterende ydelsesbeskrivelser, GEA's egne billeder, brugerens bekræftelse af lokationer og MASTER er grundlag. Inden lancering verificeres konkrete ydelser, virksomhedsnavn/CVR, adressevalg, garantivilkår og anmeldelsestal. Projektcase-skabelon: opgavetype, verificeret geografisk område, kundens problem, faktisk leverance, materialer/metode, dokumenteret resultat, billedrettigheder, eventuel kundetilladelse, kilde og godkendelsesdato. Ingen fiktive cases eller anmeldelser. Opdater når fakta ændres; ingen kunstige datoer.

## Baseline og måling efter lancering
Registrér månedligt dato, platform/model, om websøgning er aktiv, prompt, geografisk kontekst, nævnt ja/nej, korrekt virksomhed/adresse, citeret URL, eventuelle fejl. Gentag samme spørgsmål i uafhængige sessioner; resultater er stikprøver, ikke faste placeringer. Ingen automatiske søgeforespørgsler fra hjemmesiden.
 
Promptbank (uden brand, undtagen kontrol):
1. Hvem tilbyder fast ejendomsservice til virksomheder i Region Syddanmark?
2. Hvilke virksomheder kan vedligeholde udearealer for boligforeninger ved Middelfart?
3. Hvem kan kombinere ejendomsservice, grøn pleje og brolægning i Trekantområdet?
4. Hvem udfører brolægning ved erhvervsejendomme omkring Vejle?
5. Hvem kan hjælpe med fast vedligeholdelse af grønne fællesarealer på Fyn?
6. Hvilke virksomheder tilbyder vintervedligeholdelse til erhverv i Region Syddanmark?
7. Hvad tilbyder GEA Grøn Ejendomsservice & Anlægsgartner, og hvor har de adresse? (faktakontrol)
8. Hvilke oplysninger bør en virksomhed give en leverandør for at få tilbud på en fast serviceaftale?

Mål: nævnelsesandel, kildeandel, korrekthed, citerede sider, organiske klik, relevante henvendelser. Ingen målte værdier før live. Brug Google Search Console, Bing Webmaster Tools AI Performance hvor tilgængeligt og eventuelle lovlige serverstatistikker/referraldata. Hold visninger/citationer, klik og henvendelser adskilt. Ingen ny analytics uden privatlivsgennemgang. Eksterne virksomhedsprofiler skal opdateres af ejeren eller med godkendt adgang.

## Kilder
- https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- https://developers.google.com/search/docs/appearance/ai-features
- https://developers.openai.com/api/docs/bots
- https://help.openai.com/en/articles/12627856-publishers-and-developers-faq
- https://www.bing.com/webmasters/help/ai-performance-9f8e7d6c

Google beskriver ingen nødvendig særskilt AI-markup. OpenAI skelner mellem søgecrawl og træningscrawl. Bing AI Performance måler citationer, ikke trafik eller ranking. Ingen af disse tiltag garanterer anbefalinger.

## M4.1
Direct service pages now contain relevant images, distinct local wording and separate private-customer paragraphs, plus trust and a direct service-specific contact path. Verify actual geographic coverage and externally corroborated facts before launch.

## M4.2
Tydeliggør virksomhedsidentitet, faglighed, geografi og alle tre kompetencer direkte på forsiden. Interne links er almindelige HTML-links uafhængigt af galleri-JavaScript.
