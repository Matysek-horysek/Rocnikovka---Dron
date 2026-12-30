# Dron_ESC – závěrečná kontrola před objednáním (audit v4)

**Datum:** 28. 12. 2026 | **Deska:** `HW\Dron_ESC\Dron_ESC.kicad_pcb`, uložena 19:16:12, sha256 `b23e67e3…` | **KiCad:** 10.0.1
**Účel:** školní prototyp, 4S LiPo, JLCPCB 6 vrstev, Standard PCBA. Neplatí pro sériovou výrobu.

> **Stav po opravě BOM (28. 12. 2026, po auditu):** v `production\Dron_ESC_BOM.csv` jsou opravené B-01 až B-04, B-06 až B-08, B-10, B-11 a název Q1–Q24 (B-12). Všech 39 řádků znovu ověřeno v katalogu JLCPCB (`data\bom_po_oprave.csv`): 38 sedí a je skladem na 5 desek, BOM má stejných 230 dílů jako CPL. **Zbývá B-05 (STM32G071KBU6N, sklad 0)** a kontrola rotací v náhledu (C-01), proto stále neobjednávat. Deska, CPL ani gerbery se neměnily. Schéma dál uvádí původní typy. Sloupec LCSC v `C_rotace_checklist.csv` má u D5, D7–D18, J1 a L1 stará čísla, cílový stav platí dál. Zbytek reportu popisuje stav před opravou.

## 1. Verdikt: NEVYRÁBĚT (NO-GO) s původním BOM

**Osazená deska by nefungovala.** V BOM jsou dvě špatná LCSC čísla s fatálním dopadem (R8 a R27/R51/R75/R99) a další položky jsou špatně nebo nejsou skladem.

**Samotná deska je v pořádku.** Gerbery, vrtání, ZIP i CPL přesně odpovídají aktuální desce, piny a footprinty sedí s datasheety a DRC i ERC mají 0 chyb. Kvůli blokátorům se nemusí měnit, stačí opravit `Dron_ESC_BOM.csv`.

**Verdikt se změní na PODMÍNĚNĚ PŘIPRAVENO, až:**
1. opravíš čísla v BOM podle kapitoly 3,
2. vyřešíš, odkud budou procesory STM32G071KBU6N (JLCPCB i LCSC mají 0 ks),
3. v náhledu JLCPCB projdeš rotace podle `C_rotace_checklist.csv`.

**Před objednáním ještě rozhodni o třech věcech, které po výrobě změnit nejde** (kapitola 5): prokovy u R4, Q7 a Q19, směr šipky FWD a jaký proud má deska vydržet trvale. Podle modelu **neunese trvale 30–35 A na všech čtyřech motorech**, jen jako špičku v řádu 5 s.

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 2 | špatné hodnoty rezistorů v BOM |
| P1 | 8 | 6× BOM a sklad, 1× rotace v CPL, 1× pořadí motorů ve firmwaru |
| P2 | 20 | kapitola 5 |
| P3 | – | v souborech agentů A–D |

## 2. Odpovědi na zadané body

