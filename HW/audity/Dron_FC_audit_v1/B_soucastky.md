# Audit FC v1 – část B: součástky, piny, footprinty, BOM

Stav: 29. 12. 2026, deska `Dron.kicad_pcb` podle `audit_v1/data`. Jen čtení. Tabulka všech 49 řádků BOM je v `B_bom.csv`.

**Závěr:** žádný nález P0 ani P1. Piny všech IO a orientace pouzder sedí s datasheety, footprinty sedí. Problémy jsou v nákupu: BMP280 se už nevyrábí, krystal nemá v BOM konkrétní typ a náhrada „SS34“ nemá určené pouzdro.

## Nálezy

### FB-01 | P2 | POTVRZENO | BMP280 (U6) je ukončený díl
- **Místo:** `production/Dron_BOM.csv`, řádek U6; U6 na B.Cu, x 179,175 / y 81,6 mm.
- **Důkaz:** LCSC C83291 má v datech stránky `productCycle: stop_product`, sklad 0. JLCPCB C83291: 0 ks. DigiKey uvádí „Obsolete“, 0 ks (výsledek vyhledávače). Fórum Bosch: nedoporučuje se pro nové návrhy, BMP390 není pinově shodný. Sklad TME a Mouser: NEOVĚŘENO.
- **Dopad:** díl nemusí jít koupit u běžného prodejce. Na tržištích hrozí padělky. Bez barometru dron létá, chybí jen výška z tlaku.
- **Oprava (deska se nemění):** buď sehnat BMP280 (např. sejmout z modulu a předem na něm ověřit ID čipu 0x58), nebo osadit **Infineon DPS310 / DPS368** (DPS368XTSA1 = C3232508, JLCPCB 5041 ks). Čísla a názvy pinů 1–8 jsou stejné (GND, CSB, SDI, SCK, SDO, VDDIO, GND, VDD), pouzdro 2,0 × 2,5 mm, u DPS310 sedí i pohled shora (datasheet s. 5, obr. 1). SDO na GND dává také 0x76.
- **Pozor na firmware:** `SW/Betaflight/src/main/drivers/barometer` obsahuje jen ovladač BMP280. Pro DPS310 je nutné doplnit `barometer_dps310.*` z upstreamu a `USE_BARO_DPS310`. Funkce DPS368 s tímto ovladačem: NEOVĚŘENO.
- **Ověření:** po osazení musí I2C na 0x76 odpovědět a konfigurátor ukázat barometr.

### FB-02 | P2 | POTVRZENO (nejednoznačný BOM) | Náhrada „SS34“ existuje v různých pouzdrech
- **Místo:** BOM řádek D1, D2, D3; footprint `D_SMA`.
- **Důkaz:** v katalogu JLCPCB je SS34 v SMA (C8678), ale SS34-E3/57T (C13354) a SS34C v SMC, SS34B v SMB, SS34F v SMAF.
- **Dopad:** SMC/SMB se na pady SMA správně nevejde.
- **Oprava:** do BOM napsat „jen SMA (DO-214AC)“. Elektricky je SS34 v SMA rovnocenná: 40 V, 3 A, 0,55 V, 500 µA při 40 V.

### FB-03 | P2 | POTVRZENO (chybí typ), nabídka TME NEOVĚŘENO | Krystal Y1 nemá MPN
- **Místo:** BOM řádek Y1; Y1 F.Cu, C22/C23 = 18 pF.
- **Důkaz:** odkaz je jen hledání „8MHz 5032 12pF“. V indexu vyhledávače se z TME našel jen QT532G-8.000MDHK-T s CL **20 pF**, vyprodaný. Díl s 12 pF na TME nenalezen.
- **Dopad:** snadno se koupí jiná CL, nebo 4pinové pouzdro 5032, které na dva velké pady nepatří (pad by spojil dva vývody).
- **Oprava:** zapsat **ECS-80-12-30Q-DS-TR** (8 MHz, 12 pF, 100 Ω, 2 piny; C2450805, DigiKey) nebo G5308000123080 (C555577, 12 pF, 80 Ω). Podmínky: 2 piny, 5,0 × 3,2 mm, CL 12 pF, ESR do 200 Ω.
- **Výpočet (vlastní skript, `pcb-toolkit` není):** gm_crit = 4·ESR·(2πf)²·(C0+CL)²; STM32F405 má gm min. 5 mA/V a Gm_crit max. 1 mA/V (DS8626 rev 12, tab. 32, s. 103).

