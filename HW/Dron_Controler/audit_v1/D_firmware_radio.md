# Ovladač audit v1 – D: MCU, firmware, rádio, USB, analog, routing, oživení

- **Podklad:** `HW/Dron_Controler/Dron_Controler.kicad_pcb` (sha256 `e78ba1db…`), data z `audit_v1/data`, datasheety z `HW/Dron_Controler/datasheets`, zdrojový kód `SW/Betaflight`.
- **Metoda:** jen čtení. Délky, reference a vzdálenosti počítaly vlastní skripty (pcbnew nad kopií), `pcb-toolkit` není k dispozici. Na hardwaru nic neměřeno, firmware ovladače neexistuje.

## Závěr

**Zapojení MCU, rádia, USB a tlačítek je v pořádku, P0 jsem nenašel.** Před objednáním je ale potřeba vyřešit dvě věci:

1. **Potisk u J4 je posunutý o jeden pin** (OD-01). Kdo zapojí programátor podle popisků, zapojí ho špatně. Oprava jsou čtyři posunuté texty a nový export.
2. **Koupený joystick FJ08K-S se do otvorů na desce nevejde** (OD-02). Buď koupit skutečný COM-09032, nebo změnit footprint.

| ID | Záv. | Stav | Nález | Mění desku? |
|---|---|---|---|---|
| OD-01 | **P1** | POTVRZENO | Popisky SWD u J4 leží o jeden pin výš, než mají | **ano, potisk** |
| OD-02 | **P1** | POTVRZENO | Joystick v BOM (FJ08K-S) má jiné rozmístění vývodů než footprint COM-09032 | **ano, nebo jiný díl** |
| OD-03 | P2 | RIZIKO | ELRS s nekalibrovaným HSI16: přijímač na FC se nemusí připojit | ne, firmware |
| OD-04 | P2 | POTVRZENO | Limit 20 dBm EIRP z `SW/README.md` nestačí, nad 10 dBm platí další podmínky EN 300 328 | ne, firmware |
| OD-05 | P2 | POTVRZENO | Obě páky se vracejí do středu, puštěný plyn = 50 % | ne, firmware |
| OD-06 | P3 | POTVRZENO | Po resetu UCPD stahuje PB4 a PB6 k zemi přes 5,1k | ne, firmware |
| OD-07 | P3 | POTVRZENO | SW1–SW4 nesmí mít zapnutý interní pull-up, README tvrdí opak | ne, firmware |
| OD-08 | P3 | RIZIKO | Osy joysticků bez RC filtru, `/VR` vede 1,7 mm od spínaného uzlu U4 | volitelně |
| OD-09 | P3 | POTVRZENO | `/VBAT_SENSE` měří napětí za nabíječkou a vypínačem, ne přímo baterii | ne |
| OD-10 | P3 | POTVRZENO | BUSY (PB0) a SW8 (PF0) sdílejí linku EXTI0 | ne, firmware |
| OD-11 | P3 | POTVRZENO | U2 bez 100 nF na pinu 5; USB běží jen se zapnutým ovladačem | volitelně |
| OD-12 | P3 | RIZIKO | Pigtail může přijít jako RP-SMA | ne, kontrola dílu |
| OD-13 | P3 | POTVRZENO | Žádné testpointy, tlačítko reset ani přístup k BOOT0 | volitelně |
| OD-14 | P3 | POTVRZENO | Dokumentace na několika místech neodpovídá desce (kap. 6) | ne |

---

## Nálezy P1 a P2

### OD-01 | P1 | POTVRZENO | Popisky J4 jsou posunuté o jeden pin
- **Místo:** J4 (x = 112,225 mm), texty na F.Silkscreen; stejné i v `production/gerbers/Dron_Controler-F_Silkscreen.gto`.

