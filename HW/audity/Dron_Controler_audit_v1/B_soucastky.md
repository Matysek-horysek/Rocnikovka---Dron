# Audit ovladače v1, část B: součástky, piny, footprinty a BOM

Datum 29. 12. 2026. Jen čtení, v projektu se nic neměnilo. Řádek po řádku je BOM v `B_bom.csv`.

## Závěr

- **Objednané joysticky FJ08K-S se do desky nevejdou (OB-01, P1).** Před objednáním desky je potřeba rozhodnout: koupit jiný joystick, nebo předělat footprint.
- **Popisky na desce u programovacího konektoru J4 jsou posunuté o jeden pin (OB-11, P1).** Kdo podle nich zapojí programátor, spojí SWCLK s 3,3 V a SWDIO se zemí.
- Piny všech integrovaných obvodů, modulu a konektorů jsou podle datasheetů zapojené správně.
- Ostatní footprinty sedí s výkresy.
- BOM se od desky liší jedinou hodnotou, a to u C4/C5.

| Závažnost | Počet | ID |
|---|---|---|
| P0 | 0 | |
| P1 | 2 | OB-01, OB-11 |
| P2 | 2 | OB-02, OB-03 |
| P3 | 7 | OB-04 až OB-10 |

## Nálezy

### OB-01, P1, POTVRZENO: objednaný joystick FJ08K-S nepasuje do footprintu COM-09032

- **Místo:** U7 (97,50; 48,13) a U8 (187,50; 48,13), vrstva Front. BOM řádek `U7,U8`, odkaz LaskaKit.
- **Důkaz:** LaskaKit má u FJ08K-S přiložený výkres Favor Union (`fj08k-2017-02-07-07-29-33.pdf`, s. 75). Fotky na stránce ukazují stejný díl jako výkres.

| Rozměr | Deska (`pads.csv`) | FJ08K-S (výkres) |
|---|---|---|
| Rozteč vývodů potenciometru | 2,54 mm | 2,0 mm |
| Řada vývodů od středu | 10,16 mm | 8,6 mm |
| Díra pro vývody | 0,889 a 0,9 mm | 1,0 mm |
| Vývody tlačítka | 4 v obdélníku 6,35 x 5,08 mm | 2 šikmo v rohu, (6,6; 8) a (8; 6,6) |
| Uchycení | 4 pokovené díry 1,397 mm | 2 plastové kolíky, díra 1,5 mm |

- Vlastní výpočet zkusil všechna natočení po 1° s posunem na každou díru. Při toleranci 0,3 mm se trefí nejvýš 2 z 8 vývodů.
- **Dopad:** s objednanými díly nejde osadit ani jeden joystick, ovladač by neměl řízení.
- **Zkouška opaku:** footprint sám chybný není. Všech 14 plošek má stejné souřadnice i vrtání jako footprint `JOYSTICK` v knihovně SparkFun (`SparkFun-Switches.lbr`). Chyba se dá vyřešit nákupem jiného dílu beze změny desky, proto P1 a ne P0. Při potvrzení FJ08K-S jako finálního dílu by šlo o P0.
- **Oprava, varianta A (doporučená):** koupit originál SparkFun COM-09032 a před objednáním desky ho přeměřit: řada vývodů 10,16 mm od středu, rozteč 2,54 mm, nožky 15,24 x 13,34 mm.
- **Pozor na podobné joysticky:** ALPS RKJXV1224005 (LCSC C146170) nepasuje, má řadu 8,73 mm od středu a nožky 12,65 x 10 mm. Fórum SparkFun přitom jeho datasheet uvádí jako odpověď k COM-09032, takže rozměry současné dodávky COM-09032 jsou NEOVĚŘENO.
- **Oprava, varianta B:** nakreslit footprint FJ08K-S podle výkresu, vyměnit U7 a U8, přetrasovat a znovu vyexportovat výrobu.
- **Ověření:** vytisknout desku 1:1 a joystick zapíchnout do papíru.

### OB-11, P1, POTVRZENO: popisky u J4 (SWD) jsou posunuté o jeden pin

- **Místo:** J4 (112,23; 82,92 až 93,08), F.Silkscreen.
- **Důkaz:** sítě podle `pads.csv`, poloha popisků podle vykreslení F.Silkscreen z kopie aktuální desky:

| Pin | Y (mm) | Skutečná síť | Popisek vedle pinu |
|---|---|---|---|
| 1 (čtvercový) | 82,92 | +3V3 | SWCLK |
| 2 | 85,46 | SWCLK | GND |
| 3 | 88,00 | GND | SWDIO |
| 4 | 90,54 | SWDIO | NRST |
| 5 | 93,08 | NRST | žádný |

Popisek `3V3` leží nad konektorem, kde žádný pin není. Totéž je ve výrobním souboru `production/gerbers/Dron_Controler-F_Silkscreen.gto`: SWCLK y 82,27-83,27, GND 84,87-85,87, SWDIO 87,47-88,47, NRST 90,17-91,17 mm.

- **Dopad:** při zapojení podle popisků se MCU nenaprogramuje. Výstup SWCLK programátoru by byl připojený přímo na napájení 3,3 V a mohl by se poškodit.
- **Zkouška opaku:** zapojení konektoru samo je správně a podle schématu programování půjde. Chybný je jen potisk, ten ale zůstane na každé vyrobené desce a svádí k chybnému připojení. Proto P1 a ne P0.
- **Oprava:** posunout všech pět popisků o 2,54 mm dolů (ke správnému pinu) a znovu vyexportovat Gerbery. Do té doby zapojovat jen podle tabulky.
- **Ověření:** vykreslit F.Silkscreen a porovnat s tabulkou; na hotové desce proměřit pin 3 proti GND a pin 1 proti +3V3.

### OB-02, P2, RIZIKO: SEL_L (PB6) může po resetu trvale hlásit stisk

- **Místo:** U5.29 `/SEL_L` (PB6), U5.27 `/NRESET` (PB4), U5.19 `/SW6` (PA9), U5.20 `/SW7` (PA10).
- **Důkaz:** datasheet STM32G431 s. 60, pozn. 6: vysoká úroveň na PA9 zapne na PB6 odpor 5,1 kΩ k zemi, PA10 dělá totéž na PB4. PA9 a PA10 drží v klidu R22+R26 a R23+R27 na 3,3 V. `/SEL_L` nemá vnější pull-up.
- **Dopad:** vnitřní pull-up (řádově 40 kΩ) proti 5,1 kΩ dá asi 0,4 V, tedy „stisknuto“. U `/NRESET` to jen drží modul v resetu, dokud ho firmware nezačne budit.
- **Oprava:** ve firmwaru hned po startu nastavit `UCPD1_DBDIS=1` v `PWR_CR3`. Deska se měnit nemusí.
- **Ověření:** po startu změřit `/SEL_L` bez stisku, má být blízko 3,3 V.

### OB-03, P2, RIZIKO: polarita baterie sedí jen podle fotky

- **Místo:** J3 (204,43; 66,90), pin 1 = BAT+, pin 2 = GND.
- **Důkaz:** výkres JST eSH s. 2 má na straně s okénky a vodiči nahoru obvod č. 1 vlevo. Na fotce LaskaKit (902545) je v této poloze vlevo červený vodič, tedy plus na pinu 1. To s deskou souhlasí.
- **Dopad:** LaskaKit píše, že fotky jsou ilustrační. V zapojení není ochrana proti přepólování a deska nemá u J3 popisek `+`/`-`. Přepólování by zničilo U1.
- **Oprava:** před prvním připojením změřit konektor multimetrem. Při nejbližší úpravě desky doplnit popisek.

### OB-04, P3, POTVRZENO: C4/C5 mají v BOM jinou hodnotu než v desce

- **Důkaz:** schéma i PCB `47nF 2kV`, BOM CSV i XLSX `2.2nF 2kV (puv. 47nF)`. Odkazovaný 1206GC222KAT1A je 2,2 nF, 2 kV, X7R, 1206, takže s BOM sedí.
- **Dopad:** jen v dokumentaci. Měď ani pouzdro se nemění a podle OB-05 jsou tyto kondenzátory přemostěné. Starší hodnocení P1 je přehnané.
- **Oprava:** přepsat hodnotu ve schématu a přenést ji do PCB.

### OB-05, P3, POTVRZENO: R10 a R14 mají v BOM špatný popis a přemosťují filtr stínění

- **Místo:** R10 (175,9; 89,3) `SH_GND2`-`GND`, R14 (133,59; 91,4) `SH_GND1`-`GND`.
- **Důkaz:** BOM píše „propojka USB D+/D-“. To platí jen pro R12 a R13.
- **Dopad:** při osazení 0R jsou R11/R15 (1M) a C4/C5 bez účinku. Funkci to nevadí.
- **Oprava:** rozhodnout. Pro přímé spojení stínění nechat R10/R14, pro 1M s kondenzátorem dát R10/R14 jako DNP. Opravit popis.

