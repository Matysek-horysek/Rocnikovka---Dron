# FC-A: deska Dron (FC), kontrola úprav, napájení, piny a BOM

Stav 29. 12. 2026, `HW/Dron/Dron.kicad_pcb` sha256 `56894d3e…`, commit `bb40af9` a pracovní schéma. Jen čtení, na hardwaru nic neměřeno. Souřadnice v mm (KiCad).

## 1. Závěr

**Bez P0 a P1, deska je elektricky v pořádku a jde objednat. Oprava masky pod IMU (FC-03) se ale neprovedla: v Gerberu je pořád 0,05 mm.** Doporučuji ji dodělat před objednáním, ostatní úpravy jsou správně.

## 2. Nálezy

| ID | Záv. | Stav | Místo | Důkaz | Dopad | Oprava a ověření |
|---|---|---|---|---|---|---|
| FCA-01 (FC-03) | P2 | POTVRZENO | U5 ICM-42688-P (160,21; 72,21), F.Mask | Změna přidala padům `solder_mask_margin 0`, pady U5 ale na F.Mask vůbec nejsou. Otvory kreslí 14 samostatných polygonů footprintu 0,69 × 0,45 a ty zůstaly. `production` F_Mask před úpravou i po ní: 10 můstků 0,05 a 4 můstky 0,095 mm. Limit JLCPCB je 0,10. | JLCPCB můstky nejspíš vynechá. Mezi pady 0,15 mm od sebe pak nebude maska a pod LGA snáz vznikne neviditelný zkrat. IMU je pro let nutné. | Ve footprintu U5 smazat 14 polygonů na F.Mask a padům zapnout vrstvu F.Mask (rozšíření 0 už mají). Znovu nalít zóny, DRC, export `production`. **Vyzkoušeno na kopii: můstky 0,15 a 0,195 mm.** |
| FCA-02 | P2 | POTVRZENO | `HW/Dron/FC_Core.kicad_sch`, U2.28 | Necommitovaná změna není jen přesun: v commitu `bb40af9` je U2.28 (PB2) nezapojený, v pracovní verzi je na GND. DRC desky proti schématu z commitu hlásí `net_conflict` na U2.28. Pracovní verze: 0 rozdílů. | Verze v gitu neodpovídá desce. Kdo z ní aktualizuje desku, propojení PB2 zruší. Výrobu to neovlivní. | Schéma commitnout. Ověřit DRC s paritou na čistém checkoutu. |
| FCA-03 (FB-01) | P2 | POTVRZENO | U6 BMP280 | JLCPCB C83291: 0 ks. DPS310: 0 ks. DPS368XTSA1 (C3232508): 5 037 ks, ve firmwaru ale není ovladač (složka `barometer` má jen BMP280). | Barometr nepůjde běžně koupit. Dron létá i bez něj. | Podle `PLAN_OPRAV.md` zatím neosazovat. Desku to nemění. |
| FCA-04 | P3 | POTVRZENO | DSH3/DSH4 na B.Cu (174,9; 66,1), DSH1/DSH2 vedle | Kvůli novému GND prokovu u C29 se cesty posunuly: DSH3–DSH4 z 0,163 na **0,090 mm** (asi 2,5 mm délky), DSH1–DSH2 na 0,120 mm. | Přesně na limitu výroby (0,09). Na signál vliv nemá. | Při úpravě FCA-01 rozestoupit na 0,127 a víc. Jinak stačí elektrický test. |
| FCA-05 | P3 | POTVRZENO | +5V, In2.Cu (145,35; 65,3) | Zbytek cesty 0,05 mm, jediné varování DRC. Přečnívá 0,035 mm, plocha 0,008 mm². Cesta je v tom místě spojitá. | Žádný. | Smazat při další úpravě. |
| FCA-06 | P3 | RIZIKO | H1–H4 | Měď končí 3,25 mm od středu, u H3 je +5V na 3,57 mm. Kovová podložka M3 o Ø 7 mm má poloměr 3,5 a v otvoru má vůli. | Velká podložka by ležela na masce nad GND a u H3 až u +5V. | Podložky nejvýš Ø 6 mm, nebo nylon. |
| FCA-07 | P3 | POTVRZENO | Logo, B.Silkscreen (147; 57,5) | 1,4 z 25 mm² kresby je užší než 0,15 mm. Nezasahuje do padů. Leží přes několik prokovů krytých maskou. | Jemné detaily se nemusí vytisknout. | Nic. |