| Pin J4 | y pinu [mm] | Skutečná síť | Popisek ve stejné výšce (střed textu y) |
|---|---|---|---|
| 1 (čtvercový) | 82,92 | **+3V3** | „SWCLK“ (82,80) |
| 2 | 85,46 | **SWCLK** | „GND“ (85,40) |
| 3 | 88,00 | **GND** | „SWDIO“ (88,00) |
| 4 | 90,54 | **SWDIO** | „NRST“ (90,70) |
| 5 | 93,08 | **NRST** | žádný |

  Popisek „3V3“ (79,90) leží nad konektorem, kde žádný pin není.
- **Dopad:** při zapojení podle potisku jde SWCLK programátoru na 3,3 V a SWDIO na GND. Programování nepůjde a výstupy programátoru pracují do zkratu. SWD je přitom jediná připravená cesta k nahrání firmwaru.
- **Pokus o vyvrácení:** pořadí popisků je správné a pin 1 má čtvercový pad i roh v potisku. Kdo zapojuje podle schématu, chybu neudělá. Texty ale výškou přesně sedí na sousední piny (odchylka do 0,2 mm), takže je každý přečte špatně. Nález platí. Není to P0, protože deska je elektricky správně.
- **Oprava:** posunout všech pět textů o 2,54 mm dolů (+y), znovu exportovat Gerbery a ZIP. Když se deska objedná beze změny, zapojovat jen podle tabulky výše a potisk přelepit.
- **Ověření:** po exportu vykreslit F_Silkscreen + F_Mask a porovnat y textů s y padů.

### OD-02 | P1 | POTVRZENO | FJ08K-S nesedí do footprintu COM-09032
- **Místo:** U7, U8; `production/Dron_Controler_BOM.csv`, řádek `U7,U8` („COM-09032 (FJ08K-S)“, objednáno u LaskaKit).
- **Důkaz:** datasheet FJ08K, str. 75 (PDF odkazované ze stránky produktu LaskaKit) proti `pads.csv`, vše od středu páky:

| | FJ08K-S | Footprint na desce |
|---|---|---|
| Rozteč vývodů potenciometru | 2,0 mm | 2,54 mm |
| Vzdálenost řady od středu | 8,6 mm | 10,16 mm |
| Spínač | 2 vývody (A, B) na rohu, 6,6 / 8 mm | 4 vývody, x ±3,175, y −12,7 / −7,62 mm |
| Uchycení | 2 kolíky Ø 1,4 mm, 6 / 6 mm | 4 otvory Ø 1,4 mm, ±7,62 / ±6,67 mm |

  Fotky produktu ukazují plochý posuvný joystick (tělo 17,5 mm, zdvih 2 mm), ne typ PS2 jako COM-09032.
- **Dopad:** joysticky nejdou zapájet, ovladač nemá čím řídit.
- **Pokus o vyvrácení:** díl by šel připojit drátky, na ruční ovladač to ale není použitelné řešení. Kdyby byl koupený typ PS2, nález padá: **změřit rozteč vývodů na skutečném kusu** (2,0 / 2,54 mm).
- **Oprava:** (a) koupit skutečný COM-09032 nebo rozměrově shodný typ PS2, deska beze změny; (b) udělat footprint FJ08K-S a přetrasovat.
- **Ověření:** vytisknout footprint 1:1 a díl na něj přiložit. Mechaniku řeší i agent B, sloučit.

### OD-03 | P2 (firmware) | RIZIKO | ELRS s HSI16 bez kalibrace
- **Důkaz, zdroj hodin:** datasheet STM32G431 str. 103: HSI16 = 15,88–16,08 MHz při 30 °C (−0,75 / +0,5 %), k tomu teplota ±1 % (0–85 °C). Nejhorší případ pomalých hodin je asi −1,75 %.
- **Důkaz, přijímač:** `SW/Betaflight/src/main/rx/expresslrs.c:1134` pustí spojení do stavu CONNECTED jen při `pl.offsetUs < 100`. Fáze se v tomto stavu dorovnává polovinou odchylky (řádek 511), takže u pomalého vysílače se ustálí na 2 × chyba × perioda.