### OB-06, P3, POTVRZENO: VBUS_SENSE nejde měřit přes ADC

- **Důkaz:** `/VBUS_SENSE` je na PB5 (U5.28). Datasheet s. 59 u PB5 žádný ADC vstup neuvádí. BOM píše u R16 a R17 „ADC dělič“.
- **Dopad:** firmware pozná jen přítomnost USB. Dělič dá při 5 V 3,0 V, to na logickou jedničku stačí.
- **Oprava:** číst jako digitální vstup, opravit popis.

### OB-07, P3, POTVRZENO: chybný odkaz v popisu C1, C19

BOM píše „C11 je na 5V V_BUS“. Na `V_BUS` je C1, C11 je na `/VBAT_SENSE`. Koupený díl (50 V) vyhovuje. Opravit text.

### OB-08, P3, POTVRZENO: U2 je v odkazu náhrada Akyga, ne ST

- **Důkaz:** odkaz TME vede na `usblc6-2sc6-aks`. Datasheet Akyga rev. 1: stejné rozložení pinů (s. 4), SOT-23-6L, VRWM 5 V, kapacita proti zemi 0,5 pF (max. 0,8 pF), 3 A při nejvýš 22 V.
- **Dopad:** pro USB Full Speed vyhovuje. Ochrana je slabší než u ST, kde LCSC uvádí 17 V při 5 A.
- **Oprava:** není nutná. Originál ST je LCSC C7519.

### OB-09, P3, RIZIKO: pigtail může přijít jako RP-SMA

- **Důkaz:** název a jedna fotka LaskaKit ukazují SMA female s dutinkou, jiná fotka na stejné stránce konektor s kolíkem (RP-SMA female). Anténa z nRF24 modulu má na fotce kolík, je to SMA male.
- **Dopad:** SMA female k anténě pasuje. S RP-SMA by se střední vodič nespojil s ničím užitečným (kolík proti kolíku).
- **Oprava:** po dodání zkontrolovat, že pigtail má uprostřed dutinku. Zboží je teď vyprodané, BOM ho vede jako objednané.

### OB-10, P3, POTVRZENO: díly „máš doma“ nemají MPN, v BOM chybí drobnosti

- C10/C13/C17/C18, D1, D3, J4, SW1-SW4 a U3 nemají v BOM MPN ani odkaz, nejdou ověřit na dálku.
- U3 přeměřit: vývody po 2,0 mm, úchyty 8,3 mm. SW1-SW4: 6,5 x 4,5 mm.
- V BOM není programátor SWD (třeba ST-LINK), USB-C kabel ani šrouby M3. Pokud jsou doma, stačí je připsat.

## 1. Shoda BOM, schématu a PCB

- BOM CSV a XLSX: 37 řádků, porovnáno po buňkách.
- Všech 81 součástek je ve schématu i v PCB se stejnou hodnotou a footprintem.
- Počty v BOM sedí s výčtem referencí.
- Rozdíly: C4/C5 (OB-04). U7/U8 mají v BOM navíc „(FJ08K-S)“ (OB-01). H1-H4 v BOM nejsou, jsou to montážní díry.

## 2. Piny proti datasheetům

