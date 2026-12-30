# GPS audit v1 – A: napájení, ochrany, teplo

**Závěr: žádné P0 ani P1.** Napájení je zapojené správně, IC1.4 smí zůstat nezapojený. Tři P2 se týkají náhrady LDO, připojování kabelu za provozu a chybějící zálohy `V_BCKP`.

Podklady: `data/reexport/netlist.net`, `data/pads.csv`, kopie desky (sha256 2f7d034b…), datasheety v `HW/Dron_GPS/datasheets`. Dále u-blox UBX-22020019 R02 (integrační manuál), Diodes DS39724, Microchip DS20006006D / Micrel MIC550x, Vishay 85881. Výpočty jsou v `A_vypocty.csv` (vlastní skript, `pcb-toolkit` není k dispozici).

## Přehled

| ID | Záv. | Stav | Nález | Bránit objednání? |
|---|---|---|---|---|
| GA-01 | P2 | RIZIKO | Náhradní LDO mohou zvednout V_IO rychleji, než u-blox dovoluje | ne, výběr součástky |
| GA-02 | P2 | RIZIKO | Připojení kabelu pod napětím: překmit nad limit LDO | ne, postup |
| GA-03 | P2 | POTVRZENO | `V_BCKP` nemá zálohu, každý start je studený | ne |
| GA-04 | P3 | POTVRZENO | U V_IO/V_BCKP není místní kondenzátor, C3 a C6 mají dlouhou zem | ne |
| GA-05 | P3 | POTVRZENO | Napájecí cesta a plochy pod kompasem U2 | ne |
| GA-06 | P3 | RIZIKO | Signály J1 nemají ESD ochranu | ne |

## Nálezy

### GA-01 | P2 | RIZIKO | Náhradní LDO a rychlost náběhu V_IO
- **Místo:** IC1, síť `+3V3_GPS`, U1.2 (V_IO). BOM u IC1 povoluje AP2112K-3.3 a MIC5504-3.3YM5.
- **Důkaz:** datasheet SAM-M10Q, tab. 11 (str. 11): náběh V_IO musí být 25 až 35000 µs/V, rychlejší může modul trvale poškodit. Pro 3,3 V to je aspoň 83 µs. AP2112 má dobu startu typicky 20 µs (asi 6 µs/V), MIC5504 typicky 50 µs a nejvýš 125 µs (15 až 38 µs/V). RT9080 podle grafu na str. 10 naběhne asi za 400 µs, průměr 120 µs/V. Jen prvních asi 1,4 V je kolem 15–20 µs/V (odečet z obrázku).
- **Kdy hrozí:** když vstup naskočí skokem, tedy po zasunutí USB do FC nebo kabelu GPS pod napětím. Z baterie ne: soft-start FC trvá 4 ms a výstup LDO jde se vstupem (asi 800 µs/V).
- **Proč ne P1:** časy v datasheetech platí pro 1 µF, na desce je 5 µF. AP2112 má navíc při zkratu omezení na 50 mA, takže skutečný náběh může být pomalejší. Bez měření nejde rozhodnout.
- **Oprava:** koupit RT9080-33GJ5. Když bude jen náhrada, změřit náběh před osazením U1.
- **Ověření:** osciloskop na TP `3V3`, zapnutí z USB; 0–3,3 V nesmí být kratší než 83 µs.

### GA-02 | P2 | RIZIKO | Připojování kabelu J1 pod napětím
- **Místo:** J1.1 → D1.1 → C1/C2 → IC1.1/IC1.3.
- **Důkaz:** D1 se otevírá až při 6,4–7,1 V a při 21,7 A drží 9,2 V (Vishay 85881). Vstup LDO snese nejvýš 6,5 V (RT9080, AP2112), MIC5504 jen 6 V. Model kabelu 0,1–0,3 m a 1 µF keramiky dává při 4,4–5,2 V špičku 6,8–7,2 V po dobu do 1 µs. Zdroj je v modelu tvrdý, je to tedy nejhorší odhad.
- **Další důvod:** u-blox zakazuje budit piny modulu bez napájení. Při zasouvání se RX může spojit dřív než +5V.
- **Oprava:** kabel připojovat jen bez napájení a napsat to do návodu. V další revizi zvážit na vstupu větší kondenzátor se ztrátovým odporem. Samotná D1 LDO před překmitem plně nechrání.
- **Ověření:** osciloskop na C2 při zapojení; bez U1.

### GA-03 | P2 | POTVRZENO | V_BCKP bez zálohy
- **Místo:** U1.3 je na `+3V3_GPS` společně s U1.2 a U1.17.
- **Důkaz:** netlist. Manuál, kap. 4.1.3: pro teplý start je nutný nezávislý zdroj na `V_BCKP`, bez režimu zálohy se má pin nechat nezapojený.
- **Dopad:** po odpojení baterie se ztratí čas i data o družicích, první fix trvá déle. Modul to nepoškodí, V_BCKP je v povolených 1,65–3,6 V.
- **Oprava:** pro prototyp stačí před vzletem počkat na fix. V další revizi malý článek nebo superkondenzátor s diodou.

