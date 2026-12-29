# Audit GPS v1 – část B: součástky, piny, footprinty, BOM

Stav: 29. 12. 2026, deska `Dron_GPS.kicad_pcb` podle `audit_v1/data`. Jen čtení. Všech 13 řádků BOM je v `B_bom.csv`.

**Závěr:** žádný nález P0 ani P1. Piny U1, U2, IC1, Q1, D1, D2 a J1 sedí a footprinty taky. Hlavní problém je nákup kompasu QMC5883L. Deska i firmware ale podle dokumentace přijmou i novější QMC5883P, takže starší pokyn „nekupovat QMC5883P“ neplatí.

## Nálezy

### GB-01 | P2 | POTVRZENO (sklad 0 u JLCPCB) | QMC5883L (U2) se špatně shání, QMC5883P jde použít
- **Místo:** `production/Dron_GPS_BOM.csv`, řádek U2; U2 na B.Cu, x 110,225 / y 93,525 mm.
- **Důkaz, dostupnost:** JLCPCB C976032 i C192585: 0 ks. Jeden distributor (Amcore, jen výsledek vyhledávače) uvádí „Discontinued“. Oznámení výrobce QST jsem nenašel, konec výroby je tedy NEOVĚŘENO. QMC5883P má u JLCPCB také 0 ks (C2847467).
- **Důkaz, náhrada:** datasheet QMC5883P (13-52-19 rev. A, s. 6–9): stejné pouzdro LGA-16 3×3 mm, rozteč 0,5 mm, 1 SCK, 2 VDD, 9 a 11 GND, 10 C1 (4,7 µF), 16 SDA. Piny 3–8 a 12–15 jsou „Not connected“.
- Na desce jsou z těchto NC pinů zapojené 4 a 13 (+3V3) a 8 a 12 (C7). Podle datasheetu to nevadí; C7 se s verzí P nemusí osadit.
- **Firmware:** verze P má jinou adresu (0x2C místo 0x0D) i registry. Ovladač `compass_qmc5883.c` umí obě a `common_post.h` (ř. 222–227) z `USE_MAG_QMC5883` zapne L i P. Při automatické detekci se zkouší obě (`compass.c`, ř. 390–413).
- **Pozor, jiné osy:** P je proti L otočený o 90° kolem Z, takže potřebuje jiné `mag_align`. Směry v souřadnicích KiCadu (x doprava, y dolů, pohled na F.Cu):

| Čip | +X čipu | +Y čipu | Zdroj |
|---|---|---|---|
| QMC5883L | +y | −x | datasheet s. 4–5 |
| QMC5883P | +x | +y | datasheet s. 6, obr. 2 a 3 |

- U obou míří Z od desky na stranu B (u P odvozeno z pravotočivé soustavy). Ovladač P navíc zapisuje 0x06 do registru 0x29 (znaménka os), výsledný směr je proto nutné změřit.
- Se šipkou FWD na +x (GD-01) vychází pro L `CW270FLIP` (GD, kapitola Kompas) a pro P **`CW180FLIP`** (vlastní odvození z `boardalignment.c`, neověřeno na hardwaru).
- **Oprava (deska se nemění):** do BOM napsat „QMC5883L nebo QMC5883P“ a čip mít v ruce před objednáním. Rozlišení podle potisku: L má „D…/5883“, P má „HP/5883“.
- **Ověření:** po osazení musí na I2C odpovědět 0x0D (L) nebo 0x2C (P); potom otáčením zkontrolovat směr.

### GB-02 | P2 | RIZIKO | Náhrady LDO v BOM: piny sedí, náběh V_IO možná ne (sloučit s GA-01)
- **Místo:** BOM řádek IC1 (AP2112K-3.3TRG1, MIC5504-3.3YM5); U1.2 a U1.17.
- **Důkaz:** SAM-M10Q smí mít náběh V_IO nejrychleji 25 µs/V (datasheet s. 11), tedy aspoň 83 µs na 3,3 V. RT9080 naběhne podle grafu asi za 400 µs (datasheet s. 10). Hodnoty náhrad a rozbor jsou v GA-01.
- **Oprava:** koupit přímo RT9080-33GJ5 (C841192, 2274 ks). Náhradu jen po změření náběhu na TP `3V3`. Kabel J1 nepřipojovat pod napětím.

