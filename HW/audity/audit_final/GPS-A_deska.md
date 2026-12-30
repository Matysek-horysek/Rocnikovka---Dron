# GPS-A: deska Dron_GPS, závěrečná kontrola (29. 12. 2026)

**Závěr: holou desku 40 × 40 mm lze objednat. 0× P0, 0× P1. Úprava nic nerozbila a `align_mag = CW90FLIP` je pro QMC5883L správně.** Zbývá nákup kompasu, způsob pájení, materiál šroubů a nastavení firmwaru.

Podklad: `HW/Dron_GPS/Dron_GPS.kicad_pcb`, sha256 `27550e93…` (kontrolovaná kopie = repo). Souřadnice jsou z KiCadu v mm. Jen čtení, na hardwaru se nic neměřilo.

## Nálezy

| ID | Záv. | Stav | Místo | Důkaz | Dopad | Oprava | Ověření |
|---|---|---|---|---|---|---|---|
| GPSA-01 | P2 | POTVRZENO (sklad JLCPCB) | U2, BOM | JLCPCB 29. 12.: C976032 = 0 ks, C192585 = 0 ks, QMC5883P (C2847467, C46468678, C54443364) = 0 ks | Kompas není kde vzít u JLCPCB. Bez něj deska funguje jen jako GPS | Sehnat čip jinde dřív, než se zaplatí deska. QMC5883P na plošky pasuje, viz níže | Potisk: L má na začátku „D“, P má „HP“ a pod tím 5883 |
| GPSA-02 | P2 | POTVRZENO (datasheet), na HW NEOVĚŘENO | U2 = QMC5883P, `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md:125` | P má osy otočené o 90° proti L (DS P 13-52-19, obr. 2 a 3). S `CW90FLIP` by kurz byl o 270° vedle (sever → 270, východ → 0). Dokument varuje, ale hodnotu neuvádí | GPS Rescue špatným směrem | S čipem P nastavit **`CW0FLIP`**. Starší audit měl `CW180FLIP`, to platilo pro opačnou šipku | Kurz proti buzole |
| GPSA-03 | P2 | POTVRZENO | `config.h` HORNET_KM_F405 | `MAG_ALIGN` ani `DEFAULT_FEATURES` nejsou definované, `CW90FLIP` je jen v komentáři. Platí `ALIGN_DEFAULT` = bez otočení (`compass.c:100`) a GPS vypnutá (`feature.h:25`) | Bez CLI: sever → 90, východ → 0, otáčení obráceně. Po resetu nastavení se chyba vrátí | `#define MAG_ALIGN CW90_DEG_FLIP` a `#define DEFAULT_FEATURES (FEATURE_GPS)`, nebo CLI podle specifikace | `get align_mag`, `feature` |
| GPSA-04 | P2 | RIZIKO (nové, přinesly ho otvory) | H3 (101; 98,5) proti U2 (110,225; 93,525) | Vzdálenost středů 10,5 mm; H4 23,3, H1 28,6, H2 35,3 mm. DS QMC5883L kap. 4.4: feromagnetické díly dál od čipu na obou stranách | Ocelový šroub nebo sloupek posune kurz; kalibrace opraví jen stálou část | Všechny 4 šrouby, matice a sloupky z nylonu nebo mosazi, hlavně u H3 | Kurz před a po dotažení |
| GPSA-05 | P2 | RIZIKO | IC1, BOM | SAM-M10Q DS tab. 11: V_IO nesmí růst rychleji než 25 µs/V (pro 3,3 V aspoň 83 µs), jinak trvalé poškození. BOM pořád nabízí AP2112K a MIC5504; starší audit u nich z datasheetů uvádí typicky 20 a 50 µs (hodnoty jsem znovu nečetl). RT9080 podle grafu na str. 10 cca 400–500 µs celkem, začátek je ale strmější | Při skokovém 5 V (USB, kabel pod napětím) možné poškození modulu | Koupit originál **RT9080-33GJ5, C841192** (1 058 ks). Ne RT9080**N** (jiný pin 4) ani neprověřené klony | Osciloskop na TP `3V3` před osazením U1 |
| GPSA-06 | P2 | POTVRZENO | U1 (F), U2 (B) | Pady U2 končí na hraně pouzdra (1,5 mm od středu), pady U1 0,25 mm pod modulem. DS QMC5883L kap. 4.4.2: „Hand soldering is not recommended“ | Páječkou nejde, hrozí studené spoje | Šablona na obě strany; nejdřív strana B s U2, modul U1 naposled | Odpor +5V a 3V3 proti GND, sousední piny U2 |
| GPSA-07 | P3 | POTVRZENO (nové) | J1 | Čelo konektoru x = 131,2, hrana desky dřív 132, teď 137. Vidlice GHR-06V sahá do 134,3 (JST eGH: 7,15 mm celkem). Leží tedy celá nad deskou, vůle odečtená z výkresu cca 0,14 mm; vodiče vedou nad deskou dalších 2,7 mm | Zasunout jde, ale těsně | Pod vidlici nic nelepit, J1 zapájet naplocho, vodiče neohýbat hned za vidlicí | Zkusit vidlici před osazením U1 |
| GPSA-08 | P3 | POTVRZENO | C1, B.Silk | Popisek C1 (130,5; 69,1) se kříží s kružnicí H2; jediný překryv potisku v DRC | Jen vzhled | Není nutná | – |
| GPSA-09 | P3 | POTVRZENO, beze změny | IC1, B.Mask | Rozšíření masky 0,102 mm → můstek 0,086 mm, limit 0,10 mm | Můstek může chybět, mezi mědí je ale 0,29 mm | Není nutná | Prohlédnout piny 1-2-3 po zapájení |
| GPSA-10 | P3 | POTVRZENO | zóny | Zem sahá 1 mm od hrany, plocha je 38 × 38 mm bez rohů; u-blox (podle staršího auditu, IM str. 60) varuje pod 40 × 40 | Zanedbatelné proti dřívějším 30 × 30 | Neměnit | Počet družic venku |
| GPSA-11 | P3 | POTVRZENO | `SW/README.md:29` | Uvádí 38400 Bd, SAM-M10Q DS: 9600 Bd | Žádný, Betaflight rychlost hledá sám | Opravit text | – |