### GA-04 | P3 | POTVRZENO | Blokovací kondenzátory
- **U1:** VCC (U1.17) má C3 100 nF 3,1 mm daleko přes prokov. V_IO a V_BCKP (U1.2, U1.3) vlastní kondenzátor nemají, nejbližší C3 je 11,5 mm. Spojuje je celistvá rovina In2.
- **Země:** od C3.1 k prokovu je to po mědi 3,5 mm, od C6.2 dokonce 6,1 mm.
- **Proč jen P3:** manuál hodnoty ani vzdálenosti kondenzátorů nepředepisuje (obr. 28 žádné nekreslí). Požaduje jen odpor přívodu pod 0,2 Ω a cesta IC1.5 → U1.17 má asi 13 mΩ. U2 bere ve špičce 2,6 mA.
- **Oprava (příští revize):** 100 nF u U1.2 a zemní prokov hned vedle C3.1 a C6.2.

### GA-05 | P3 | POTVRZENO | Napájení pod kompasem
- **Místo:** `+3V3_GPS`, B.Cu, od (109,825; 93,275) do (111,5; 93,275), šířka 0,2 mm, přímo pod U2. Pod čipem jsou i plochy F.Cu, In1, In2 a kus GND na B.Cu.
- **Důkaz:** datasheet QMC5883L, kap. 4.4: pod čipem ani u něj nemá být vodič v žádné vrstvě.
- **Dopad:** cestou teče jen proud pro VDDIO. I kdyby to bylo celých 2,6 mA, pole je asi 1 µT (3° proti 20 µT vodorovného pole). Je to horní mez, chyba se opakuje při každém měření a z velké části ji odstraní kalibrace.
- **Oprava (příští revize):** vést VDDIO kolem čipu a pod U2 udělat výřez mědi.

### GA-06 | P3 | RIZIKO | ESD na J1
- **Místo:** J1.3 až J1.6. D1 chrání jen `+5V`.
- **Dopad:** výboj při manipulaci s konektorem jde přímo do U1, U2 a FC. Kabel je uvnitř dronu, proto P3.
- **Oprava:** zacházet s deskou jako s citlivou na ESD; v další revizi čtyřkanálová ochrana u J1.

Zkrat kabelu shodí celé `+5V_SYS` na FC. To už popisuje **FA-13** v auditu FC, GPS deska vlastní pojistku nemá.

## Co je v pořádku

| Kontrola | Výsledek | Důkaz |
|---|---|---|
| Strom napájení | PASS | J1.1 → D1.1 → C1/C2 → IC1.1 + IC1.3 (EN); IC1.5 → C4, C5, C3 → U1.2/3/17, U2.2/4/13, R1 (LED) |
| Pin 4 u IC1 | PASS | RT9080 bez „N“ má pin 4 NC a smí zůstat volný (str. 1 a 4). SNS má jen RT9080**N**, tu nekupovat |
| Piny náhrad | PASS | AP2112K SOT25 i MIC5504 YM5: 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT |
| Úbytek LDO | PASS | při 104 mA zbývá aspoň 0,9 V z baterie a 0,6 V z USB (VBUS 4,4 V, Schottky 0,35 V je odhad) |
| Stabilita LDO | PASS | výstup 4,7 µF + 0,1 µF, vstup 1 µF + 0,1 µF; všechny tři typy chtějí 1 µF |
| Odběr | PASS | akvizice asi 17 mA, start až 104 mA; LDO dají 600, 600 a 300 mA |
| Teplo | PASS | 26 mW, tedy +5 až +7 K. Trvalých 104 mA při 5,2 V by bylo +36 až +50 K, to ale nenastane |
| D1 | PASS | pad 1 (katoda) na `+5V`, pad 2 na GND, první v cestě za J1; při 5 V teče nejvýš 5 µA |
| Kondenzátory U2 | PASS | C6 100 nF, C7 220 nF, C8 4,7 µF a S1 na VDDIO podle obr. 6 datasheetu |
| Roviny | PASS | In1 GND i In2 +3V3 jsou celistvé bez děr; ostrůvky GND u U2.9 a U2.11 mají vlastní prokov |
| Zvlnění | PASS (odhad) | RT9080 potlačí 570 kHz asi o 30 dB (graf str. 11, jiné napětí). Feritka není potřeba, u-blox varuje před odporem v přívodu |
| Pole od proudů | PASS | přívod +5V nejvýš 0,14 µT (0,4°) bez započtení návratu, smyčka LED 0,02 µT |
| Proud zemí J1.2 | PASS | asi 17 mA, při startu 104 mA |

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| Piny SAM-M10Q, QMC5883L a RT9080 sedí (kontrola, kap. 5) | PLATÍ pro napájecí piny | `pads.csv` proti datasheetům |
| 1 MΩ na TIMEPULSE nezpůsobí safeboot | PLATÍ | vnitřní pull-up nejvýš desítky kΩ proti 1 MΩ |
| 100 nF blíž k SAM-M10Q (TODO, kap. 4) | OTEVŘENO, nepovinné | GA-04 |
| Zdroj pro V_BCKP (TODO, kap. 4) | OTEVŘENO, nepovinné | GA-03 |
| AP2112K-3.3 je plná náhrada (`soucastky.md`) | PLATÍ pinově, náběh OTEVŘENO | GA-01 |

## NEOVĚŘENO
- Skutečný náběh 3,3 V, překmit při zapojení a zvlnění: chce to osciloskop na osazené desce.
- Délka a průřez kabelu, proudová zatížitelnost kontaktů JST-GH.
- Úbytek Schottky na FC (0,35 V) a napětí LED (2,0 V) jsou odhady.
- Kapacita C4 a C8 pod napětím: datasheet Murata jsem nečetl.
- Vliv roviny +3V3 a malé desky na anténu patří do vysokofrekvenční části auditu.