### GB-03 | P2 | RIZIKO | U1 a U2 nejdou zapájet hrotem a jsou na opačných stranách
- **Důkaz:** pady U1 končí 7,5 mm od středu, tělo 7,75 mm, takže jsou celé pod modulem. Pady U2 končí přesně na hraně pouzdra (1,5 mm). Datasheet QMC5883L s. 8 ruční pájení nedoporučuje.
- **Dopad:** nutná pasta a horký vzduch nebo plotýnka; hrozí studené spoje a posun dílů na druhé straně.
- **Oprava:** objednat šablonu (vrstvy pasty jsou v balíku). Nejdřív strana B s U2, naposled U1 (5,6 g) nahoře. Vlhkost: U1 je MSL 4, QMC5883L MSL 3.
- **Ověření:** před osazením U1 zkontrolovat I2C odpověď U2; po osazení proměřit zkraty 3V3–GND.

### GB-04 | P3 | POTVRZENO | V_BCKP (U1.3) je na +3V3, výrobce chce nechat volný
- **Důkaz:** integrační manuál UBX-22020019 R02, s. 57: bez záložního režimu nechat V_BCKP nezapojený. Na desce je na `+3V3_GPS`.
- Chybějící zálohu hodnotí i GA-03 (P2); tady jde jen o odchylku zapojení.
- **Dopad:** napětí je v mezích (1,65–3,6 V, datasheet s. 11), škodu výrobce neuvádí. Záloha nefunguje: s vypnutím 3V3 zmizí i V_BCKP a každý start je studený (typ. 23 s).
- **Oprava:** nechat, nebo při příští verzi pad odpojit či přidat vlastní zálohu.

### GB-05 | P3 | POTVRZENO | IC1 nemá courtyard
- DRC u něj nehlídá překryv. Ručně: obrys IC1 x 123,15–127,45 mm, C4 končí na 122,67 a C2 začíná na 128,04 mm; pady IC1 končí na y 72,67 a D1 začíná na 73,11 mm. Kolize není. Stejné jako FB-09 u FC.

### GB-06 | P3 | POTVRZENO | Drobnosti v BOM
- R1 nemá MPN (návrh 0603WAF1001T5E, C21190). MPN LED je zkrácené (LG Q396-PS-35).
- Chybí protikus a kabel JST-GH 6p 1:1 (stejné jako FB-08).
- U1 má „Koupit (TME)“, sklad TME se nepodařilo ověřit; jistější je JLCPCB/LCSC C5443880 (399 ks) nebo Mouser.

## BOM proti schématu a desce: PASS
- 13 řádků, 17 součástek, počty, hodnoty a pouzdra sedí. Žádný DNP. Mimo BOM je jen 5 testovacích bodů (3V3, G1, TX1, RX1, SAFEBOOT_N1).
- XLSX má řádky shodné s CSV, navíc jen součet.

## Piny proti datasheetům

| Díl | Výsledek | Důkaz |
|---|---|---|
| U1 SAM-M10Q, 20 pinů | PASS (V_BCKP viz GB-04) | datasheet s. 9–10. GND 1, 4, 5, 6, 10, 11, 15, 16, 20 = GND; 2 V_IO a 17 VCC = +3V3; 13 TXD = GPS_TX; 14 RXD = GPS_RX; 7 TIMEPULSE = Q1.G; 8 SAFEBOOT_N jen na TP; 9 SDA, 12 SCL, 18 RESET_N, 19 EXTINT volné, což výrobce dovoluje. Žádné reserved piny nemá |
| U2 QMC5883L, 16 pinů | PASS | s. 5 a 7: 1 SCL, 16 SDA, 2 VDD, 13 VDDIO a 4 S1 = +3V3, 9 a 11 GND, C7 220 nF mezi 8 a 12, C8 4,7 µF z 10 na GND, NC a DRDY volné |
| IC1 RT9080-33GJ5 | PASS | s. 4: 1 VIN, 2 GND, 3 EN = +5V, 5 VOUT. Pin 4 je u verze bez „N“ nezapojený, smí být volný (SNS má jen RT9080N) |
| AP2112K / MIC5504 | PASS / PASS z druhotného zdroje | AP2112K ověřen v auditu FC; MIC5504 (SOT-23-5): 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT z výtahu datasheetu ve vyhledávači, originál vrátil 403 |
| Q1 BSS138 | PASS | 1 G, 2 S = GND, 3 D = katoda LED; pořadí 1/2/3 podle standardu SOT-23 a symbolu |
| D1 SMF5V0A | PASS | pad 1 (katoda, pruh) = +5V, pad 2 = GND |
| D2 LED | PASS | pad 1 = K na Q1.D, pad 2 = A přes R1 na +3V3; potisk uzavřený u katody |
| J1 | PASS | 1 +5V, 2 GND, 3 GPS_RX, 4 GPS_TX, 5 SDA, 6 SCL; shodné s FC J2 v pořadí 1:1 |

## Footprinty