| Režim | Největší chyba pomalého vysílače | HSI16 bez kalibrace |
|---|---|---|
| LoRa 500 Hz | 2,5 % | vyhoví |
| LoRa 250 Hz | 1,25 % | v teple a zimě nemusí |
| LoRa 150 Hz | 0,75 % | na hraně už při 30 °C |
| LoRa 50 Hz | 0,25 % | spíš nevyhoví |

  Hodnoty potvrdila i vlastní zjednodušená simulace smyčky (bez šumu, ztrát paketů a telemetrie). Rychlý vysílač tuto podmínku nemá. Po uzamčení si přijímač frekvenci doladí.
- **Je to blokátor desky?** Ne. Nosnou drží krystal 52 MHz v modulu (E28 manuál str. 2), HSI16 určuje jen rytmus paketů.
- **Oprava:** periodu vysílání násobit změřenou korekcí:
  - s USB: porovnat HSI16 s HSI48 zavěšeným přes CRS na SOF z PC a korekci uložit do flash,
  - bez USB: změřit časovačem délku vlastního paketu (TxDone na DIO1), kterou určuje krystal modulu. Návrh, neodzkoušeno.
  - U vlastního protokolu (varianta B) se FC synchronizuje na příchod paketu a problém odpadá.
- **Ověření:** osciloskopem na DIO1 změřit periodu paketů, cíl chyba pod 0,1 %. Na FC sledovat `debug_mode = RX_EXPRESSLRS_PHASELOCK`.

