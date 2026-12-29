# Dron (FC) – kontrola před objednáním (audit v1)

**Datum:** 29. 12. 2026 | **Deska:** `HW\Dron\Dron.kicad_pcb`, uložena 16. 12. 2026 15:52, sha256 `767a258e…` | **Repo:** commit `62dc92c` | **KiCad:** 10.0.1
**Účel:** školní prototyp, letový kontrolér STM32F405, 4S LiPo, JLCPCB 4 vrstvy. BOM odkazuje na TME a Mouser a CPL neexistuje, proto počítám s **ručním osazením**. Neplatí pro sériovou výrobu.

Kontrola byla jen čtením, na desce, ve výrobních souborech ani ve firmwaru se nic neměnilo. Na skutečném hardwaru nic neběželo.

## 1. Verdikt: PODMÍNĚNĚ PŘIPRAVENO

Zapojení je správně a `production\` přesně odpovídá desce. Nenašel jsem nic, kvůli čemu by deska nefungovala. Několik věcí se ale po výrobě opravuje špatně, proto je uprav ještě před objednáním.

**Před objednáním:**
1. **Odsuň +5V od šroubu H3** (FC-01), nebo se rozhodni pro nylonové sloupky a podložky.
2. **Otoč šipku FWD doleva** (FC-05). Podle dnešní šipky by se FC namontoval o 90° vedle.
3. **Spoj PB2/BOOT1 s GND** (FD-02). Není to nutné, ale bez toho nemusí fungovat nahrávání přes USB.
4. **Znovu vyexportuj `production\`** a spusť DRC. Dnešní export je v pořádku, po úpravách už platit nebude.

**Před nákupem součástek:** vyřeš barometr. BMP280 se už nevyrábí (FB-01).

**Před prvním zapnutím rádia:** oprav dva názvy v `config.h` (FD-01).

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 0 | – |
| P1 | 2 | +5V pod šroubem H3, názvy pinů rádia ve firmwaru (výrobu desky neblokuje) |
| P2 | 18 | kapitola 4, po sloučení duplicit |
| P3 | – | v souborech agentů A–D |

## 2. Odpovědi na stejné body jako u ESC

| # | Otázka | Odpověď |
|---|---|---|
| 1 | Co zbylo ze starších úkolů? | Otevřené zůstaly dva: BOOT1 a šipka FWD. Podrobně v kapitole 5. |
| 2 | Součástky v BOM | **87 součástek ve 49 řádcích sedí** se schématem i deskou. Problém je dostupnost BMP280 a 22 řádků bez konkrétního typu. |
| 3 | Odpovídá `production\` desce? | **Ano, všechny soubory.** ZIP je shodný se složkou `gerbers`. |
| 4 | Rotace a polarity | CPL není. Místo něj je `C_osazeni_checklist.csv` (24 dílů) a obrázky `C_vrch_pin1.png` a `C_spodek_pin1.png`. |
| 5 | HW proti firmwaru | Všech 64 pinů, pořadí motorů, gyro, konektory, `vbat_scale` i `ibata_scale` **sedí**. Chyba je v názvech maker rádia. |
| 6 | Napájení a footprinty | V pořádku, bez P0 a P1. Kompenzaci měniče není nutné měnit. |

**ERC a DRC:** 0 chyb, 0 nezapojených spojů, schéma odpovídá desce. Po zapnutí všech kontrol, které projekt ignoruje, přibylo jen 24 varování DRC a 18 ERC, žádná chyba.

## 3. P1

Oba nálezy jsem po agentech ověřil sám.

### FC-01, RIZIKO: +5V pod hlavou šroubu H3
- **Místo:** otvor H3 (141,5; 88,0), tři prokovy +5V na x = 144,4 a y = 87,7 / 88,6 / 89,5, k tomu cesta +5V. Viz `C_mechanika.png`.
- **Důkaz:** měď +5V začíná na F.Cu i B.Cu **2,62 mm** od středu otvoru, GND už 1,8 mm (vlastní měření). Hlava šroubu M3 sahá do 2,75 až 3 mm.
- **Dopad:** kov od +5V a GND odděluje jen nepájivá maska. Když se prodře, +5V se zkratuje na zem a FC za letu ztratí napájení.
- **Proč to není jisté:** maska za normálních okolností izoluje a s nylonovým sloupkem riziko zmizí. Typ šroubů není určený.
- **Oprava:** posunout prokovy a cestu aspoň na 3,6 mm od středu, nebo dát kolem H1–H4 zákaz mědi o průměru 6,5 mm, jaký už má ESC.
- **Ověření:** na vnějších vrstvách žádná síť kromě GND blíž než 3,3 mm od středu H1–H4. U H1, H2 a H4 to platí už teď.

### FD-01, POTVRZENO: firmware nezná piny BUSY a RESET rádia
- **Místo:** `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h:102–103`.
- **Důkaz:** config definuje `RX_SPI_EXPRESSLRS_BUSY_PIN` a `RX_SPI_EXPRESSLRS_RESET_PIN`. Kód ale čte `RX_EXPRESSLRS_SPI_BUSY_PIN` a `RX_EXPRESSLRS_SPI_RESET_PIN` (`src\main\pg\rx_spi_expresslrs.c:32–44`) a bez nich použije `NONE`. Názvy z configu se jinde ve zdrojácích nevyskytují. V `SW\README.md:38` jsou správně.
- **Dopad:** firmware nečeká, až bude rádio připravené, a neumí ho resetovat. Rádio nejspíš nebude spolehlivé. Deska je zapojená správně.
- **Oprava:** přejmenovat obě makra. Bez překladu jde totéž v CLI: `resource RX_SPI_EXPRESSLRS_BUSY 1 C02`, `resource RX_SPI_EXPRESSLRS_RESET 1 C04`, `save`.
- **Ověření:** příkaz `resource` ukáže C02 a C04.

## 4. P2

### Úpravy desky (když ji stejně budeš otevírat)

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| FC-05 | POTVRZENO | Šipka FWD míří nahoru, firmware i ESC počítají s letem doleva. | Otočit šipku doleva. |
| FD-02 | RIZIKO | PB2/BOOT1 (U2.28) není zapojený. Při propojeném JP1 může čip místo USB DFU skočit do prázdné SRAM. První nahrání jde i přes SWD (J3). | 10 kΩ nebo přímo na GND. |
| FC-03 | POTVRZENO | U IMU (U5) zbývá mezi otvory masky jen 0,05 mm, limit JLCPCB je 0,10 mm. Pod čipem pak snáz vzniknou cínové mostíky. | Zmenšit otvory masky na velikost padů. |
| FC-02 | POTVRZENO | Mezery 0,090 mm (SPI3 a další) jsou přesně na limitu výroby. DRC mlčí, protože `Dron.kicad_dru` dovoluje 0,09 mm. | Roztáhnout aspoň na 0,127 mm. |
| FA-04 | POTVRZENO | Kondenzátory rádia C29 a C33 mají nejbližší prokov na zem 6,6 a 7,7 mm daleko. | Dva GND prokovy ke kondenzátorům, po jednom k U7.2 a U7.7. |
| FA-05 | POTVRZENO | Analogová zem MCU (U2.12) vede 7 mm cestou 0,127 mm. Víc šumu v měření napětí a proudu. | GND prokov hned u U2.12. |
| FA-03, FD-06 | RIZIKO | Měnič 5 V a signály DShot leží přímo pod rádiem, dělí je jen zem na In1. Může to snížit dosah. | Teď neřešit, porovnat signál na USB a na baterii. V další revizi modul odsunout. |

### Nákup a osazení

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| FB-01 | POTVRZENO | **BMP280 (U6) se už nevyrábí**, LCSC i JLCPCB mají 0 ks. | Sehnat zbylý kus (třeba z modulu), nebo osadit DPS310 / DPS368 (C3232508, 5 041 ks). Pinově sedí, ale ve firmwaru chybí ovladač. Dron létá i bez barometru. |
| FB-02 | POTVRZENO | Náhrada „SS34“ u D1–D3 se prodává ve více pouzdrech, na desku patří jen **SMA**. | Koupit B340A-13-F, nebo výslovně SS34 v SMA. |
| FB-03 | POTVRZENO | Krystal Y1 nemá v BOM konkrétní typ. Na TME se našel jen typ s CL 20 pF. | Typ s CL 12 pF, například C2450805 nebo C555577. |
| FB-04 | RIZIKO | STM32F405RGT6 nemusí být na TME skladem. U JLCPCB je (C15742, 816 ks). | Koupit předem. Nezaměnit za APM32F405RGT6. |
| FC-06 | RIZIKO | IMU (nahoře) a barometr (dole) mají pady pod pouzdrem, páječkou zapájet nejdou. | Objednat šablonu, použít pastu a horký vzduch. Postup je v `C_vyroba.md`, kapitola 5. |

### Složení, provoz a firmware

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| FC-04, FB-06 | POTVRZENO geometricky | Stojatý kondenzátor C14 z ESC zasahuje před USB-C, kabel pak nepůjde zasunout. Bzučák BZ1 je 9,5 mm vysoký, mezi deskami nech aspoň 12–13 mm. | C14 položit naležato směrem od FC, nebo USB používat před složením. |
| FA-01 | RIZIKO | Cizích 3,3 V na J3.1 teče zpět přes LDO, limit čipu je 0,3 V. ST-LINK z Nuclea tento pin nenapájí, klony mohou. | Na J3.1 nikdy nepřivádět napětí. |
| FA-02 | RIZIKO | `+BATT` do FC nemá pojistku. | Pojistka 1–1,5 A do vodiče č. 1 kabelu J1. |
| FD-03 | RIZIKO | Připojená GPS může zablokovat USB DFU. | Před DFU odpojit J2. |
| FD-04 | POTVRZENO | Sběrnice I2C1 běží na výchozích 800 kHz, kompas zvládne 400 kHz. | Do `config.h` přidat `#define I2C1_CLOCKSPEED 400`. |
| FD-05 | RIZIKO | Únik diody D7 posouvá měření proudu, po zahřátí o jednotky ampér (výpočet). Na let to vliv nemá. | Kalibrovat `ibata_offset` na zahřáté desce, případně osadit BAV199. |