| ESR | C0 (předpoklad) | gm_crit | rezerva |
|---|---|---|---|
| 80 Ω | 7 pF | 0,29 mA/V | 17× |
| 100 Ω | 7 pF | 0,37 mA/V | 14× |
| 150 Ω | 7 pF | 0,55 mA/V | 9× |
| 400–500 Ω (typy 3225) | 7 pF | 1,46–1,82 mA/V | přes limit 1 mA/V |

- C22/C23 = 18 pF dávají 9 pF + parazitní 3–5 pF = 12–14 pF, tedy sedí k CL 12 pF. Krystal 20 pF by se posunul jen asi o desítky ppm (odhad), takže USB by fungovalo; je to chyba přesnosti, ne nefunkčnost.

### FB-04 | P2 | RIZIKO | STM32F405RGT6 (U2): sklad TME a klon
- **Důkaz:** snímky stránek TME ve vyhledávači ukazují 0 ks (asi 8,70 EUR); nejsou datované. JLCPCB C15742: 816 ks. DigiKey 5867 ks (snímek IT).
- **Dopad:** odkaz v BOM nemusí vést k dostupnému dílu. Při hledání se nabízí APM32F405RGT6 (C5290473), což je jiný čip; s tímto firmwarem neověřený.
- **Oprava:** díl zajistit před objednáním desky, kupovat jen STMicroelectronics.

### FB-05 | P3 | RIZIKO | Cívka L1 SRP7028A-6R8M: slabá dostupnost
- **Důkaz:** díl existuje a sedí (datasheet Bourns: 6,8 µH, Irms 4,5 A, Isat 8 A, pady 8,4 / 2,5 / 3,5 mm = footprint). JLCPCB C1331994: 0 ks; Bürklin 0 ks, 16 týdnů; RS ji má v nabídce. Na TME v indexu nenalezena.
- **Oprava:** RS/Mouser/DigiKey, případně SRP7028AA-6R8M (Isat 6 A). MDA7030-6R8M (C2847484, 6 A, 7,1 × 6,6 mm) má jiné rozměry, výkres vývodů NEOVĚŘENO.

### FB-06 | P2 | RIZIKO | Výška bzučáku a kondenzátor ESC proti USB-C
- **Místo:** BZ1 na B.Cu, střed 159,4 / 79,5 mm, Ø 12 mm, výška 9,5 mm. J4 u hrany x = 194,5 mm, střed y = 75,38 mm.
- **Důkaz:** po srovnání děr H1–H4 FC a ESC (posun 6,1 / −10,7 mm) leží pod BZ1 na ESC tranzistory Q15, Q17 a C58 (1206, až asi 1,8 mm). Předpoklad: FC je nad ESC stranou B dolů.
- Kondenzátor ESC C14 (Ø 12,5 mm, podle starší kontroly vysoký asi 20 mm) vychází v souřadnicích FC na x 194,8–207,3 / y 58,4–70,9 mm, tedy do výřezu desky vedle USB. Od hrany FC má asi 0,3 mm. Zástrčka USB-C široká 12,35 mm (největší rozměr, předpoklad) zabere y 69,2–81,6 mm: přesah asi 1,6 mm.
- **Dopad:** nízké sloupky = bzučák tlačí na ESC. S C14 nastojato nemusí jít zasunout USB kabel do složeného dronu.
- **Oprava:** mezera desek alespoň 12–13 mm; C14 položit naležato nebo vyvést mimo výřez; nebo nižší bzučák 6,5 mm (GMD12065YB-5V2700, C252937, stejná rozteč 7,6 mm).
- **Ověření:** 3D sestava obou desek se zástrčkou, nebo papírová maketa 1:1.

### FB-07 | P3 | RIZIKO | U4: odkaz v BOM vede na klon Akyga
- **Důkaz:** BOM uvádí MPN USBLC6-2SC6, odkaz je na `usblc6-2sc6-aks` (Akyga). Zapojení na desce sedí s datasheetem ST. Pinout klonu Akyga jsem v čitelné podobě nenašel: NEOVĚŘENO.
- **Oprava:** před pájením proměřit: 1–6 a 3–4 propojené, 2 = GND, 5 = VBUS.

