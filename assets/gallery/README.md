# Billedgallerier – udvikling og test

Disse mapper er datagrundlag for den statiske GitHub Pages-preview. De er ikke Kims fremtidige administrationsplatform.

| Mappe | Vises i |
| --- | --- |
| [ejendomsservice](ejendomsservice/) | Ejendomsservice |
| [groen-pleje](groen-pleje/) | Grøn pleje |
| [anlaeg-brolaegning](anlaeg-brolaegning/) | Anlæg & brolægning |
| [faelles](faelles/) | Kun samlet galleri |

I test udløser ændringer på main build, optimering, billedtællere, tests og publicering. JPG/JPEG, PNG og WebP understøttes. Filnavne sorteres alfabetisk. Behold .gitkeep i tomme mapper.

## Produktionskrav
På GEA's eget webhotel skal Kim kunne tilføje, erstatte, flytte og fjerne billeder via SFTP. Hjemmesiden skal automatisk afspejle ændringerne ved næste indlæsning, inklusive billedtællerne, uden GitHub-adgang, build eller kodeændringer. Produktionsmapperne er selvstændige og må ikke overskrives ved senere kodeopdateringer. Serverens billedlæsning skal afgrænses til de tilladte mapper og filtyper. PHP og billedbiblioteker afklares med webhotellet. M2 implementerer dette i PHP. Se [installationsvejledningen](../../production/INSTALLATION.md) for driftsmapper, krav og opsætning. Produktionstesten og installation på det konkrete webhotel skal være bestået, før løsningen tages i brug.

Upload kun billeder, GEA har ret til at offentliggøre. Preview-repoet er offentligt; sletning fra en mappe fjerner ikke billedet fra Git-historikken.