## 5. Starší úkoly a tvrzení

| Položka | Stav | Důkaz |
|---|---|---|
| Pull-down na PB2/BOOT1 | **OTEVŘENO** | U2.28 bez sítě, FD-02 |
| Otočit šipku FWD | **OTEVŘENO** | FC-05 |
| Přepočítat kompenzaci TPS54331D | **NENÍ NUTNÉ** | S osazenými hodnotami vychází fázová rezerva 56–64°. Hodnoty z tabulky TI by posunuly přechod nad doporučených 25 kHz. |
| 100 nF u flash W25Q128 je 8,5 mm daleko | **NEPLATÍ** | C28 je 1,65 mm od napájecího pinu 8 |
| Znovu vyexportovat `production\` | Teď netřeba, po úpravě desky ano | Export se stejným nastavením má 0 rozdílných řádků ve všech vrstvách |
| Tenká `+BATT` pod měničem | Trvá, nevadí | Teče tudy 0,25 mA. DRC ji nehlásí (FA-08) |
| C14 zasahuje 7 mm pod FC | **NEPLATÍ** | FC tam má výřez, mezera je 0,25 mm. Překáží ale USB kabelu |
| `kontrola_pred_objednanim.md`: „FC se může objednat“ | Platí s podmínkami | kapitola 1 |

## 6. Co jsem ověřil a co ne

**Vlastní ověření:**
- shoda všech 11 vrstev, vrtání a ZIPu s deskou,
- vzdálenost mědi u H1–H4, mezery 0,09 mm, maska U5, nezapojený PB2, poloha C28,
- makra rádia a rychlost I2C ve zdrojovém kódu,
- sklad BMP280 a DPS368 v katalogu JLCPCB.

Ostatní nálezy P2 a P3 jsou od agentů, důkazy mají v souborech A–D.

**Neověřeno:**
- živé sklady TME a Mouser (stránky odmítají automat),
- náhled v systému JLCPCB (nic se nenahrávalo),
- překlad firmwaru a chování na hardwaru, skutečné teploty, dosah rádia a šum,
- skutečná výška C14, typ šroubů a šířka USB kabelu,
- footprinty USB-C a JST proti výkresům výrobců (jen proti knihovně KiCad).

`pcb-toolkit` a Saturn nejsou k dispozici, výpočty dělaly vlastní skripty.

## 7. Volby při objednávce

- 4 vrstvy, 1,6 mm, povrch **ENIG** (kvůli IMU a rozteči 0,5 mm), elektrický test zapnutý.
- Skladba JLC04161H-3313 je nejblíž té v projektu. Není nutná, USB vyhoví i s výchozí.
- Šablona aspoň pro horní stranu.
- Ze ZIPu vynechat `Dron-drl_map.gbr`, pro výrobu není potřeba.
- V náhledu zkontrolovat, že H1–H4 jsou nepokovené.
- Kdyby osazovala JLCPCB, chybí CPL a BOM s čísly LCSC. Většina čísel je připravená v `B_bom.csv`.

## 8. První zapnutí

Celý postup o 14 krocích s hodnotami a podmínkami STOP je v `D_firmware_layout.md`, kapitola „První oživení FC“. Hlavní zásady:
1. Vrtule dolů. Nejdřív změřit zkraty na `+BATT`, `+5V` a `+3V3`.
2. Začít jen z USB, pak laboratorní zdroj 13 V s limitem 0,2 A, teprve potom baterie.
3. Kabely J1 i J2 propípat 1:1.
4. **Rádio nikdy nezapínat bez antény.**

## 9. Poznámka k ESC (mimo desku FC)

ESC má od commitu `b7fb3f5` procesor STM32G071K8U6 a signál `IN_WL` na PB1. Podle datasheetu je to na desce správně, piny, kterými se varianty liší, jsou jinak volné.

**Hotový AM32 target `AORC_PD_G071` se ale do ESC nesmí nahrát.** Řídí tuto fázi z PB15 (`targets.h`, skupina `HARDWARE_GROUP_G0_G`), takže dolní tranzistor by zůstal bez řízení. Je potřeba vlastní target s `PHASE_A_GPIO_LOW` = `LL_GPIO_PIN_1`. `SW\README.md` a `AUDIT_TODO.md` zatím popisují starou variantu.

## 10. Soubory

| Soubor | Obsah |
|---|---|
| `A_napajeni.md`, `A_vypocty.csv` | napájení, proudy, teplo |
| `B_soucastky.md`, `B_bom.csv` | součástky, piny, footprinty, dostupnost |
| `C_vyroba.md`, `C_osazeni_checklist.csv`, `C_*.png` | výrobní data, osazení, mechanika |
| `D_firmware_layout.md`, `D_piny.csv` | firmware, signály, konektory, oživení |