## Rozdíl proti stavu před úpravou
| Kontrola | Výsledek |
|---|---|
| Schéma | PASS: soubor shodný bajt po bajtu |
| Součástky, pady, sítě | PASS: všech 22 pouzder má stejnou polohu, natočení i sítě; přibyly jen H1–H4 |
| Trasy | PASS: 93 = 93, žádná se nezměnila |
| Prokovy | PASS: 62 → 74, přibylo přesně 12× GND 0,3/0,6 mm po obvodu, nejblíž 2,2 mm od hrany |
| Obrys | PASS: 97–137 × 62,5–102,5, zkosené rohy 1 mm, 8 čar uzavřených; v Gerberu totéž, stará hrana nikde |
| Otvory | PASS: 4× NPTH 3,2 mm v (101/133; 66,5/98,5), rozteč 32 × 32; NPTH.drl má tytéž 4 díry |
| Zóny | PASS: vyplněné na všech 4 vrstvách (F/In1/B GND, In2 +3V3), 1,0 mm od hrany, 1,65 mm od stěny otvoru (kruh bez mědi ø 6,5 mm) |
| Ostrůvky | PASS: jen 2 malé plochy GND na B.Cu u U2.9 a U2.11, každá má vlastní prokov (107,9; 94,38 a 93,18) |

## Napájení a piny
| Kontrola | Výsledek |
|---|---|
| RT9080 | PASS: 1 VIN, 2 GND, 3 EN na +5V, 5 VOUT. Pin 4 je u verze bez N nezapojený a smí zůstat volný (DS str. 4). Vstup 1 µF + 100 nF, výstup 4,7 µF + 2× 100 nF, minimum 1 µF |
| D1 | PASS: katoda (pad 1) na +5V, anoda na GND, první za J1 (5,8 mm) |
| SAM-M10Q | PASS: VCC, V_IO a V_BCKP na 3,3 V (V_BCKP smí 1,65–3,6 V, jen bez zálohy = studený start). RESET_N, EXTINT, SDA, SCL volné, DS to dovoluje. SAFEBOOT_N jen na testovací plošce |
| TIMEPULSE | PASS: R2 1 MΩ na GND proti vnitřnímu pull-upu nejvýš 72 kΩ dá aspoň 3,08 V, práh je 2,24 V, safeboot se nespustí |
| QMC5883L | PASS podle obr. 6: VDD, VDDIO a S1 na 3,3 V, C7 220 nF mezi SETP a SETC, C8 4,7 µF na C1, C6 100 nF, piny 9 a 11 GND, NC volné |
| QMC5883P na stejných ploškách | PASS: 1 SCK, 2 VDD, 9/11 GND, 10 C1 (4,7 µF), 16 SDA; 3–8 a 12–15 nezapojené uvnitř, takže 3,3 V ani C7 nevadí |
| Pull-upy I2C | PASS: na GPS žádné, na FC R13/R14 2k2. Stejná hodnota je v zapojení v datasheetu |
| J1 ↔ FC J2 | PASS: 1 +5V, 2 GND, 3 GPS_RX, 4 GPS_TX, 5 SDA, 6 SCL na obou, stejný konektor, oba zespodu. Kabel **1:1**, zrcadlový by přivedl 5 V na SCL. Popis „+5V“ je u pinu 1 |