| Díl | Výsledek | Důkaz |
|---|---|---|
| U1 BQ24072 | PASS | SLUS810N s. 8-9. TS přes 10k, CE a TD na GND, EN2=1 a EN1=0 (limit podle ILIM), TMR volný = výchozí časovače. ILIM 1525/3300 = 0,46 A, nabíjení 890/2700 = 0,33 A |
| U2 | PASS | 1/6 D+, 3/4 D-, 2 GND, 5 VBUS_DATA; platí pro ST i Akyga |
| U3 | PASS | COM je prostřední vývod (C&K s. I-69, HX výkres). COM = OUT, poloha 1 = V_BAT, poloha 2 volná = vypnuto |
| U4 TPS63021 | PASS | SLVS916I s. 4. FB na výstupu, EN a PS/SYNC na VINA, PG volný (povoleno), C8 100 nF je pod limitem 0,22 µF |
| U5 STM32G431KBT6 | PASS | DS12589 s. 44 a 52-60, tabulka níže |
| U6 E28 | PASS | Manuál Ebyte s. 5. MISO_TX je výstup modulu a jde na PA6 (MISO), MOSI_RX vstup z PA7 (MOSI), SCK PA5, NSS PA4. NRESET PB4, BUSY PB0, DIO1 PB3, DIO2 a DIO3 volné |
| U7, U8 | PASS pro COM-09032 | Krajní vývody +3V3A a GND, běžec na ADC. S FJ08K-S neplatí (OB-01) |
| SW1-SW4 | PASS | KiCad `SW_PUSH_6mm` má spojené vývody vzdálené 6,5 mm, na desce tedy 1-3 a 2-4. Dvojice 1-4 je úhlopříčka, spíná správně i po otočení |
| J1, J2 | PASS | Výkres GCT rev. B4. CC1 a CC2 mají každý vlastní 5,1 kΩ. Na J2 jsou D+/D- volné, je jen nabíjecí |
| J3 | PASS | Číslování sedí s JST eSH s. 3; polarita viz OB-03 |
| J4 | Zapojení PASS, popisky **FAIL** | 1 = 3V3, 2 = SWCLK, 3 = GND, 4 = SWDIO, 5 = NRST; potisk je posunutý (OB-11) |
| D1, D2, D3 | PASS | Pad 1 = katoda |

U5 po pinech:

| Pin | Funkce | Síť | Pin | Funkce | Síť |
|---|---|---|---|---|---|
| 1 | VDD | +3V3 | 17 | VDD | +3V3 |
| 2 | PF0 | SW8 | 18 | PA8 | SW5 |
| 3 | PF1, ADC2_IN10 | VBAT_SENSE | 19 | PA9 | SW6 |
| 4 | PG10-NRST | NRST | 20 | PA10 | SW7 |
| 5 | PA0, ADC12_IN1 | VL | 21 | PA11, USB_DM | D- |
| 6 | PA1, ADC12_IN2 | HL | 22 | PA12, USB_DP | D+ |
| 7 | PA2, ADC1_IN3 | HR | 23 | PA13 | SWDIO |
| 8 | PA3, ADC1_IN4 | VR | 24 | PA14 | SWCLK |
| 9 | PA4 | NSS | 25 | PA15 | volný |
| 10 | PA5, SPI1_SCK | SCK | 26 | PB3 | DIO1 |
| 11 | PA6, SPI1_MISO | MISO | 27 | PB4 | NRESET |
| 12 | PA7, SPI1_MOSI | MOSI | 28 | PB5 | VBUS_SENSE |
| 13 | PB0 | BUSY | 29 | PB6 | SEL_L |
| 14 | VSSA | GND | 30 | PB7 | SEL_R |
| 15 | VDDA/VREF+ | +3V3A | 31 | PB8-BOOT0 | 10k na GND |
| 16 | VSS | GND | 32 | VSS | GND |

## 3. Footprinty

| Díl | Výsledek | Porovnání |
|---|---|---|
| Pasivní díly, LED, D2, U2, U5, J1-J4 | PASS | Plošky shodné s knihovnou KiCad 10 (největší odchylka 0,0 mm), porovnáno skriptem |
| J1, J2 USB4105 | PASS | Výkres GCT: hrana desky 2,60 mm od předních úchytů, tj. y = 95,95 (J1) a 95,98 (J2). Skutečná hrana je y = 96 |
| D2 SMF | PASS | Vishay 85881 s. 5: plošky 1,3 x 1,4 mm, rozteč 2,9 mm |
| U1 VQFN-16 | PASS | TI RGT0016C: rozteč 0,5, plošky 0,24 x 0,6 (na desce 0,25 x 0,875, delší pro ruční pájení), EP 1,68 (na desce 1,6) |
| U4 VSON-14 | PASS | TI 4210895-2/E: plošky 0,24 x 0,6, rozteč 0,5, řady 2,8 mm |
| L1 NRS4018 | PASS | Taiyo Yuden: mezera 1,6 mm, výška 3,7 mm. Na desce 1,6 a 3,9 mm, plošky prodloužené ven na ruční pájení |
| U3 SK12D07VG4 | PASS | Výkres HX: rozteč 2,0, úchyty 8,3 mm, vývod 0,5 x 0,3, úchyt 1,2 x 0,4 mm. Díry 0,8 a 1,4 mm stačí |
| U6 E28 | PASS | Ebyte s. 5: šířka 15,0, rozteč 1,27, pin 1 je 2,69 mm od hrany. Plošky 2,5 x 1,0 mm přesahují modul o 0,95 mm |
| SW1-SW4 | PASS | 6,5 x 4,5 mm, díra 1,1 mm, stejné jako KiCad `SW_PUSH_6mm` |
| U7, U8 | **FAIL pro FJ08K-S** | OB-01 |

