# Billedgallerier – vejledning til Kim

Her administrerer du billederne på GEA's hjemmeside. Du behøver ikke at redigere hjemmesidens kode.

| Mappe | Vises i |
| --- | --- |
| [ejendomsservice](ejendomsservice/) | Ejendomsservice |
| [groen-pleje](groen-pleje/) | Grøn pleje |
| [anlaeg-brolaegning](anlaeg-brolaegning/) | Anlæg & brolægning |
| [faelles](faelles/) | Kun samlet galleri; 10 eksisterende billeder uden sikker kategori ved oprettelsen |

## Tilføj eller fjern billeder
Åbn den relevante mappe på GitHub. Vælg Add file → Upload files, vælg billeder og afslut med Commit changes. Fjern et gammelt billede ved at åbne filen og vælge Delete file i menuen. Brug et filnavn med et tal først, hvis rækkefølgen betyder noget (fx 001-ny-opgave.jpg). Filnavne sorteres alfabetisk. JPG/JPEG, PNG og WebP understøttes, også med store bogstaver i filendelsen. HEIC fra mobil skal først konverteres. Behold .gitkeep, hvis mappen tømmes.

Hver ændring på main udløser build, automatisk optimering, opdatering af billedtællere, tests og publicering på GitHub Pages. Det er først synligt efter en vellykket publicering. Dubletter på tværs af mapper vises kun én gang i det samlede galleri. Antallet på kompetencekortet er antallet af gyldige billedfiler i mappen. Kortets faste omslagsbillede og hero-slider administreres separat. Upload kun billeder, GEA har ret til at offentliggøre, uden unødvendige personoplysninger. GitHub-repoet er offentligt; sletning fra en mappe fjerner billedet fra hjemmesidens næste build, men ikke fra Git-historikken.

Kim skal have sin egen GitHub-konto med skriveadgang til repoet. Del ikke login. Se [Actions](https://github.com/trackerone/GEA-Website/actions) for publiceringsstatus.