## Natočení kompasu
1. U2 je zespodu. Pady na desce: 1–4 vpravo (x 111,5), 9–12 vlevo (108,95), 13–16 nahoře (y 92,25), 5–8 dole (94,8).
2. DS QMC5883L obr. 2 a tab. 5: +X od pinů 13–16 k 5–8, +Y od 1–4 k 9–12, +Z ven z čipu. Na desce tedy X = dolů, Y = doleva, Z = k zemi.
3. Šipka `<- FWD` (F.Silk, natočení 0°) míří doleva, J1 dozadu. Vůči dronu: čip X = vlevo, čip Y = vpřed, čip Z = dolů.
4. Betaflight chce X vpřed, Y vlevo, Z nahoru, tj. `x = Y, y = X, z = −Z`. To je přesně `CW90_DEG_FLIP` (`boardalignment.c`). Ovladač `compass_qmc5883.c` osy nemění.
5. QMC5883P: +X od 9–12 k 1–4, +Y od 13–16 k 5–8 (Z bráno ven z čipu, jako pravotočivá soustava). Vychází `x = −X, y = Y, z = −Z` = `CW0_DEG_FLIP`.

Číselně (pole 20 µT vodorovně, 44 µT dolů; vyzkoušeno všech 8 nastavení, správné je vždy právě jedno):

| Čip | Předek | Správně | Kurz pro S / V / J / Z |
|---|---|---|---|
| **QMC5883L** | **podle šipky, J1 dozadu** | **`CW90FLIP`** | 0 / 90 / 180 / 270 |
| QMC5883L | k J1 | `CW270FLIP` | 0 / 90 / 180 / 270 |
| **QMC5883P** | **podle šipky, J1 dozadu** | **`CW0FLIP`** | 0 / 90 / 180 / 270 |
| QMC5883P | k J1 | `CW180FLIP` | 0 / 90 / 180 / 270 |

Nezávisle sedí doporučení Matek pro modul s QMC5883L (šipka dopředu CW270 Flip, dozadu CW90 Flip). `align_board_yaw` musí zůstat 0, přičítá se i ke kompasu.

## BOM, osazení, mechanika
- **BOM vs deska: PASS**, 17 součástek ve 13 řádcích, hodnoty i pouzdra sedí.
- **Sklad JLCPCB:** SAM-M10Q-00B C5443880 403 ks, RT9080-33GJ5 C841192 1 058 ks, SM06B-GHS-TB C133065 36 581 ks, GHR-06V-S C22465348 55 214 ks.
- **Otvory: PASS.** V kruhu ø 6 mm ani ø 7 mm (podložka M3) není žádná součástka, pad ani prokov. Nejblíž je pad D2.2 4,20 mm a C1.2 4,22 mm od středu, modul U1 11,7 mm.
- **Prokovy v padech:** žádné. **Pin 1:** U1 tečka, U2 trojúhelník, IC1 čárka, D1 pruh u katody, J1 „+5V“.
- **Zem pod modulem:** In1 pokrývá 99 % plochy pod U1, 12 GND prokovů.

## Neověřeno
- Chování QMC5883P na hardwaru a smysl jeho osy Z (obrázek v datasheetu je nejednoznačný).
- Skutečný náběh 3,3 V, příjem GPS, vůle vidlice J1 (jen z výkresu JST).
- Sklady TME, Mouser a LCSC mimo katalog JLCPCB; překlad firmwaru.
