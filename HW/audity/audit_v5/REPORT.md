# Dron_ESC – kontrola po úpravách (audit v5)

**Datum:** 28. 12. 2026 | **Deska:** `HW\Dron_ESC\Dron_ESC.kicad_pcb`, uložena 21:35:11, sha256 `944dba62…` (commit `ce8b615`) | **KiCad:** 10.0.1
**Účel:** školní prototyp, 4S LiPo, JLCPCB 6 vrstev, Standard PCBA. Ručně se pájí J2, C14 a čtyři STM32. Neplatí pro sériovou výrobu.

> **Stav po opravě souborů (28. 12. 2026, po auditu):** z `production\Dron_ESC_BOM.csv` a `Dron_ESC_CPL.csv` jsou vyřazené U4, U6, U9 a U11 (C-12), oba soubory mají stejných 226 dílů. V `config.h` je zapnutý DShot burst a volby DMA jsou bez kolize (D5-01), nepřeloženo a nevyzkoušeno. Deska, gerbery ani ZIP se neměnily, A-14 (Q6) zůstává. Zbytek reportu popisuje stav před opravou.

## 1. Verdikt: PODMÍNĚNĚ PŘIPRAVENO

Na desce ani ve výrobních datech není žádná chyba, která by bránila objednávce. Chyby v BOM z minula jsou opravené, `production\` přesně odpovídá aktuální desce a úpravy nic nerozbily.

**Objednat můžeš, až splníš tyto čtyři podmínky:**
1. **Sežeň procesory STM32G071KBU6N** dřív, než zaplatíš desky. Jsou skoro všude vyprodané (B5-01).
2. **Vyřaď U4, U6, U9 a U11 z BOM i CPL.** Teď tam pořád jsou (C-12).
3. **Zadej ručně volby objednávky:** vnitřní měď 1 oz, ENIG, Epoxy Filled & Capped, zelená maska (C-05).
4. **Projdi rotace v náhledu** podle `C_rotace_checklist.csv` (C-01).

**Doporučuji předtím opravit ještě Q6 (A-14).** Je to malá úprava mědi, po výrobě už ji udělat nejde. Objednávku ale neblokuje.

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 0 | – |
| P1 | 3 | nákup STM32, rotace v náhledu, DShot ve firmwaru FC (výrobu ESC neblokuje) |
| P2 | 22 | kapitola 4 |
| P3 | – | v souborech agentů A–D |

## 2. Odpovědi na zadané body

| # | Otázka | Odpověď |
|---|---|---|
| 1 | Co zbylo z minula? | Obě P0 i všechny chyby v BOM jsou opravené. Zbývá sklad STM32 a rotace. Podrobně v kapitole 5. |
| 2 | LCSC čísla | **38 z 39 řádků sedí a je skladem.** Zbylý je STM32 (0 ks), který pájíš sám. |
| 3 | Odpovídá `production\` desce? | **Ano, všechny soubory.** |
| 4 | Rotace a polarity | CPL má dál surové úhly z KiCadu. V náhledu čekej špatné natočení asi u 33 dílů. |
| 5 | HW proti firmwaru | Piny, pořadí motorů, gyro i `ibata_scale` **sedí**. Nově nalezená chyba: DShot se ve výchozím nastavení nespustí. |
| 6 | Napájení a footprinty | V pořádku. Trvalý proud dál omezuje teplo a Q6 má slabé připojení na zem. |

## 3. P1

Všechny tři jsem po agentech ověřil sám.

### B5-01, RIZIKO: STM32G071KBU6N je těžké sehnat
- **Potřeba:** 4 ks na desku, tedy 20 ks na 5 desek, plus rezerva na nepovedené pájení.
- **Důkaz:** JLCPCB hlásí 0 ks (vlastní dotaz 28. 12., 22:02). Agent B našel nulu i u LCSC, DigiKey a ST. Vyhledávač FindChips uvádí **4 142 ks u Farnellu**, stránku Farnellu se ale nepodařilo otevřít.
- **Dopad:** bez procesorů jsou desky k ničemu.
- **Oprava:** nejdřív koupit procesory, potom objednat desky. **Označení musí končit na N.** Verze bez N (třeba C724237) má na pinu 17 jiný vývod a nebude fungovat.

### C-01, RIZIKO: rotace v CPL
- **Místo:** `production\Dron_ESC_CPL.csv`, hlavně Q1–Q24, U2, U3, U5, U7, U10, U12, D16, D18 a J1. Nejisté jsou U1, D4 a J1.
- **Důkaz:** úhly jsou beze změny z KiCadu, knihovna JLCPCB má u těchto pouzder pin 1 jinde.
- **Dopad:** otočený MOSFET nebo budič znamená zkrat.
- **Proč to nebrání objednávce:** řeší se v náhledu před zaplacením. Značky pinu 1 na potisku jsou správně.
- **Co jsem ověřil:** polohu pinu 1 a katod jsem spočítal z padů vlastním skriptem, s checklistem souhlasí 55 z 55 dílů.

### D5-01, POTVRZENO: DShot se ve výchozím nastavení nespustí (firmware FC)
- **Místo:** `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h:134–138`.
- **Důkaz:** kanály 1, 2 a 3 časovače TIM8 mají na volbě 0 stejný DMA stream (`dma_reqmap_mcu.c:1077–1079`). Druhý motor ho nedostane a `dshot_dpwm.c` pak vypne všechny. Bitbang, který by to obešel, je na F4 ve výchozím stavu vypnutý.
- **Dopad:** netočí se žádný motor a přes FC nejde nastavit ani AM32. Chyba je starší než tvoje poslední úpravy, v4 ji přehlédl.
- **Oprava:** do `config.h` přidat `#define DEFAULT_DSHOT_BURST DSHOT_DMAR_ON`. Bez překladu stačí v CLI Betaflightu `set dshot_burst = ON` a `save`.
- **Ověření:** `dma show` a záložka Motors, bez vrtulí. Oprava zatím není přeložená ani vyzkoušená.