### FB-08 | P3 | POTVRZENO | BOM není úplný nákupní seznam
- 22 řádků má místo MPN jen popis („0603 332k 1%“ apod.). Konkrétní typy jsou v `B_bom.csv`.
- Chybí anténa 2,4 GHz s IPEX jako samostatný řádek (je jen v poznámce U7), protikusy a kabely JST-GH 8p a 6p (1:1) a distanční sloupky.
- J4: zbývá 1 kus, žádná rezerva.
- XLSX má v součtu „Mimo BOM: TP1-8“, na desce je TP1–TP12.

### FB-09 | P3 | POTVRZENO | U7 a IC1 nemají courtyard
- **Důkaz:** oba footprinty mají prázdný courtyard, takže DRC u nich nehlídá překryv dílů.
- Ručně ověřeno: modul U7 zabírá 175,99–193,79 × 47,66–62,66 mm, hrana desky je na x = 194,5 mm; IC1 nemá v okolí kolizi. Dopad na tuto desku žádný.
- **Oprava:** doplnit courtyard při příští úpravě.

### FB-10 | P3 | RIZIKO | Ruční osazení U5, U6 a J4
- U5 (LGA-14) a U6 (LGA-8) mají pady jen pod pouzdrem: nutný horký vzduch nebo plotýnka a pasta. Pady U5 přesahují pouzdro jen minimálně, hrotem se spolehlivě nezapájí. U6 se nesmí mýt (otvor pro tlak).
- J4 USB4105-GF-A má kolíky 0,95 mm, deska 1,6 mm: kolíky neprojdou skrz a pájí se shora do drážek. Verze -120 má 1,20 mm.
- **Doporučení:** nejdřív strana s U5 horkým vzduchem, pak U6; objednat 2 ks U5.

## BOM proti schématu a desce: PASS
- 49 řádků, 87 označení, počty sedí, žádné duplicity. Schéma i deska mají shodně 104 položek.
- Mimo BOM jsou jen H1–H4, JP1, TP1–TP12 (v pořádku). Hodnoty a footprinty schéma = deska beze zbytku.
- R23 je DNP ve schématu, na desce i v BOM. XLSX má obsah řádků shodný s CSV, navíc jen součet.
- Zásoby z ovladače podle BOM ovladače a GPS stačí; 100 nF je nutné dokoupit (BOM to uvádí).

## Piny proti datasheetům

| Díl | Výsledek | Důkaz |
|---|---|---|
| U1 TPS54331D | PASS | datasheet s. 3: 1 BOOT, 2 VIN, 3 EN, 4 SS, 5 VSENSE, 6 COMP, 7 GND, 8 PH; strana B, směr číslování správný |
| U2 STM32F405RGT6 | PASS | datasheet s. 43, obr. 12, všech 64 pinů; VCAP1/2 = 2,2 µF |
| U3 W25Q128JVSIQ | PASS | s. 5; /WP a /HOLD na 3V3; pouzdro H 7,7–8,1 mm sedí na pady |
| U4 USBLC6-2SC6 | PASS (ST) | s. 1; klon viz FB-07 |
| U5 ICM-42688-P | PASS | s. 20: RESV 2, 3, 10, 11 smí na GND, 7 musí na GND = splněno; pin 9 (INT2) volný nevadí. Středy padů 1,165 / 0,915 mm proti 1,1625 / 0,9125 mm (s. 55) |
| U6 BMP280 | PASS | s. 34 a 39: shora po směru hodin; na straně B sedí. CSB = 3V3 (I2C), SDO = GND (0x76) |
| U7 E28-2G4M12SX | PASS | s. 5 manuálu: pohled shora, 1–7 vlevo, 8–14 vpravo, rozteč 1,27 mm, tělo 15,0 × 17,8 mm. Pady 8–14 posunuté o 0,02 mm, bez vlivu |
| IC1 RT9080 / AP2112K | PASS | oba 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT; volný pin 4 je u RT9080-33 správně (SNS má jen RT9080N) |
| Q1 BC847B | PASS | 1 B, 2 E, 3 C (standard SOT-23, datasheet se nepodařilo stáhnout) |
| D7 BAT54S | PASS | 1 GND, 2 +3V3, 3 signál (standard, datasheet se nepodařilo stáhnout) |
| D1–D3, D4, D10, LED | PASS | pad 1 = katoda: D1 na PH, D2/D3 na +5V_SYS, D4 na +BATT, D10 na BZ1+, LED K na GND |
| J1, J2 | PASS | pořadí sítí podle zadání; protikus na ESC/GPS řeší jiná část auditu |
| J3 | PASS | 3V3, SWCLK, GND, SWDIO, NRST; vrtání 1,0 mm |
| J4 USB4105 | PASS | výkres GCT B4: rozteče 8,64 / 4,18 / 3,68 / 5,78 mm, drážky 0,6 mm jsou v PTH.drl; čelo přesně na hraně x = 194,5 mm |
| Y1, BZ1 | PASS | Y1 bez polarity; BZ1 rozteč 7,6 mm, „+“ na R17 |

