---
title: Dokumentation til Blå bog-værksted
---

# Dokumentation til Blå bog-værksted

[Åbn Blå bog-værksted](index.html)

Hele appen er én fil, `index.html`, som åbnes i en browser og virker offline. Hverken fotoet eller teksten bliver sendt til en server. Kun et foto fra en URL kræver net.

## Sådan bruges den
1. Skriv navn og titel.
2. Vælg et foto, træk det ind i vinduet, eller indsæt et kopieret billede. Skriv fotokredit.
3. Udfyld oplysningerne. Tomme felter kommer ikke med i grafikken.
4. Vælg én eller to spalter under Opstilling.
5. Vælg "Kopiér embed-kode", eller gem som SVG, PNG, PDF eller HTML. "Gem projekt" gemmer en fil med fotoet, der kan åbnes igen.

Det seneste arbejde bliver gemt i browseren på den computer, du bruger. "Ny blå bog" rydder det, også fotoet.

## Foto
- Udsnittet kan være stående, kvadrat, rundt eller liggende. Træk i fotoet i grafikken for at flytte det, eller brug skyderne.
- Fotoet kan stå til venstre eller højre for navnet, være stort.
- Vælg "Uden foto" for at lave grafikken uden. Fotoet og udsnittet bliver husket, så du kan slå det til igen. Det kommer ikke med i embed-koden eller billederne, men ligger stadig i projektfilen. "Fjern foto" sletter det helt.
- Kun det viste udsnit kommer med i embed-koden og de gemte billeder. Projektfilen indeholder hele fotoet, højst 1.600 pixel på den længste led.
- Skjulte oplysninger i billedfilen, fx GPS-position, bliver fjernet.
- Billeder i formatet HEIC fra iPhone virker ikke i alle browsere. Gem dem som JPG.

## Foto fra en URL
Indsæt fotoets adresse, og tryk "Hent". Adressen skal begynde med `https://` og pege direkte på billedet, fx et foto, der allerede ligger i jeres CMS.

- **Link til fotoet i embed-koden** er slået til fra start. Så er koden kort, og læserens browser henter fotoet fra adressen. Slå det fra for at lægge udsnittet ind i koden i stedet.
- Bliver et linket foto slettet, flyttet eller skiftet ud på serveren, forsvinder eller ændrer det sig også i grafikken.
- Et linket foto bliver hentet i fuld størrelse. Det, du har skåret fra, og skjulte oplysninger i filen kan derfor stadig findes på adressen.
- Nogle servere lader ikke appen læse fotoet. Så virker det kun som link, og PNG og PDF kræver, at du henter fotoet ned og vælger det som fil.
- Link kun til fotos, I selv har liggende eller har aftale om at bruge.

## Oplysninger
| Vis som | Skriv | Resultat |
|---|---|---|
| Tekst | Almindelig tekst | Tekst under overskriften |
| Tidslinje | `2015-2019: Skoleleder`, én linje pr. punkt | Årstal med prikker og streg |
| Punkter | Én linje pr. punkt | Punktopstilling |
| Citat | Citatet | Større skrift. Citationstegn kommer selv på, hvis de mangler |

Der er 27 symboler foruden "Punkt" og "Intet". Klik på symbolet ud for en overskrift for at skifte det. Der kan være op til 20 oplysninger.

**Alder:** Står der en hel fødselsdato under Født, viser appen knappen "Tilføj alder". Alderen er regnet ud den dag, du trykker, og ændrer sig ikke i en grafik, der er sat ind på en side. Åbner du et gammelt projekt, hvor alderen ikke passer mere, tilbyder appen at rette den.

## Indsæt fra tekst
Skriv navn på første linje, titel på den næste og derefter `Overskrift: tekst`. Linjer, der begynder med årstal, bliver til en tidslinje. Læs altid resultatet igennem.

## Embed-koder
| Type | Brug |
|---|---|
| Kun den viste grafik, iframe | Standard. Uden scripts. Er pladsen under 600 pixel, vises den smalle udgave |
| Tilpasser sig skærmen | Samme, men som ren HTML og SVG uden iframe |
| Ren SVG | Kræver, at CMS'et tillader SVG |
| Iframe uden mobiludgave | Reserve, hvis standardkoden ikke vises rigtigt |

Fotoet ligger i selve koden, medmindre du linker til en URL. Størrelsen står under koden. Afviser CMS'et en lang kode, så læg fotoet i CMS'et, og hent det fra dets URL.

## Ret i koden
`VERSION`, `KREDIT` og `FONT` står øverst i scriptet, symbolerne i `IKON`, de faste overskrifter i `FASTE` og målene i `FORM`.

## Test
`python3 tests/test.py` kræver Python-pakken `playwright` og Chrome.