Páčka U3 je dlouhá 4 mm od těla a přesahuje hranu desky asi o 1,9 mm. Hodí se to vědět při návrhu krabičky.

## 4. Dostupnost náhrad u JLCPCB (29. 12. 2026)

| Díl | Číslo | Sklad |
|---|---|---|
| U1 | C140288 (BQ24072RGTR, stejný čip) | 4828 |
| U2 | C7519 (ST) | 32851 |
| U4 | C202140 (DSJR) / C2070616 (DSJT, stejný čip) | 0 / 325 |
| U5 | C529357 | 143 |
| U6 | C17916848 | 210 |
| L1 | C92959 | 3327 |
| J1, J2 | C3020560 | 3873 |
| J3 | C160402 | 146784 |
| C4, C5 | C2181967 | 0 |

TPS63020DSJR je skladem, ale má nastavitelný výstup a bez děliče na FB ho nejde použít.

## 5. Napěťové rezervy a DC bias

| Místo | Napětí | Díl | Hodnocení |
|---|---|---|---|
| C1, V_BUS | 5 V | 1 µF 50 V | Rezerva 10x, datasheet chce 1-10 µF |
| C2, OUT | asi 4,4 V | 4,7 µF 35 V | Na spodní hranici 4,7-47 µF, se zapnutým vypínačem je k němu paralelně C6 a C7 |
| C3, BAT | 4,2 V | 4,7 µF 35 V | Na spodní hranici 4,7-47 µF |
| C6, C7, vstup U4 | asi 4,4 V | 2x 10 µF 16 V | TI doporučuje 10 µF. I při ztrátě 50 % zbude 10 µF |
| C10, C13, C17, C18, výstup U4 | 3,3 V | 4x 22 µF 25 V | TI počítá se ztrátou až 50 % už u 3x 22 µF; zbylo by 44 µF |
| C4, C5 | stínění | 2 kV | Vyhovuje |

Křivky DC bias konkrétních dílů jsem nezískal, ztráta 50 % je předpoklad.

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| CTRL-01: C4/C5 se liší | PLATÍ, ale P3 | OB-04; hlavní agent potvrdil, že Gerbery odpovídají desce |
| CTRL-02: u U2.5 není 100 nF | PLATÍ | Na `VBUS_DATA` jsou jen J1, U2.5 a R16. Závažnost posuzuje jiná část auditu |
| `AUDIT_TODO.md`: U1 nemá pastu na EP | NEPLATÍ | `pads.csv`: 4 okénka 0,69 x 0,69 mm, 74 % plochy |
| CTRL-04: polarita J3 | OTEVŘENO | Podle fotky sedí, změřit (OB-03) |
| CTRL-05: modul bere asi 120 mA a U3 nemá rezervu | NEPLATÍ v uvedené výši | Ebyte s. 3: vysílání typicky 45 mA. U3 snese 0,3 A |
| CTRL-05: VBAT_SENSE je na ADC2_IN10 | PLATÍ | Datasheet, tabulka 12, PF1 |
| CTRL-09: chybí popisky | PLATÍ | `texts.txt` obsahuje jen 5 popisků u J4, a ty jsou navíc posunuté (OB-11) |
| CTRL-10: U3 a U6 nemají courtyard | PLATÍ | V PCB u nich není žádná grafika na CrtYd |
| `kontrola_pred_objednanim.md` kap. 4: „v pořádku“ | NEPLATÍ | OB-01, OB-11 |

## NEOVĚŘENO

- Stránky TME: vrací 403. Díly jsou ověřené z MPN v odkazu a z katalogu JLCPCB, ceny a sklad TME ne.
- Inzerát AliExpress k U6: neotevřen. Po dodání zkontrolovat, že jde o SX a ne o delší verzi S.
- Díly z domácích zásob: bez MPN (OB-10).
- Rozměry současné dodávky SparkFun COM-09032: datasheet nemá výkres.
- Křivky DC bias a generace konektoru IPEX na modulu (Ebyte píše jen „IPEX“).