Všech 24 použitých standardních typů footprintů má pady shodné s knihovnou KiCad 10 (porovnáno skriptem). Vlastní jsou U1, U5, IC1 a U7, zkontrolované proti výkresům.

## Náhrady uvedené v BOM

| Náhrada | Existuje | Zaměnitelná |
|---|---|---|
| SS34 | ano | jen v pouzdru SMA (FB-02) |
| AP2112K-3.3TRG1 | ano, C51118 | ano, 600 mA, vstup max. 6 V |
| SRP7028A-6R8M | ano | je to přímo díl k footprintu (FB-05) |
| 47 µF 16 V X5R 1206 | ano, C338051 | ano |
| 4,7 µF 50 V X7R 1206 | ano, C132170 | ano |

## LCSC / JLCPCB
Skladem je skoro vše včetně U1, U2, U3, U5, U7, IC1 a pasivů. Chybí BMP280, SRP7028A-6R8M a originál JST SM08B (na ESC už je klon C42376901). Čísla a sklady jsou v `B_bom.csv`.

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| 100 nF u W25Q128 je asi 8,5 mm daleko | NEPLATÍ | C28 je 1,65 mm od pinu 8 (střed–střed, strana B) |
| Pull-down na PB2/BOOT1 | OTEVŘENO | U2.28 nemá síť; projeví se jen při BOOT0 = 1 (JP1) |
| AP2112K je pinově shodná náhrada | PLATÍ | oba datasheety |
| K 18 pF patří krystal CL 12 pF | PLATÍ | výpočet ve FB-03 |
| Krystal 8 MHz 12 pF koupit na TME | NEPOTVRZENO | FB-03 |
| Kompenzace TPS54331 | řeší jiná část auditu | R3/C6/C7 v BOM = schéma |

## NEOVĚŘENO
- Živé sklady a ceny TME a Mouser: stránky automat odmítají, ochranu jsem neobcházel. Údaje TME jsou nedatované snímky z vyhledávače.
- Odkaz AliExpress na E28. Životní cyklus ICM-42688-P (stránka TDK vrátila 503; zmínka o NRND je jen z druhotného zdroje).
- Datasheety BC847B, BAT54S, JST GH, SMA/SMF: nestaženy; footprinty ověřeny jen proti knihovně KiCad.
- Obrázky v PDF BMP280 nešly vykreslit, použit text a obr. 14/19 v textové podobě.

## Zdroje
- https://www.lcsc.com/product-detail/C83291.html
- https://community.bosch-sensortec.com/t5/MEMS-sensors-forum/BMP280-obsolete/m-p/50238
- https://www.digikey.com/en/products/detail/bosch-sensortec/BMP280/6136307
- https://www.zeuthen.desy.de/~sulanke/Projects/ICECUBE/mDOM/mainboard/datasheets/sensor_pressure_prec_Infineon-DPS310.pdf
- https://www.farnell.com/datasheets/2907623.pdf (SRP7028A)
- https://gct.co/files/drawings/usb4105.pdf
- https://www.diodes.com/assets/Datasheets/AP2112.pdf
- https://www.tme.eu/en/details/stm32f405rgt6/st-microcontrollers/stmicroelectronics/ (snímek)
- https://www.tme.eu/no/en/details/532g-8.000mdhk-t/smd-quartz-crystals/qst/qt532g-8-000mdhk-t/ (snímek)
- https://www.digikey.co.uk/en/products/detail/ecs-inc/ECS-80-12-30Q-DS-TR/10239111
- https://botland.store/buzzers-sound-generators/786-active-buzzer-with-generator-5v-12mm-tht-5904422366940.html
- katalog JLCPCB (API ze zadání), 29. 12. 2026 13:13–13:16