## 3. Rozdíl desky proti stavu před úpravami

Součástky, polohy, rotace a hodnoty beze změny (104 dílů), navíc jen logo. Pady: jediná změna je síť U2.28. Obrys i pravidla `.kicad_dru` stejné. Cesty 784 → 788, prokovy 178 → 181.

| Úprava | Výsledek | Důkaz |
|---|---|---|
| FC-01, +5V od H3 | PASS | 3 prokovy z x = 144,4 na 145,35. Nejbližší +5V: vnější vrstvy 3,57 mm (dřív 2,62), In2 3,47 mm |
| Zákaz mědi H1–H4 | PASS | clearance 1,65 mm v padech otvorů, tedy Ø 6,5 mm na všech 4 vrstvách |
| FC-05, šipka FWD | PASS | hrot (163,1; 45), míří doleva. Sedí s `GYRO_1_ALIGN CW180_DEG` a komentářem v `config.h` |
| FD-02, PB2 na GND | PASS | U2.28 → 0,3 mm → prokov (160,95; 63,05). Datasheet str. 52: pin 28 = PB2/BOOT1 |
| FC-03, maska U5 | **NEPROVEDENO** | FCA-01 |
| FA-04, zem rádia | PASS | nejbližší GND prokov, viz níže |
| FA-05, VSSA | PASS | U2.12: 3,45 → 1,65 mm, prokov (155,8; 60,8) a plocha GND místo 7 mm cesty |
| LORA_BUSY, LORA_DIO1 | PASS | BUSY má jen posunutý prokov, DIO1 o 2 prokovy méně, celé na F.Cu |
| Logo | PASS | `board_only`, mimo BOM a osazení, parita se nehlásí |

Nejbližší měď od středu otvoru (mm):

| Otvor | F.Cu | In1 | In2 | B.Cu | Druhá nejbližší síť |
|---|---|---|---|---|---|
| H1 | GND 3,25 | GND 3,25 | +3V3 3,25 | GND 3,25 | GND 3,79 (In2), TX2 5,72 (F) |
| H2 | GND 3,25 | GND 3,25 | +3V3 3,25 | GND 3,25 | GND 4,71 (In2), DSH1 6,86 (B) |
| H3 | GND 3,25 | GND 3,25 | +3V3 3,25 | GND 3,25 | +5V 3,47 (In2) a 3,57 (F, In1, B), +5V_SYS 3,79 (F) |
| H4 | GND 3,25 | GND 3,25 | +3V3 3,25 | GND 3,25 | GND 3,77 (In2), +5V_SYS 7,01 (B) |

Vzdálenost padu k GND prokovu (střed–střed): C33.2 7,63 → 1,49; C29.2 6,59 → 1,04; U7.2 4,99 → 2,14; U7.7 5,12 → 2,09 mm. Všech 13 nových nebo posunutých GND prokovů je spojeno na F.Cu, In1 i B.Cu, od cizí mědi mají aspoň 0,20 mm a žádný není v padu.

**Schéma:** netlist pracovní verze proti `bb40af9` se liší jen v U2.28 → GND. R13 (SCL–+3V3), R14 (SDA–+3V3), TP6 a TP7 beze změny. Všechny pady desky mají stejnou síť jako schéma.

## 4. Napájení: PASS

- **TPS54331D:** výstup 4,96 V (4,71–5,22 V s tolerancemi). UVLO start 7,0 V, vypnutí 6,0 V. EN 3,1 V při 16,8 V. Zvlnění cívky 0,90 A. Piny 1–8 sedí s datasheetem (str. 3).
- **Kompenzace:** vlastní přepočet s C 54 µF dává přechod asi 15 kHz a rezervu asi 63°, shodně se starým auditem. Měnit ji není nutné.
- **+5V po In2:** síť má na In2 70,6 mm, hlavní cesta 0,762 mm z toho 54,6 mm. Nový konec na F.Cu má 0,3 mm (dřív 0,508) a délku 2 mm.