## 4. P2

### Zvážit před objednáním, později to nejde změnit

| ID | Nález | Doporučení |
|---|---|---|
| **A-14** (nový) | **Q6 (ESC1, fáze W) má source na zemi jen přes jeden můstek 0,5 mm.** Místo: B.Cu, x 165,7–166,2, y 45,5–45,9 mm. Ostatních 11 dolních tranzistorů tam má široké trasy, Q6 žádnou. Ověřeno, viz `A_Q6_krcek.png`. Nepřepálí se (výpočet: 3–8 K při 35 A), ale celá fáze visí na jednom můstku. Bylo to tak už ve v4. | Natáhnout GND měď přes Q6.1–Q6.3 k prokovům jako u Q4. Pak přelít zóny, DRC a nový export celé `production\`. |
| A-05 | U3 (3,3 V) je tepelně pořád na hraně: asi 126 °C při okolí 60 °C, limit 125 °C. Prokovy pomohly o 5 K. | Při úpravě Q6 připojit i U3.4 na GND. Jinak měřit teplotu při oživení. |
| A-03 | Trvalý proud omezuje teplo: podle modelu (±30 %) asi 8 A na motor v klidu, 13 A se slabým ofukem, 18 A v proudu od vrtulí. 30–35 A jen krátce, asi 5 s. | Pro prototyp přijmout, zajistit ofuk. |
| A-01 | R4: prokovy blíž pomohly o 13–15 %. Celý proud jde ale dál přes 8 mm spodní mědi. | Pro prototyp nechat, hlídat teplotu R4. |

### Objednávka a nákup

| ID | Nález | Doporučení |
|---|---|---|
| C-12 | STM32 jsou v BOM (řádek 22) i CPL (4 řádky). JLCPCB ohlásí nedostatek a nabídne náhradu, třeba nevhodnou verzi bez N. | Smazat z obou souborů, zbude 226 dílů. Gerbery neměnit. |
| B5-03 | Plošky pro STM32 přijdou bez cínu. JLCPCB dělá otvory v šabloně jen pro osazované díly. | Mít vlastní pastu a tavidlo. |
| C-05, A-15 | Volby objednávky se do souborů neukládají. V otvorech masky leží 304 prokovů, nově i v ploškách Q7 a Q19. Bez zaplnění by odsály pájku. | Kapitola 6. |
| B5-04 | Bočník R4 (C4126121): skladem jen 17 ks. | Objednat brzy. |
| A-04 | C14 má hodnotu i napětí, chybí konkrétní typ. Zvlnění při 15 A na motor je 6–7 A, běžný díl snese 2–3 A. | Například Nichicon UHW1V102MHD nebo Panasonic EEUFR1V102. |
| B-15 | Pokles kapacity keramických kondenzátorů s napětím není doložený. | Změřit zvlnění při oživení. |
| B5-05 | Schéma nemá LCSC čísla. Příští BOM vygenerovaný z KiCadu by byl bez nich. | Teď nevadí, používej současný `Dron_ESC_BOM.csv`. |
| C-02 | 72 míst s mezerou 0,09–0,10 mm (v4: 71), limit je 0,09 mm. | Přijmout, nechat elektrický test. |
| C-03 | 8 dílů blíž než 2,5 mm od hrany: J1, R105, C1, U3, C9, C7, C12 a nově R104. | Okraje od JLCPCB, raději můstky než V-CUT. |
| C-04 | Deska 103 × 50 mm je menší než 70 × 70 mm pro Standard PCBA. | Zvolit okraje od JLCPCB. |

### Firmware, dokumentace a oživení

| ID | Nález | Doporučení |
|---|---|---|
| D5-02 | Po nahrání AM32 přes SWD bude ESC vypadat mrtvě, dokud se neuloží nastavení. Snadno se to splete se špatně zapájeným procesorem. | Uložit výchozí nastavení v AM32 konfigurátoru přes FC. Nejdřív opravit D5-01. |
| D5-03 | Šipka FWD na desce **FC** pořád míří nahoru, firmware počítá s letem doleva. | Otočit ji před objednáním FC. |
| D5-04 | Napájet 3,3 V přímo do TP4 překračuje limit U3. | Programovat při 12 V na J2, limit 0,2 A. TP4 jen k měření. |
| D5-05 | Čísla M1–M4 na potisku nejsou čísla motorů v Betaflightu. | Potisk M1/M2/M3/M4 = Betaflight 2/1/4/3. |
| D-02 | `problemy_HW_vs_dokumentace.md:97–99` radí při jiném bočníku změnit R4. R4 je dnes hlavní bočník. | Text opravit. Další zastaralá místa jsou v `D_firmware_dokumentace.md`, kap. 4. |
| D-05 | Otočený kabel J1 by pustil napětí baterie na signály. | Propípat 1–1 až 8–8. |
| A-07 | Napájení přes AUX 10 V nabije zpětně i C14 a FC. | Napájet přes J2, FC odpojený. |
| A-08 | Měření proudu má posun ±1 A typ., nejvýš ±7,5 A. | Zkalibrovat `ibata_offset`. |

## 5. Stav nálezů z v4

| v4 | Stav | Poznámka |
|---|---|---|
| B-01 R8, B-02 R27/R51/R75/R99 (P0) | **OPRAVENO** | 115 kΩ a 1,1 kΩ, znovu ověřeno v katalogu |
| B-03, B-04, B-06, B-07, B-08, B-10, B-11, B-12 | **OPRAVENO** | piny BSC028N06NS teď ověřené přímo z PDF Infineonu |
| B-05 STM32 | OTEVŘENO | pájíš sám, zbývá nákup a vyřazení |
| B-13 sklad R4, B-15 | OTEVŘENO | |
| C-01 rotace | OTEVŘENO | dělá se v náhledu |
| C-02, C-03, C-04, C-05 | OTEVŘENO | vlastnosti desky a volby objednávky |
| D-01 pořadí motorů | **OPRAVENO** | M1 = PC6, M2 = PC7, M3 = PC9, M4 = PC8 platí pro let doleva. Tabulka ve v4 platila pro let nahoru, **už ji nepoužívej.** |
| D-02 `ibata_scale` | **OPRAVENO ve firmwaru** | 200; staré hodnoty zůstaly v jednom dokumentu |
| D-03 testovací body | **OPRAVENO** | sedí všechny |
| D-04 šipka FWD | ČÁSTEČNĚ | ESC ano, FC ne |
| D-05 kabel | OTEVŘENO | propípat hotový kabel |
| A-01, A-04, A-05 | ČÁSTEČNĚ | kapitola 4 |
| A-02 Q7, Q19 | **OPRAVENO** | prokovy v ploškách: Q7 6, Q19 4; úbytek klesl z 45 na 12 mV a z 55 na 23 mV |
| A-03, A-07, A-08 | OTEVŘENO | |
| A-06 dead-time | **OPRAVENO** výměnou tranzistoru | vypnutí nejvýš asi 154 ns, AM32 má 940 ns |

## 6. Objednávka JLCPCB

**Volby:** 6 vrstev, 1,6 mm, ENIG, vnější měď 1 oz, **vnitřní měď 1 oz**, **Epoxy Filled & Capped**, zelená maska, Standard PCBA z obou stran, okraje a fiducialy od JLCPCB, elektrický test, *Confirm Production File* a *Confirm Parts Placement*.

**Soubory:** v kopii BOM smaž řádek `STM32G071KBU6N`, v kopii CPL řádky U4, U6, U9 a U11. Oba soubory pak mají 226 dílů.

**Náhled:** jdi podle `C_rotace_checklist.csv`. Závazný je sloupec „CÍLOVÝ STAV V NÁHLEDU". Spodní strana je popsaná při pohledu zespodu.

| Díly | Cílový stav |
|---|---|
| Q liché 1–11 (Top) | pin 1 vpravo nahoře, drain dole |
| Q liché 13–23 (Top) | pin 1 vlevo dole, drain nahoře |
| Q sudé 2–12 (Bottom) | pin 1 vlevo dole, drain nahoře |
| Q sudé 14–24 (Bottom) | pin 1 vpravo nahoře, drain dole |
| U5, U7 (Top), U2 (Bottom) | pin 1 vlevo dole |
| U1, U12 (Bottom) | pin 1 vpravo dole |
| U3, U10 (Bottom) | pin 1 vpravo nahoře |
| D1 (Top) | katoda vpravo |
| D6, D10, D12 (Top), D2, D14 (Bottom) | katoda nahoře |
| D4, D5, D7, D9, D11 (Top), D15, D17 (Bottom) | katoda dole |
| D8, D13 (Top), D16, D18 (Bottom) | katoda vlevo |
| J1 (Top) | pin 1 vpravo, otvor pro kabel k horní hraně |
| U4, U6, U9, U11 | **nesmí tam být** |

## 7. Pájení STM32

- **Nástroj:** horký vzduch a předehřev. Vývody po obvodu jdou i hrotem, středová ploška ne.
- **Orientace pinu 1** (trojúhelník na potisku, každý čip je natočený jinak):

| Čip | Pohled | Pin 1 |
|---|---|---|
| U4 | shora | vlevo nahoře |
| U6 | shora | vlevo dole |
| U9 | zespodu | **vpravo dole** |
| U11 | zespodu | vlevo dole |

**Pořadí:**
1. **Kontrola bez procesorů.** Změř zkraty, pak přiveď 12 V z laboratorního zdroje dočasnými dráty na plošky J2, limit 0,2 A, napětí zvyšuj od nuly, FC a motory odpojené. Má být 10 V na TP6 a 3,3 V na TP4. Tranzistory zůstanou zavřené. Na motorových ploškách budou asi 3 V, to není závada.
2. Odpojit a počkat, až napětí klesne k nule.
3. Zapájet U9 a U11, po vychladnutí U4 a U6. U4 a U9 leží proti sobě, takže se při druhém prohřeje i první.
4. Po každém čipu změřit zkrat 3,3 V proti GND a sousední vývody, hlavně 14–15, 17–18, 22–23 a 23–24.
5. Až potom J2 a **C14** (pozor na polaritu). Bez C14 nepřipojovat baterii ani motory.

Agent A chtěl C14 osadit už před krokem 1, agenti B a C až po procesorech, protože by překážel a zahříval se. Zvolil jsem druhou možnost. Se zdrojem s limitem a napětím od nuly C14 pro měření potřeba není; je to můj úsudek, nevyzkoušený.

## 8. První zapnutí s procesory

1. Zdroj 12 V, limit 0,2 A do J2, bez motorů a FC. **STOP**, když 10 V nebo 3,3 V nesedí nebo zdroj zůstane v limitu.
2. Přes SWD nahrát `AM32_G071_BOOTLOADER_PA6_64K_V20.hex` a pak `AM32_AORC_PD_G071_2.22.hex`. Option bytes neměnit. Body: ESC1 TP10/11, ESC2 TP14/15, ESC3 TP18/19, ESC4 TP22/23.
3. Propípat kabel, připojit FC s opraveným DShotem a uložit nastavení AM32.
4. Osciloskopem zkontrolovat mrtvou dobu, pak jeden motor bez vrtule s limitem 2–3 A.
5. Jeden motor do 10 A na 30 s, potom čtyři do 40 A celkem. **STOP** při 90 °C na tranzistoru nebo R4.
6. Baterie poprvé přes smoke stopper. Špičky 100–120 A až nakonec, nejvýš 5 s.

Tabulka, co proměřit na každém procesoru, je v `D_firmware_dokumentace.md`, kap. 5.

## 9. Co je v pořádku

- **DRC:** 0 chyb, 0 nepropojených, i po přelití zón. V projektu jsou nově vypnuté 4 typy varování. S původním nastavením vychází 63 varování a 1 drobná neshoda se schématem, nic z toho nevadí. **ERC:** 0 chyb, 1 varování (symbol U2).
- **Výrobní data:** gerbery bez rozdílu proti novému exportu, vrtání 919 + 4 otvory, ZIP shodný, CPL 230/230. Netlist zpětně sestavený z gerberů nemá zkrat ani rozpojení.
- **Úpravy:** všech 115 nových prokovů je ve správné síti, přetrasování nezměnilo síť žádného padu.
- **Piny:** 33 pinů × 4 procesory odpovídá AM32 `HARDWARE_GROUP_G0_G`. Ostatní součástky i footprinty sedí s datasheety.
- **Firmware:** pořadí motorů, gyro `CW180`, děliče napětí a telemetrie sedí.

## 10. Neověřeno a omezení

- Skutečný náhled JLCPCB. Úhly U1, D4 a J1 jsou nejisté.
- Sklad STM32 přímo na stránkách Farnellu.
- Tepelný model a hustoty proudu, měření chybí.
- Překlad firmwaru, běh AM32, obousměrný DShot, překmity.
- EMC, SPICE simulace a porovnání se Saturn PCB se nedělaly. `pcb-toolkit` není k dispozici, výpočty jsou z vlastních skriptů.
- P1, A-14, C-12, prokovy, testovací body a shodu výrobních dat jsem ověřil sám. Ostatní P2 a položky „v pořádku" jsou zjištění agentů.

**Podrobnosti:** `A_napajeni.md`, `A_vypocty.csv`, `A_Q6_krcek.png`, `A_hustota_proudu.png`, `B_soucastky.md`, `B_bom_lcsc.csv`, `C_vyroba.md`, `C_rotace_checklist.csv`, `D_firmware_dokumentace.md`, `D_piny_mcu.csv`, surová data v `data\`.