### OD-04 | P2 (firmware) | POTVRZENO | Výkon: 20 dBm EIRP není jediná podmínka
- **Místo:** `SW/README.md:62` („max. 20 dBm EIRP… s anténou 8 dBi stáhnout výkon zhruba o 1 dB“).
- **Důkaz:** ETSI EN 300 328 V2.2.2 (<https://www.etsi.org/deliver/etsi_en/300300_300399/300328/02.02.02_60/en_300328v020202p.pdf>):
  - zařízení s FHSS bez adaptivity smí mít Medium Utilization nejvýš 10 % (4.3.1.6.3) a mezeru aspoň 5 ms (4.3.1.3.3), pod 10 dBm EIRP to neplatí,
  - bez přeskakování kmitočtů platí navíc 10 dBm/MHz (4.3.2.3). Stejnou hustotu uvádí i VO-R/12/03.2021-3 ČTÚ.
- **Výpočet:** modul dává 12–14 dBm (E28 manuál str. 3). Se 2 dBi je EIRP 14,5–16 dBm, s 8 dBi 20,5–22 dBm. ELRS 250 Hz vysílá 82,5 % času (3300 / 4000 µs), při 14,5 dBm tedy MU = 23 %.
- **Dopad:** provoz mimo podmínky všeobecného oprávnění. Stažení o 1 dB u antény 8 dBi navíc nepokryje maximum modulu 14 dBm.
- **Oprava:** nejjednodušší je držet EIRP pod 10 dBm: s anténou 2 dBi nastavit do SX1280 nejvýš +6 dBm (počítá s tolerancí modulu +1,5 dB). Na školní dron to pravděpodobně stačí. Vyšší výkon jen s kontrolou obsazenosti kanálu (LBT).
- **Neověřeno:** zisk antény (LaskaKit ho u modulu nRF24 neuvádí, 2 dBi je předpoklad) a novější znění VO-R/12/11.2021-11.

### OD-05 | P2 (firmware) | POTVRZENO | Plyn na páce, která se vrací do středu
- **Důkaz:** LaskaKit u FJ08K-S uvádí návrat pružinou do středu, stejně funguje i typ PS2. Betaflight dovolí zapnout motory jen s plynem pod `mincheck` = 1050 (`src/main/pg/rx.h:29`, `fc/rc_controls.c:131-149`, `fc/core.c:467`).
- **Dopad:** střed = 1500, takže dron nepůjde nastartovat bez držení páky dole. Po puštění páky za letu skočí plyn na 50 %.
- **Oprava:** ve firmwaru ovladače použít plyn jako přírůstkový (páka mění uloženou hodnotu) nebo jen horní polovinu dráhy, kde střed = 0. Po zapnutí a po ztrátě spojení vždy začínat od 0. Druhá možnost je u levé páky vyřadit svislou pružinu.
- **Ověření:** v konfigurátoru na záložce Receiver bez vrtulí: po zapnutí ovladače a po puštění páky musí být plyn 1000.

---

## 1. Piny STM32G431KBT6 (plán pro firmware)

Čísla pinů proti datasheetu str. 44, vlastnosti str. 51–60. **Všech 32 pinů sedí.** VREF+ je v tomto pouzdře spojené s VDDA (str. 31), interní VREFBUF tedy nepoužívat.

| Pin | Port | Síť | Nastavení ve firmwaru | Poznámka |
|---|---|---|---|---|
| 1, 17 | VDD | +3V3 | – | C16 (3,3 mm), C15 (3,1 mm) po 100 nF |
| 2 | PF0 | `/SW8` = SW4 | vstup bez pull | HSE nezapínat |
| 3 | PF1 | `/VBAT_SENSE` | ADC2_IN10 | dělič 1:2, HSE nezapínat |
| 4 | PG10 | `/NRST` | NRST | C12 100 nF, interní pull-up |
| 5 | PA0 | `/VL` | ADC1_IN1 | levá páka, svisle |
| 6 | PA1 | `/HL` | ADC1_IN2 | levá páka, vodorovně |
| 7 | PA2 | `/HR` | ADC1_IN3 | pravá páka, vodorovně |
| 8 | PA3 | `/VR` | ADC1_IN4 | pravá páka, svisle |
| 9 | PA4 | `/NSS_CTS` | GPIO výstup, klid 1 | CS rádia |
| 10–12 | PA5, PA6, PA7 | SCK, MISO, MOSI | SPI1, AF5, mode 0, **max. 10 MHz** | limit z E28 manuálu str. 4 |
| 13 | PB0 | `/BUSY` | vstup | číst před každým příkazem |
| 14, 16, 32 | VSSA, VSS | GND | – | |
| 15 | VDDA | +3V3A | – | FB1 + C19 1 µF + C20 10 nF |
| 18 | PA8 | `/SW5` = SW1 | vstup bez pull | |
| 19 | PA9 | `/SW6` = SW2 | vstup bez pull | UCPD DBCC1, viz OD-06 |
| 20 | PA10 | `/SW7` = SW3 | vstup bez pull | UCPD DBCC2, viz OD-06 |
| 21, 22 | PA11, PA12 | USB D−, D+ | USB FS, HSI48 + CRS | pull-up D+ je uvnitř MCU |
| 23, 24 | PA13, PA14 | SWDIO, SWCLK | nechat SWD | |
| 25 | PA15 | nezapojen | analog | |
| 26 | PB3 | `/DIO1` | EXTI3, náběžná hrana | nezapínat SWO |
| 27 | PB4 | `/NRESET` | GPIO výstup | aktivní v 0 |
| 28 | PB5 | `/VBUS_SENSE` | digitální vstup bez pull | 1 = USB připojené |
| 29 | PB6 | `/SEL_L` | vstup s pull-up | nejdřív `UCPD1_DBDIS` |
| 30 | PB7 | `/SEL_R` | vstup s pull-up | |
| 31 | PB8 | BOOT0 | nepoužívat | R20 10k na GND |

Pozor na názvy: tlačítko **SW1 je síť `/SW5`**, SW2 = `/SW6`, SW3 = `/SW7`, SW4 = `/SW8`. Všechna jsou aktivní v 0.

### OD-06 | P3 | POTVRZENO | UCPD pull-down po resetu
- Datasheet str. 60, pozn. 6: vysoká úroveň na PA9 zapne 5,1k k zemi na PB6, vysoká na PA10 totéž na PB4. PA9 i PA10 drží v 1 pull-upy tlačítek (R26 + R22, R27 + R23), takže **pull-downy jsou po resetu vždy aktivní**.
- `SEL_L` by s interním pull-upem 40k mělo jen 0,37 V, tedy trvale „stisknuto“. Rádio zůstane do inicializace v resetu, to je naopak výhodné.
- **Oprava:** na začátku nastavit `UCPD1_DBDIS = 1` v `PWR_CR3`, teprve potom číst SEL_L a uvolnit NRESET.

### OD-07 | P3 | POTVRZENO | Tlačítka SW1–SW4
- Síť: 3V3 → 10k → tlačítko → 10k → pin + 100 nF. Stisk vybije kondenzátor přes R21 na 0 V, klid je 3,3 V. Úrovně jsou v pořádku, časová konstanta 1 ms (stisk) a 2 ms (uvolnění).
- S interním pull-upem by při stisku bylo až 0,94 V (25k) proti VIL 0,98 V (0,3 × VDD, str. 111), tedy skoro bez rezervy. Interní pull-up nezapínat.
- Zapojení padů 1 a 4 je úhlopříčné, funguje při obou možných natočeních tlačítka 6 × 6.

### VBUS_SENSE (PB5): PASS
| VBUS | 4,0 V | 4,4 V | 5,0 V | 5,5 V |
|---|---|---|---|---|
| PB5 (odpory ±1 %) | 2,38 V | 2,62 V | 3,00 V | 3,33 V |

VIH = 0,7 × VDD = 2,33 V, spolehlivé je i 4,0 V. Při vypnutém MCU snese pin FT nejvýš VDD + 4,0 V = 4,0 V (str. 69), na pinu bude max. 3,33 V. Do MCU přes něj neteče napájení (pozn. 3 na str. 70).

### OD-10 | P3 | POTVRZENO | EXTI0
PB0 (BUSY) i PF0 (SW8) patří na linku 0, přerušení může mít jen jeden. Tlačítka číst periodicky, BUSY dotazem.

---

## 2. USB

- **Bez krystalu: PASS.** Datasheet str. 159 povoluje USB bez krystalu při −15 až 85 °C, VDD aspoň 3,0 V.
- **Zapojení: PASS.** D+ = A6/B6 → U2 → R12 → PA12, D− = A7/B7 → U2 → R13 → PA11. 0R stačí, budiče mají impedanci uvnitř.
- **CC: PASS.** J1 i J2 mají samostatné 5k1 na CC1 a CC2 (R3–R6), fungují s kabely C–C i A–C.
- **Délky:** celkem D+ 43,1 mm, D− 39,2 mm včetně odboček. Rozdíl do 4 mm je asi 25 ps, pro 12 Mb/s zanedbatelné. Reference pod stopami je na In2 (+3V3) i In1 (GND) celistvá, mezery jsou jen kolem prokovů.
- **OD-11 (P3, POTVRZENO):**
  - U2.5 nemá 100 nF, i když ho ST kreslí v doporučeném layoutu (USBLC6 datasheet, obr. 17). Ochrana funguje, jen hůř. Doplnit mezi U2.5 a U2.2, pokud se deska bude měnit.
  - Datové USB desku nenapájí. **PC ovladač uvidí, jen když je U3 zapnutý** a je připojená baterie nebo J2. Popsat v návodu.
- Pull-up D+ zapínat až při PB5 = 1.

---

## 3. Joysticky

- **Osy (platí pro COM-09032):** potenciometr vlevo (V) měří pohyb nahoru/dolů, potenciometr dole (H) pohyb doleva/doprava. Při držení deskou s USB k sobě tedy VL a VR = svisle, HL a HR = vodorovně. Názvy odpovídají.
- **Směr (odvozeno z geometrie, NEOVĚŘENO):** +3V3A je na horním vývodu V a na levém vývodu H. Hodnota by měla růst nahoru a **doleva**, vodorovné osy tedy nejspíš půjdou otočit znaménkem. Pro FJ08K-S to neplatí.
- **Rozsah: PASS.** Potenciometry i VDDA jsou na +3V3A, měření je poměrové a kolísání 3,3 V se vyruší.
- **Vzorkování:** zdroj má ve středu 2,5k, s přechodovým odporem (až 20 %, datasheet FJ08K str. 74) a tolerancí +20 % až 5,4k. Podle tabulky 61 (str. 121) použít **247,5 cyklu** (limit 12k při 60 MHz).
- **OD-08 (P3, RIZIKO):** na `/VL`, `/HL`, `/HR`, `/VR` není kondenzátor. `/VR` vede na Back 1,71 mm od mědi spínaného uzlu U4 (2,4 MHz), `/HR` 3,44 mm. Hrubý odhad rušení jsou jednotky mV. Stačí průměrovat 16 vzorků. Při změně desky přidat 10–100 nF k PA0–PA3.
- **OD-09 (P3, POTVRZENO):** `/VBAT_SENSE` = V_BAT / 2, max. 2,21 V, C11 100 nF pokryje vysoký odpor děliče. V_BAT je ale až za U1 a vypínačem. Při nabíjení ukazuje asi o 225 mV víc než baterie (BQ24072, VO(REG)). Procenta baterie při nabíjení nepočítat z této hodnoty.

---

## 4. Rádio E28-2G4M12SX

| Bod | Výsledek | Důkaz |
|---|---|---|
| Vývody 1–14 | PASS | manuál str. 5 = `pads.csv` |
| Napájení | PASS | 3,3 V (rozsah 1,8–3,6 V), C21 100 nF + C22 10 µF u pinu 1, odběr při vysílání 45 mA (str. 3) |
| Signály | PASS | SPI, BUSY, DIO1, NRESET zapojené, NRESET má v modulu pull-up 50k |
| DIO2, DIO3 volné | PASS | i Betaflight směruje všechna přerušení na DIO1 (`drivers/rx/rx_sx1280.c:454-459`) |
| Hodiny | PASS | krystal 52 MHz v modulu |
| Anténa | PASS | varianta SX má jen IPEX, bez antény na plošném spoji. Výřez mědi pod IPEX není potřeba, ale neškodí |
| Měď pod modulem | PASS | jen GND, u spodní hrany `/SEL_L` (pomalý signál) |

- **Čip:** manuál modulu uvádí SX1281, projekt všude SX1280. Pro LoRa a FLRC je ovládání stejné, liší se měření vzdálenosti, které se nepoužívá.
- **Kompatibilita s FC:** stejný modul na obou stranách. FC je teď nastavený jako přijímač ExpressLRS (`config.h`, blok „Radio SX1280“). Pro spojení musí ovladač umět:
  - ELRS: stejná binding phrase, sekvence FHSS, SYNC pakety, CRC14 s nonce, pořadí AETR a příjem telemetrie,
  - nebo vlastní protokol a k němu nový SPI přijímač do Betaflightu.
  - FD-01 z auditu FC musí být opravené, jinak rádio na FC nepoběží.
- **Závěr: volba protokolu neblokuje výrobu desky,** zapojení stačí pro obě varianty.
- **OD-12 (P3, RIZIKO):** fotky pigtailu na LaskaKit ukazují jednou SMA female (dutinka) a jednou RP-SMA (kolík). S anténou s kolíkem by RP-SMA nemělo kontakt. Po dodání zkontrolovat, že pigtail má dutinku a anténa kolík. SMA konektor upevnit na krabičku, ne nechat viset na IPEX.
- **Nikdy nevysílat bez antény.**

---

## 5. Routing

| Signál | Délka | Prokovy | Hodnocení |
|---|---|---|---|
| SCK / MISO / NSS | 32,6 / 36,7 / 31,3 mm | 0 | PASS, celé na Front nad souvislou GND |
| MOSI | 39,4 mm | 2 | PASS, 8,7 mm po Back nad +3V3. Nejbližší GND prokovy 3,3 a 11,1 mm, při 10 MHz nevadí |
| BUSY / DIO1 / NRESET | 61 / 96 / 89 mm | 2 / 4 / 4 | PASS, pomalé signály |
| NRST | 74,7 mm | 1 | PASS, C12 je přímo u MCU |
| SEL_L / SEL_R | 143 / 110 mm | 4 / 4 | PASS s ošetřením zákmitů, držené jen interním pull-upem |

- In1 (GND) i In2 (+3V3) jsou každá jedna souvislá plocha. Ostrůvek V_BUS v In2 (x 163,8–172,3; y 66,5–74,6) žádný z těchto signálů nekříží.
- DIO1, NRESET a VBAT_SENSE přecházejí na Front nad L1/U4. Mezi nimi jsou dvě plné roviny, nevadí.

---

## 6. Dokumentace proti hardwaru (OD-14, P3)

| Místo | Tvrzení | Skutečnost |
|---|---|---|
| `SW/README.md` kap. 5 | „6 tlačítek s interním pull-upem“ | 4 mají vnější 10k + RC (interní vypnout), jen 2 tlačítka v pákách potřebují interní |
| `SW/README.md` kap. 5 | „4× ADC joysticky“ | chybí měření baterie (PF1) a detekce USB (PB5) |
| `SW/README.md` kap. 5 | „Programování jen přes SWD“ | poprvé ano. MCU má i USB bootloader (datasheet str. 19), firmware do něj může skočit |
| `SW/README.md:62` | anténa 8 dBi, stáhnout o 1 dB | viz OD-04, zisk 8 dBi nemá v BOM oporu |
| `HW/problemy_HW_vs_dokumentace.md` 2.1 | „HSI ±1 %“ | −0,75/+0,5 % při 30 °C a navíc ±1 % teplotou |
| `HW/soucastky.md` | – | o ovladači nic, chybí hlavně záměna joysticku (OD-02) |
| `README.md` | ovladač „hotovo“ | chybí popis obvodů a OD-01, OD-02 |
| `SW/Betaflight/HORNET_KM.md` | ExpressLRS zapnutý, protokol nerozhodnutý | sedí, ovladač to nijak neblokuje |

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| CTRL-02: U2.5 bez 100 nF | PLATÍ (P3) | na `VBUS_DATA` jsou jen J1, R16, U2.5 |
| CTRL-05: osy bez filtru | PLATÍ (P3) | netlist |
| CTRL-05: rádio bere asi 120 mA | NEPLATÍ | E28 manuál str. 3: 45 mA |
| CTRL-06: `/SWCLK` na Back přes hranu V_BUS | NEPLATÍ | SWCLK je celé na Front (10,5 mm), SWDIO má na Back 11,8 mm mimo ostrůvek |
| CTRL-09: chybí popisky | PLATÍ a je to horší | pět textů u J4 je navíc posunutých (OD-01) |
| CTRL-11: žádné testpointy | PLATÍ (P3) | viz OD-13, měřit lze na THT vývodech |
| `kontrola_pred_objednanim.md` kap. 4: „v pořádku“, může se objednat | NEPLATÍ | OD-01, OD-02 |
| `AUDIT_TODO.md` ř. 70: ověřit polaritu J3 | OTEVŘENO | krok 3 níže |
| RF modul nezapínat bez antény | PLATÍ | jen IPEX |

---

## 7. První zapnutí

**OD-13 (P3):** testpointy nejsou, měřit na těchto místech. GND = J4 pin 3. **U J4 neplatí potisk, platí čísla pinů.**

| Napětí | Kde měřit |
|---|---|
| Baterie + | J3 pin 1 (C3) |
| OUT (za nabíječkou) | prostřední vývod U3 |
| V_BAT (za vypínačem) | vývod U3 na x = 152,7 mm (levý při pohledu shora) |
| +3V3 | J4 pin 1 |
| +3V3A | U7 nebo U8, vývod V1 / H1 |
| V_BUS | D2, katoda |

Proudy jsou orientační odhady, datasheet je pro celou desku neudává.

1. **Prohlídka a odpory, bez napájení.** Zkontrolovat orientaci U1, U2, U4, U5, D1–D3 a můstky. Odpor proti GND: +3V3, OUT, V_BAT, V_BUS, J3 pin 1. **STOP:** kterýkoli pod 50 Ω po nabití kondenzátorů.
2. **Vypínač.** Prozvonit U3: v zapnuté poloze spojuje prostřední a levý vývod. Polohu ON si označit.
3. **Polarita baterie.** Baterii nepřipojovat, změřit její konektor: **J3 pin 1 = +, pin 2 = GND.** **STOP:** obrácená polarita. Přehodit kontakty v konektoru a změřit znovu.
4. **Laboratorní zdroj místo baterie.** J2 odpojené. Zdroj 3,8 V, limit 50 mA na J3, U3 vypnutý. Očekávat proud pod 1 mA a OUT ≈ 3,8 V. **STOP:** proud nad 5 mA nebo OUT pod 3,6 V.
5. **Zapnout U3,** limit 200 mA, anténa připojená. Očekávat +3V3 = 3,27–3,33 V, +3V3A do 20 mV od něj, odběr do 50 mA. **STOP:** +3V3 mimo 3,2–3,4 V, zdroj v omezení proudu, cokoli hřeje.
6. **Rozsah napájení.** Zdroj postupně 3,0 → 4,2 V. +3V3 se nesmí změnit o víc než 50 mV.
7. **SWD.** ST-Link podle tabulky v OD-01 (SWCLK = pin 2, GND = pin 3, SWDIO = pin 4, NRST = pin 5). Pin 1 použít jen jako snímání napětí, 3,3 V z programátoru do desky nepouštět. Očekávat ID zařízení 0x468. **STOP:** nenalezeno, zkontrolovat NRST ≈ 3,3 V a pájení U5.
8. **Vstupy.** Firmware s `UCPD1_DBDIS = 1`. SW1–SW4, SEL_L, SEL_R: klid 1, stisk 0. Páky: střed kolem 2048, krajní polohy, zapsat směr os. VBAT_SENSE = polovina V_BAT.
9. **USB.** Připojit J1, PB5 = 1 (≈ 3,0 V), PC najde zařízení. Odpojit, PB5 = 0. **STOP:** USB zvedá +3V3 při vypnutém ovladači.
10. **Rádio s anténou.** Uvolnit NRESET, počkat na BUSY = 0, přečíst verzi firmwaru čipu (registr 0x0153, nesmí být 0x0000 ani 0xFFFF). Teprve potom vysílat s nejnižším výkonem. Nakonec spojení s FC bez vrtulí.
11. **Nabíječka bez baterie.** Laboratorní zdroj z J3 **odpojit** (nabíječka by do něj tlačila proud). USB zdroj 5 V do J2. Očekávat V_BUS ≈ 5 V a OUT zhruba 3,4–4,4 V. **STOP:** OUT nad 4,6 V.
12. **Baterie.** Připojit ověřenou baterii a J2. Nabíjecí proud asi 330 mA (890 / 2k7), konec na 4,2 V. První nabíjení pod dohledem na nehořlavé podložce. **STOP:** U1 nebo baterie nad 60 °C, napětí baterie nad 4,25 V.

---

## Neověřeno

- Skutečný kus joysticku, pigtailu a antény (typ, konektor, zisk).
- Směr růstu napětí na osách, šum ADC a odběr celé desky: jen měřením.
- Datasheet Semtech SX1280 se nepodařilo stáhnout. Limit SPI a zapojení beru z manuálu modulu, práci s DIO a registrem verze z kódu Betaflightu.
- Limity stability ELRS jsou ze zjednodušené simulace a rozboru kódu, ne z měření.
- Aktuální znění VO-R/12/11.2021-11 (četl jsem verzi z 03/2021).