| Díl | Výsledek | Důkaz |
|---|---|---|
| U1 | PASS | shodné s manuálem s. 64–65: pady 1,8 × 1,5 mm, mezera 0,4 mm, vnější hrana 7,5 mm; maska +0,05 mm; pasta 4× 0,58 × 0,72 mm na pad. Masku i pastu tvoří samostatné tvary a v Gerberech jsou. Pin 1 vlevo nahoře |
| U2 | PASS | pady 0,30 × 0,45 mm, doporučeno 0,25 × 0,325 mm, rozteč 0,5 mm; větší pady jsou běžná úprava. Při pohledu na stranu B je pin 1 vlevo nahoře a čísla jdou proti směru hodin jako v datasheetu |
| IC1 | PASS | pady 1,25 × 0,65 mm, vnější rozměr 3,75 mm, mezera 1,25 mm; Richtek s. 19: 1,00 × 0,70, 3,60 a 1,60 mm. Delší pady ručnímu pájení pomáhají |
| ostatní | PASS | pady shodné s knihovnou KiCad 10 (skript). U1 a IC1 jsou jediné vlastní footprinty |

Výšky: U1 6,3 mm (max. 6,8), J1 asi 4,1–4,3 mm (údaj z katalogu), U2 max. 1,02 mm. Čelo J1 je na x 131,25 mm, tedy asi 0,75 mm od hrany desky.

## Obvod LED fixu: PASS
- **Start:** TIMEPULSE a SAFEBOOT_N sdílejí vnitřní pin; při startu nesmí být nízko (manuál s. 26). Vnitřní pull-up je nejvýš 72 kΩ (datasheet s. 12). S R2 = 1 MΩ zůstane 3,3 × 1000/1072 = 3,08 V, potřeba je 0,68 × 3,3 = 2,24 V. R2 tedy safeboot nespustí a hradlo Q1 je jen malá kapacita.
- **Spínání:** VGS(th) BSS138 je max. 1,5 V (onsemi), výstup má aspoň V_IO − 0,4 = 2,9 V. RDS(on) max. 6 Ω při 4,5 V, úbytek při 1 mA je zanedbatelný.
- **Proud:** (3,3 − asi 1,9 V) / 1 kΩ ≈ 1,4 mA (Vf při malém proudu je odhad). Slabší, uvnitř viditelné svícení.
- LED jen bliká podle časového pulzu. Že bliká až po zachycení družic, závisí na výchozím nastavení CFG-TP: NEOVĚŘENO. Při startu může krátce svítit kvůli pull-upu.

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| Piny SAM-M10Q, QMC5883L a RT9080 sedí s datasheety | PLATÍ | tabulka pinů |
| Koupit jen QMC5883L, ne QMC5883P | NEPLATÍ | GB-01, P sedí pinově a firmware ho umí; liší se osy |
| QMC5883L objednat přes LCSC | OTEVŘENO | u JLCPCB 0 ks, sklad LCSC se nepodařilo přečíst |
| AP2112K-3.3TRG1 je pinově shodná náhrada | PLATÍ, ale pozor na náběh | audit FC, GB-02 |
| Zdroj pro V_BCKP | OTEVŘENO, volitelné | GB-04 |
| 100 nF blíž k SAM-M10Q, značka pinu 1 u J1 | řeší jiné části auditu | |
| FC J2 ↔ GPS J1 sedí 1:1 | PLATÍ | porovnány sítě obou konektorů |

## NEOVĚŘENO
- Živé sklady a ceny TME (403), Mouser (bez odpovědi) a LCSC (stránka je neobsahuje).
- Konec výroby QMC5883L přímo od QST. Funkce QMC5883P na této desce (posouzeno jen z datasheetu a zdrojového kódu).
- Originální datasheet MIC5504, výkresy JST GH a SMF (footprinty jen proti knihovně KiCad).
- Výchozí nastavení TIMEPULSE.

## Zdroje
- https://content.u-blox.com/sites/default/files/documents/SAM-M10Q_IntegrationManual_UBX-22020019.pdf
- https://cdn-shop.adafruit.com/product-files/6388/C2847467.pdf (datasheet QMC5883P)
- https://www.onsemi.com/pdf/datasheet/bss138-d.pdf
- https://www.amcoreglobal.com/postdetail/qmc5883l-3-axis-magnetometer-sensor (jen výsledek vyhledávače)
- https://www.mouser.it/it/c/embedded-solutions/wireless-rf-modules/?q=sam-m10q (jen výsledek vyhledávače)
- datasheety v `HW/Dron_GPS/datasheets`; katalog JLCPCB (API ze zadání), 29. 12. 2026 13:42–13:46