| # | Otázka | Odpověď |
|---|---|---|
| 1 | P1 z v3 opravené? | Potisk **ano**. BOM **jen zčásti**: sloupce jsou vyplněné, ale část čísel je špatně. Zbytek P2 je v kapitole 6. |
| 2 | LCSC čísla | **Ne všechna.** 27 z 39 řádků sedí a je skladem, zbylých 12 je v kapitolách 3 a 5. |
| 3 | Odpovídá `production\` desce? | **Ano, všechny soubory.** Pozdější uložení desky výrobní data nezměnilo. |
| 4 | Rotace a polarity | CPL je surový export z KiCadu, u 37 z 53 polarizovaných dílů čekej v náhledu špatné natočení. Postup je v kapitole 7. |
| 5 | HW proti firmwaru | Piny MCU, DShot, telemetrie a děliče sedí. **Nesedí pořadí motorů a `ibata_scale`** (má být 200, je 250). |
| 6 | Napájení, silové cesty, footprinty | Zapojení, ochrany a footprinty v pořádku. Omezením je teplo a dvě úzká místa v mědi. |

## 3. P0 a P1

Všechny jsem po agentech znovu ověřil: čísla vlastním dotazem do katalogu JLCPCB (28. 12., 20:24–20:25, `data\overeni_lcsc_hlavni.csv`), zapojení v `data\pads.csv` a zdrojových souborech.

### Chyby v BOM a skladu

Řádky platí pro `HW\Dron_ESC\production\Dron_ESC_BOM.csv`. „Potřeba" počítá s 5 deskami.

| ID | Záv. | Řádek, díl | Číslo v BOM | Skutečnost | Náhrada | Sklad náhrady | Potřeba |
|---|---|---|---|---|---|---|---|
| B-01 | **P0** | 27, R8 | C25949 | 11,5 kΩ místo 115 kΩ | **C22783** (0603WAF1153T5E) | 56 625 | 5 |
| B-02 | **P0** | 29, R27 R51 R75 R99 | C25805 | 110 kΩ místo 1,1 kΩ | **C22764** (0603WAF1101T5E) | 103 078 | 20 |
| B-03 | P1 | 35, R7 | C23171 | 432 kΩ místo 68 kΩ | **C23231** (0603WAF6802T5E, Basic) | 661 612 | 5 |
| B-04 | P1 | 17, D7–D18 | C84852 | číslo v katalogu není | **C2991954** (BAT46WS, SOD-323) | 120 935 | 60 |
| B-05 | P1 | 22, U4 U6 U9 U11 | C529351 | správný díl, sklad 0 | **v katalogu žádná** | – | 20 |
| B-06 | P1 | 13, C12 C13 | C2835516 | správný díl, sklad 0 | **C6120020** (47 µF 25 V X5R 1210) | 27 195 | 10 |
| B-07 | P1 | 18, J1 | C265111 | správný díl, sklad 0 | **C42376901** (kompatibilní kopie) | 59 189 | 5 |
| B-08 | P1 | 21, L1 | C1330991 | správný díl, sklad 0 | **C2847487** (MDA7030-220M) | 1 253 | 5 |

**Dopady:**
- **B-01:** R8 je mezi `+10V_DRV` a `VSENSE`, R9 = 10 kΩ. Výstup bude 0,8 V × (1 + 11,5/10) = **1,72 V místo 10 V**. Nepoběží budiče ani 3,3 V.
- **B-02:** dělič středního bodu motoru bude mít poměr 0,909 místo 0,091. Komparátory nenajdou průchod nulou, takže se **neroztočí žádný motor**. Na pinech PA1/PA3 navíc vychází víc než povolené 4 V. Projeví se až po opravě R8, proto oprav obojí najednou.
- **B-03:** fázová rezerva 10V měniče klesne podle výpočtu z 63–70° na 14–21°, hrozí kmitání.
- **B-04:** bez diod nesepnou horní tranzistory.
- **B-05:** možnosti jsou předobjednávka přes JLCPCB (Global Sourcing / Parts Pre-order), nebo koupit jinde a připájet ručně (QFN na obou stranách desky, náročné). V druhém případě je vyřaď z BOM i CPL. **Nekupuj verzi bez N** (STM32G071K8U6 a podobné): na pinu 17 má PB2 místo PB15, kam vede `IN_WL`.

U R7, R8 a R27 nesedí ani MPN k číslu. V JLCPCB proto kontroluj **zobrazenou hodnotu**, ne jen zelené potvrzení.

### C-01, P1, RIZIKO: rotace v CPL
- **Místo:** `production\Dron_ESC_CPL.csv`, hlavně Q1–Q24, U2–U7, U9–U12, J1, D16, D18.
- **Důkaz:** úhly jsou přesně z KiCadu, knihovna JLCPCB má u těchto pouzder pin 1 jinde. Otočený MOSFET nebo procesor znamená zkrat.
- **Proč ne P0:** opravuje se v náhledu před zaplacením. Skutečný náhled jsme neviděli.
- **Co jsem ověřil:** polohu pinu 1 a katod jsem nezávisle spočítal z padů a u všech 55 dílů souhlasí s checklistem.

### D-01, P1, POTVRZENO: pořadí motorů v Betaflightu (výrobu neblokuje)
- **Místo:** `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h:125–131`.
- **Důkaz:** s kabelem 1:1 vede PC6→ESC2 (vpředu vpravo), PC7→ESC1 (vpředu vlevo), PC8→ESC3 (vzadu vlevo), PC9→ESC4 (vzadu vpravo). Betaflight chce 1 = vzadu vpravo, 2 = vpředu vpravo, 3 = vzadu vlevo, 4 = vpředu vlevo.
- **Správně:** **M1 = PC9, M2 = PC6, M3 = PC8, M4 = PC7.** Platí pro předek podle šipky na FC a ESC stranou F.Cu nahoru.
- **Dopad:** dron se při vzletu převrátí. Rada z `AUDIT_TODO.md` a v3 (M1 = C07, M2 = C06) je také špatně.
- Záměrné prohození DSH1/DSH2 je v pořádku, chyba je jen v konfiguraci.

## 4. Shoda `production\` s deskou: ANO

Porovnal jsem to vlastním exportem z kopie aktuální desky, nezávisle na agentovi C.

| Soubor | Výsledek |
|---|---|
| 13 gerberů + `.gbrjob` | 0 rozdílných řádků kromě data |
| PTH.drl, NPTH.drl | shodné (896 + 4 otvory) |
| `Dron_ESC_JLCPCB.zip` | shodný se složkou `gerbers\` |
| CPL | 230/230 dílů: pozice, úhel i strana |
| BOM | stejných 230 dílů jako CPL, chybná jsou jen LCSC čísla |

DRC: 0 chyb, 0 nepropojených, stejně i po přelití zón. Zbývají varování: 34× trasa mimo střed prokovu, 17× odlišný footprint (záměrně vypnutá pasta u DNP), 6× potisk, 55× rozdíl atributů proti schématu. ERC: 1 varování (symbol U2).

## 5. P2

### Rozhodnout před objednáním, později to nejde změnit

| ID | Nález | Doporučení |
|---|---|---|
| A-03 | **Trvalý proud omezuje teplo.** Model (±30 %, 4 motory, plný plyn, 25 °C): 8 A na motor bez proudění, 13 A se slabým ofukem, 18 A v proudu od vrtulí. Při 25 A vychází FET na 185 °C. | Jestli potřebuješ 30–35 A trvale, tato deska na to nestačí. Pro špičky v řádu 5 s ano. PWM nech na 24 kHz. |
| A-01 | **R4 je nejteplejší místo.** Pady nemají prokovy, první řada `+BATT_IN` je 0,85 mm za hranou padu, celý proud jde jen po B.Cu. Model: 130 °C za 8 s při 120 A. | Posunout prokovy až k hraně padů. |
| A-02 | **Q7 a Q19** nemají u drainu žádný prokov `+BATT` (Q3, Q9, Q15, Q21 jich mají 6). Proud jde krčkem 2,0 a 2,2 mm. | Přidat stejnou řadu 6 prokovů, pak DRC a nový export. |
| D-04 | **Šipka FWD na ESC** je o 90° jinak než na FC a montážní otvory nedovolí je srovnat. | Zvolit předek. Platí-li FC, otočit šipku na ESC nahoru. |
| A-05 | **U3 (3,3 V) je tepelně na hraně:** Tj asi 126 °C při okolí 60 °C, limit 125 °C. | Prokovy na GND u pinu 2, pin 4 na GND. Jinak hlídat teplotu při oživení. |

Bez těchto úprav desku pro první testy s malým proudem objednat jde. Pokud do ní ale sáhneš, udělej je najednou a znovu vyexportuj celou `production\`.

### BOM a nákup

| ID | Nález | Doporučení |
|---|---|---|
| B-12 | Q1–Q24: C148250 je **BSC028N06NS**, ne LS3 G. Stejný pinout, 60 V, 2,8 mΩ při 10 V, sklad 12 809. | Nechat C148250 a opravit název v BOM. Menší náboj hradla zkracuje vypínání. Původní LS3 G je C534316 (sklad 4 642, potřeba 120). |
| B-11 | C8: C1717 je pouzdro 0805, plošky jsou 0603. Hodnota sedí. | C96090 |
| B-10 | D5: C72043, sklad 0. Jen indikační LED. | C965804 |
| B-13 | R4: C4126121 je správně, ale skladem jen 17 ks. | Objednat brzy. |
| A-04 | C14 nemá nikde určené napětí ani typ. | Koupit **1000 µF, 35 V, low-ESR, 105 °C**, průměr 12,5 mm, rozteč 5 mm. |
| B-15 | Pokles kapacity X5R kondenzátorů s napětím není ověřen z křivek výrobce. | Změřit zvlnění při oživení. |

### Výroba

| ID | Nález | Doporučení |
|---|---|---|
| C-05 | Vnitřní měď 1 oz, zaplnění prokovů a barvu masky musíš zadat ručně. | Kapitola 7. |
| C-02 | 71 míst s mezerou 0,09–0,10 mm, limit JLCPCB je 0,09 mm. | Pro prototyp přijmout, nechat elektrický test. |
| C-03 | 7 dílů blíž než 2,5 mm od hrany (J1, R105, C1, U3, C9, C7, C12). | Okraje od JLCPCB, raději můstky než V-CUT. |
| C-04 | Deska 103 × 50 mm je pod minimem 70 × 70 mm pro Standard PCBA. | JLCPCB přidá okraje, objednávku to neblokuje. |

### Firmware, dokumentace a oživení

| ID | Nález | Doporučení |
|---|---|---|
| D-02, A-08 | `ibata_scale` je 250 (`config.h:147`), má být **200**: 0,2 mΩ × 1 mA/V × 100 kΩ = 20 mV/A. FC by ukázal jen 80 % proudu. Offset INA139 dělá ±1 A typ., ±7,5 A max. | Opravit na 200, zkalibrovat offset. Seznam všech zastaralých míst je v `D_firmware_dokumentace.md`, D-02. Rozsah je 165 A. |
| D-03 | `kontrola_pred_objednanim.md:86` radí přivést 10–12 V na TP9. **TP9 je teď `/DSH1`**, zničilo by to procesor U4. | Správně TP6 (shora) nebo TP3 (zdola). SWD: ESC1 TP10/11, ESC2 TP14/15, ESC3 TP18/19, ESC4 TP22/23. |
| A-07 | Napájení přes AUX +10V zpětně nabije C14 a dostane se i na FC. | Napájet přes J2 s proudovým limitem. |
| D-05 | Otočený kabel J1↔J1 pustí až 16,8 V na telemetrii všech procesorů. | Propípat 1–1 až 8–8. |
| A-06 | FET vypíná déle (330–440 ns) než dead-time budiče (100–200 ns). | V AM32 nesnižovat `DEAD_TIME` pod 60 (0,94 µs). |

## 6. Stav nálezů z v3

| v3 | Stav | Poznámka |
|---|---|---|
| 01 potisk (P1) | **OPRAVENO** | `+` u +BATT_IN a `-` u GND na obou stranách, M1–M4, U/V/W, značka 1 u J1, v2.0; vše i v gerberech |
| 02 BOM (P1) | **ČÁSTEČNĚ** | viz kapitola 3 |
| 03 stáří exportu | **UZAVŘENO** | data odpovídají desce |
| 04 PTH/NPTH, drl_map | **OPRAVENO** | |
| 05 pasta u DNP | **OPRAVENO** | |
| 06 rotace CPL | **OTEVŘENO** | C-01 |
| 07 fiducialy | **OPRAVENO** | měď 1,5 mm od středu; FID2 zůstal 3,69 mm od hrany, s okraji nevadí |
| 08 atributy schéma/PCB | OTEVŘENO | 54 varování, na výrobu bez vlivu |
| 09 EMC, zpětné cesty | NEOVĚŘENO | v této kontrole znovu nepočítáno, měřit při oživení |
| 10 plocha uzlu PH, C1/C2 | OTEVŘENO | zóna stále 56,6 mm² |
| 11 teplo U3, prokovy pod EP | OTEVŘENO | A-05 |
| 12 díly u hrany | OTEVŘENO | C-03 |
| 13 D13, D14 | OTEVŘENO | poloha beze změny, příště přesunout |
| 14 dead-time | nastavení AM32 | A-06 |
| 15 firmware | **OTEVŘENO** | `ibata_scale`; `UCPD1_STROBE` podle agenta D potřeba není; mapování motorů z v3 je špatně |
| 16–20 (P3) | převážně OTEVŘENO | kosmetika; ENIG a měď zadat ručně |

## 7. Objednávka JLCPCB

**Volby:** 6 vrstev, 1,6 mm, ENIG, vnější měď 1 oz, **vnitřní měď 1 oz** (výchozí je 0,5), **Epoxy Filled & Capped** (294 prokovů leží v otvorech masky), **zelená maska** (černá a bílá mají přísnější limit můstku), Standard PCBA z obou stran, okraje a fiducialy od JLCPCB. Zapnout elektrický test, *Confirm Production File* a *Confirm Parts Placement*.

**Náhled:** projdi `C_rotace_checklist.csv` řádek po řádku. Závazný je sloupec „CÍLOVÝ STAV V NÁHLEDU", úhel je jen pomůcka. Bottom je popsaný při pohledu na spodní stranu.

| Díly | Cílový stav |
|---|---|
| Q liché 1–11 (Top) | pin 1 vpravo nahoře, drain dole |
| Q liché 13–23 (Top) | pin 1 vlevo dole, drain nahoře |
| Q sudé 2–12 (Bottom) | pin 1 vlevo dole, drain nahoře |
| Q sudé 14–24 (Bottom) | pin 1 vpravo nahoře, drain dole |
| U4 (Top) | pin 1 vlevo nahoře |
| U5, U6, U7 (Top), U2, U11 (Bottom) | pin 1 vlevo dole |
| U1, U9, U12 (Bottom) | pin 1 vpravo dole |
| U3, U10 (Bottom) | pin 1 vpravo nahoře |
| D1 (Top) | katoda vpravo |
| D6, D10, D12 (Top), D2, D14 (Bottom) | katoda nahoře |
| D4, D5, D7, D9, D11 (Top), D15, D17 (Bottom) | katoda dole |
| D8, D13 (Top), D16, D18 (Bottom) | katoda vlevo |
| J1 (Top) | pin 1 vpravo, otvor pro kabel k horní hraně |
| L1, R4 (Bottom) | bez polarity, pady vlevo a vpravo |

## 8. Další postup

1. Opravit BOM podle kapitoly 3 a řádky C8, D5 a název Q1–Q24. Pak znovu dotázat všech 39 čísel, sklad se mění.
2. Zajistit STM32G071KBU6N.
3. Rozhodnout o A-01, A-02, A-05 a D-04. Při úpravě desky: přelít zóny, DRC, nový export celé `production\`.
4. Objednat podle kapitoly 7.
5. Mezitím opravit firmware (pořadí motorů, `ibata_scale = 200`) a řádek 86 v `kontrola_pred_objednanim.md`.

**První zapnutí:**
1. Bez napájení změřit zkraty +BATT, +10V, +3V3 a fází proti GND.
2. Zdroj 12 V do J2, limit asi 0,2 A, s C14, bez motorů a FC. Zkontrolovat 10 V (TP6), 3,3 V (TP4) a teplotu U3. **STOP**, pokud napětí nesedí nebo zdroj omezuje proud.
3. Přes SWD nahrát bootloader `AM32_G071_BOOTLOADER_PA6_64K_V20.hex` a firmware `AM32_AORC_PD_G071_2.22.hex`.
4. Osciloskopem ověřit dead-time a překmity, jeden motor bez vrtule, limit 2–3 A.
5. Jeden motor do 10 A na 30 s s termokamerou, pak čtyři do 40 A celkem. **STOP** při 90 °C na FETu nebo R4.
6. Špičky 100–120 A až nakonec, nejvýš 5 s.

## 9. Co je v pořádku

- **Piny:** U1–U3, 4× STM32 (varianta N), 4× FD6288Q, Q1–Q24, diody, J1 a J2 sedí s datasheety; footprinty sedí s výkresy.
- **AM32:** všechny čtyři kanály mají stejné zapojení a odpovídají `HARDWARE_GROUP_G0_G`. Vlastní target není nutný. LIN u FD6288Q není invertovaný.
- **Děliče napětí:** `TARGET_VOLTAGE_DIVIDER 110` a `vbat_scale 66` sedí.
- **Zdroje:** se správným R8 a R7 vychází 10,00 V a fázová rezerva 61–70°. Ochrany drží 29,2 V; u U2 je rezerva jen 0,8 V do limitu 30 V.
- **Měření proudu:** polarita i Kelvinovo připojení R4 v pořádku.
- **Fáze:** 23–25 prokovů, nejvýš 4,6 A na prokov při 35 A.

## 10. Neověřeno a omezení

- Skutečný náhled JLCPCB; korekce úhlu u U1, D4 a D5 je nejistá.
- Sklad STM32G071KBU6N mimo JLCPCB a LCSC.
- Tepelný model a hustota proudu nejsou potvrzené měřením.
- Běh AM32, obousměrný DShot, dead-time a překmity. Firmware se nepřekládal.
- Zatížitelnost konektoru baterie: XT60 je pro 100–120 A pravděpodobně málo, ověřit u výrobce.
- Pinout BSC028N06NS vychází z výsledku hledání a katalogu, ne přímo z PDF Infineonu.
- EMC a zpětné cesty signálů, SPICE simulace a porovnání se Saturn PCB se v tomto kole nedělaly. `pcb-toolkit` není k dispozici, výpočty jsou z vlastních skriptů (`A_vypocty.csv`).
- P0 a P1 jsem ověřil sám. P2 a položky „v pořádku" jsou převážně zjištění agentů; sám jsem zkontroloval A-01, A-02, B-10 až B-13 a výrobní data.

**Zdroje se nezměnily:** kontrolní součty všech souborů HW i SW jsou stejné jako na začátku. Přibyla jen složka `HW\audit_v4`.

**Podrobnosti:** `A_napajeni.md`, `A_vypocty.csv`, `A_hustota_proudu.png`, `B_soucastky.md`, `B_bom_lcsc.csv`, `C_vyroba.md`, `C_rotace_checklist.csv`, `D_firmware_dokumentace.md`, `D_piny_mcu.csv`, surová data v `data\`.