| Část | Proud při +10 K | Odpor |
|---|---|---|
| In2 0,762 mm, měď 0,5 oz | 0,59 A | 69 mΩ |
| In2 0,762 mm, měď 1 oz | 0,98 A | 35 mΩ |
| F.Cu 0,3 mm | 1,00 A | 3,4 mΩ |
| 1 prokov 0,3 mm | 0,71 A | 1,6 mΩ |

  Odhad odběru je 0,2–0,35 A, s přijímačem na TP9 do 0,6 A (starý audit). Úbytek při 0,6 A je 24 mV (1 oz) nebo 44 mV (0,5 oz). Stačí i vnitřní měď 0,5 oz.
- **RT9080 3,3 V:** rezerva nad 3,3 V asi 1,3 V z baterie a 1,0 V z USB 4,75 V, úbytek čipu je 0,31 V při 600 mA (str. 1). Ztráta asi 0,24 W při 190 mA. VIN max. 5,5 V dodrženo.
- **OR-ování:** D3 (+5V) a D2 (+5V_USB) mají katody na +5V_SYS, zpětný proud do USB ani do měniče neteče.
- **VDDA:** FB1 → C18 1 µF, C19 100 nF → U2.13, zem VSSA nově 1,65 mm od prokovu.

## 5. Piny a BOM

- **Piny PASS:** U2.10/11/12/28 (datasheet str. 50–52), U1, U5 (str. 20: 2, 3, 10, 11 smí na GND, 7 musí), U7 1–14 (str. 6), IC1. U5.9 zůstává volný (FD-08, P3).
- **BOM z 13. 12. platí:** 49 řádků, 87 dílů, hodnoty a pouzdra sedí. Mimo BOM jen H1–H4, JP1, TP1–TP12. Úpravy žádný díl nezměnily.
- **Y1:** v BOM pořád bez typu. Koupit C555577 (638 ks) nebo C2450805 (91 ks), obojí 12 pF, 5032, 2 piny.
- **Sklad JLCPCB 29. 12.:** STM32F405RGT6 C15742 875 ks, ICM-42688-P C1850418 2 290 ks, TPS54331DR C9865, AP2112K C51118 a SS34 SMA C8678 dost. L1 SRP7028A-6R8M 0 ks. Pozor na „ICM-42688-P(TOKMAS)“ C54308212, je od jiného výrobce.

## 6. Co zůstává ze starého auditu

| Stav | Položky |
|---|---|
| **Hotovo** | FC-01, FC-05, FD-02, FA-04, FA-05, FC-07 (oddělené PTH/NPTH), FC-09 (`drl_map` ze ZIPu pryč), FD-01 a FD-04 (`config.h`) |
| **Neopraveno, i když mělo být** | FC-03 |
| **Vědomě ponecháno** | FC-02 (0,09 mm u SPI3 a IMU_INT/BUZZER; NRST a VDDA proti GND už zmizely), FA-03 a FD-06 (měnič pod rádiem) |
| **Řeší se postupem** | FA-01 (nepřivádět napětí na J3.1), FA-02 (pojistka 1–1,5 A v kabelu J1), FD-03 (před DFU odpojit J2), FD-05 (`ibata_offset` na zahřáté desce), FC-04 a FB-06 (C14 z ESC naležato, mezera desek 12–13 mm), FC-06 (šablona, pasta, horký vzduch), FB-02 (SS34 jen SMA), FB-03, FB-04 |
| **P3 beze změny** | FC-08 (maska U1 a IC1), FC-11 (popisek R19 přes „5V“ a „GND“), FC-12, FC-13, FB-09 |

## 7. Neověřeno

- Skutečný odběr, úbytky, teploty, zvlnění a chování smyčky měniče: jen výpočet.
- Kapacita C8 a C9 při 5 V, v BOM není konkrétní typ.
- Zda JLCPCB můstky 0,05 mm opravdu vynechá, nic se nenahrávalo.
- Sklady TME a Mouser. Překlad firmwaru.
- Délky, souběhy a rušení signálů nebyly v tomto rozsahu.
