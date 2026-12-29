# Audit FC v1 - agent A: napájení, proudy, teplo

Deska `HW/Dron/Dron.kicad_pcb`, sha256 `767a258e...`. Měřeno z kopie desky a z `data/pads.csv`, `data/vias.csv`, `data/reexport/netlist.net`. Výpočty: `A_vypocty.csv` (oddělovač `;`).
Odpory cest jsou z vlastního rastrového výpočtu (síť 0,1 mm, měď 35 µm, 20 °C, pokovení prokovu 18 µm, odhad přesnosti ±15 %). Nic není změřeno na hardwaru.

## Verdikt

**Žádný nález P0 ani P1.** Napájení je zapojené správně a pro skutečný odběr (asi 0,2-0,6 A) má velkou rezervu. Změna kompenzace TPS54331D z TODO **není nutná**.

## Nálezy

### FA-01 (P2, RIZIKO) Napájení přes SWD pin 3V3 překračuje limit LDO
- Místo: J3.1 (`+3V3`), IC1.5 -> IC1.1, `+5V_SYS`.
- Důkaz: RT9080 abs. max. `VOUT to VIN` = -6,5 až **0,3 V** (`RT9080-33GJ5_Datasheet.pdf`, kap. 10, str. 5). Při cizích 3,3 V na J3.1 bez baterie a USB teče proud zpět přes tranzistor LDO do `+5V_SYS` a do GPS desky (J2.1). D2 a D3 ho dál nepustí.
- Proti nálezu: BOM předepisuje ST-LINK z Nuclea (CN4). Tam je pin 1 `VDD_TARGET`, tedy vstup "VDD from application" (ST UM1724, tabulka CN4), a nenapájí. Riziko je jen u klonů ST-LINK/V2 s výstupem 3,3 V.
- Oprava: bez změny desky. Pravidlo: na J3.1 nikdy nepřivádět napětí, desku při programování napájet z USB. Volitelně popisek `VREF`.
- Ověření: bez napájení FC změřit, že programátor nemá na pinu 1 napětí.

### FA-02 (P2, RIZIKO) Vstup +BATT nemá pojistku
- Místo: J1.1 -> cesta 0,508 mm na B.Cu -> D4, C1, C2, C3, U1.2, R1, R6.
- Důkaz: v netlistu není na `+BATT` žádný sériový prvek. Na ESC je J1.1 přímo na `+BATT` za bočníkem R4, také bez pojistky. Cesta snese 1,46 A při +10 K (IPC-2221), kontakt JST-GH má katalogově asi 1 A (v auditu neověřeno). Zkrat na FC (např. prasklý C1/C2) napájí 4S akumulátor bez omezení.
- Provozní proud je přitom jen asi 0,1-0,25 A, takže za normálního provozu je cesta v pořádku.
- Oprava: tavná pojistka 1-1,5 A do vodiče č. 1 kabelu J1, nebo v příští revizi pouzdro 1206 hned za J1.1. První zapnutí přes smoke stopper nebo zdroj s limitem 0,3 A.
- Ověření: kontrola kabelu; proud naprázdno.

### FA-03 (P2, RIZIKO) Velká spínací smyčka měniče přímo pod rádiem E28
- Místo: U1, C1-C3, D1 na B.Cu; U7 na F.Cu.
- Důkaz: smyčka C2 -> U1.2 -> U1.8 -> D1 -> C2 má mezi středy plošek asi **50 mm²**, přes C3 (10 nF) asi 37 mm². U1.2 je 3,6 mm od C3, **5,9 mm** od C2 a 8,7 mm od C1. In2 je pod měničem vyříznutá, nejbližší souvislá zem je In1 asi 1,4 mm daleko. Obrys modulu U7 (x 175,9-193,8, y 47,6-62,7) leží nad C1, C2, C3, D4 a cestou `+BATT`. Datasheet E28 (kap. 4.1) žádá modul co nejdál od napájecích obvodů.
- Proti nálezu: In1 (GND) leží mezi měničem a rádiem, proud je malý, spínací uzel má jen asi 53 mm² a končí 3,4 mm od obrysu modulu. IMU je 14 mm daleko. Měnič fungovat bude, jde o rušení a dosah rádia.
- Oprava: přisunout C2 nebo nový 4,7-10 µF k U1.2 a GND konec blíž k D1.2, přidat GND prokovy u C2.2/C3.2/D1.2.
- Ověření: osciloskop na U1.8 s krátkou zemí (překmit pod 30 V); RSSI rádia na baterii a na USB.

### FA-04 (P2, POTVRZENO) Blokování rádia U7 nemá blízký prokov na zem
- Místo: C33.2 (177,1; 64,7), C29.2 (177,1; 66,5), U7.2 (179,95; 62,36), F.Cu.
- Důkaz: nejbližší GND prokov je od C33.2 **7,7 mm**, od C29.2 **6,6 mm** a od U7.2 **5,0 mm**. Kondenzátory samotné jsou blízko: C33 100 nF 2,3 mm a C29 10 µF 4,1 mm od U7.1.
- Dopad: vyšší indukčnost blokování, horší šum a citlivost rádia. Stejnosměrně je zem v pořádku.
- Oprava: 2 GND prokovy u C33.2/C29.2 a po jednom u U7.2 a U7.7.
- Ověření: znovu spočítat vzdálenosti z `vias.csv`.

### FA-05 (P2, POTVRZENO) VSSA (U2.12) je na zem připojená dlouhou tenkou cestou
- Místo: U2.12 -> F.Cu 0,127 mm -> (147,6; 61,7).
- Důkaz: cesta má **7,0 mm** (0,783 + 1,106 + 4,707 + 0,400) a teprve pak se napojí na plochu GND. Většina proudu (67 %) jde prokovem u (142,0; 61,8). Odpor J1.2 -> U2.12 vychází **27 mΩ**, u sousedních VSS jen 3-5 mΩ. C18/C19 (VDDA) mají zem jinde, na prokovech u x 148,7, takže smyčka VDDA-C19-VSSA je dlouhá.
- Dopad: víc šumu na ADC (napětí baterie, proud) a na napájení PLL. Funkci to neohrozí.
- Oprava: GND prokov co nejblíž U2.12 a spojení se zemí C19.2.
- Ověření: přeměřit vzdálenost; na desce šum `VBAT_SENSE` v Betaflightu.

### FA-06 (P3, RIZIKO) U C8/C9 chybí konkrétní typ, kapacita při 5 V není známá
- Důkaz: BOM uvádí jen "1206 47uF 16V X5R". Datasheet TI počítá u 2x 47 µF už při 3,3 V jen s 54 µF.
- Limit: s osazenou kompenzací zůstane přechod pod doporučenými 25 kHz, když je účinná kapacita při 5 V aspoň asi **33 µF dohromady**. Pod ní je smyčka pořád stabilní, jen mimo doporučení TI.
- Oprava: vybrat typ s křivkou DC bias a aspoň 17 µF na kus při 5 V.

### FA-07 (P3, POTVRZENO) Náhrada SS34 nemusí pasovat na plošky SMA
- Důkaz: deska má D1-D3 v `D_SMA`. Vishay SS34 je v pouzdře **SMC (DO-214AB)** (vishay.com/docs/88751/ss32.pdf). Diodes má `B340A` v SMA, ale `B340` bez A v SMC (ds30923).
- Oprava: v BOM nechat `B340A-13-F`, u SS34 připsat "jen pouzdro SMA".

### FA-08 (P3, POTVRZENO) Cesta +BATT vede zakázanou oblastí a DRC to nehlásí
- Místo: In2.Cu, 0,127 mm, (188,8; 59,4) -> (169,9; 59,4) -> (154,1; 75,2), celkem 41,3 mm.
- Důkaz: oblast na In2 (uuid `18b625a5...`) má `tracks not_allowed` a cesta v ní leží od x 177,1 asi do 168,8. `kicad-cli 10.0.1 pcb drc` přesto nehlásí nic, ani bez souboru `.kicad_dru`. "DRC = 0" tedy tuhle věc nepokrývá.
- Dopad: elektricky nevadí, teče tudy 0,25 mA. Při zkratu u R6 by se cesta ve vnitřní vrstvě přepálila.
- Oprava: přesunout cestu, nebo upravit oblast.

### FA-09 (P3, POTVRZENO) Dělič zpětné vazby je daleko od U1
- Důkaz: R4.2 je 11,9 mm a R5.1 11,6 mm od U1.5, síť VSENSE má 15,9 mm. Datasheet (obr. 8-16) kreslí dělič u čipu. Cesta nevede pod spínacím uzlem a odpor uzlu je jen 1,6 kΩ.
- Dopad: možné trochu větší zvlnění 5 V.
- Oprava: při další úpravě přesunout R4/R5 k U1.5. Samo o sobě to nestojí za přepracování.

### FA-10 (P3, RIZIKO) Cizích 5 V na TP9 se dostane na +BATT a do ESC
- Důkaz: TP9 je na `+5V` před D3. Cesta zpět: L1 -> U1.8 -> dioda horního tranzistoru -> U1.2 -> `+BATT` -> J1.1 -> ESC.
- Oprava: TP9 používat jen jako výstup, dopsat to k návodu.

### FA-11 (P3, RIZIKO) Posun zemí FC a ESC zkreslí měření proudu
- Důkaz: `/CURR_SENSE` má 20 mV/A a INA139 je vztažený k zemi ESC. Proud FC se vrací jediným vodičem J1.2. Při odhadu 0,25 A a 60 mΩ (kabel + kontakty) je posun 15 mV, tedy asi **0,75 A**.
- Oprava: `ibata_offset` kalibrovat se zapnutým FC, kabel krátký.

### FA-12 (P3, POTVRZENO) Zemnicí pin LDO má jeden můstek a žádný blízký prokov
- Důkaz: IC1.2 je s GND spojený jedním můstkem 0,5 mm, nejbližší prokov je 4,2 mm. Teplota i tak vyhoví (viz níže).
- Oprava: 2 GND prokovy hned vedle IC1.2.

### FA-13 (P3, RIZIKO) Zkrat kabelu GPS shodí celý FC
- Důkaz: J2.1 je přímo na `+5V_SYS`, stejně jako vstup LDO. Mezi nimi není pojistka ani omezení. U J2 na FC není kondenzátor (C10 je 39,6 mm), GPS deska má vlastní C1 a C2.
- Oprava: v příští revizi vratná pojistka 0,2-0,35 A u J2.1; teď kabel dobře zajistit.

### FA-14 (P3, POTVRZENO) Chyby v dokumentaci
- `HW/problemy_HW_vs_dokumentace.md` píše ORing "z bucku (D1), z USB (D2)". Správně je **D3 = buck, D2 = USB, D1 = catch dioda**. BOM to má správně.
- Bod 2.5 téhož souboru tvrdí, že GPS z USB neběží. Neplatí, J2.1 je na `+5V_SYS`; soubor to níž sám opravuje.

## Co je v pořádku (s důkazem)

### 1. Skutečný strom napájení (z netlistu)

| Větev | Cesta | Výsledek |
|---|---|---|
| `+BATT` | J1.1 -> D4.1, C1-C3, R1, R6, TP1, U1.2 | PASS, 23 mΩ z J1.1 na U1.2 |
| `+5V` | U1.8 -> L1 (D1, C4) -> C8, C9, R4, R8, R17, TP2, TP9, D3.2 | PASS, 0,9 mΩ na C8, 36 mΩ na D3 |
| `+5V_SYS` | D3.1 a D2.1 -> C10, IC1.1, IC1.3 (EN), J2.1, TP4 | PASS, 0,8 mΩ na IC1, 41 mΩ na J2 |
| `+5V_USB` | J4 VBUS -> C26, U4.5, D2.2 | PASS, 42 mΩ z J4 na D2 |
| `+3V3` | IC1.5 -> C11 -> rovina In2 -> U2, U3, U5.5, U6, U7, J3.1 | PASS, 12 mΩ na U2.19 a 26 mΩ na U2.48 (ostatní piny jen DRC) |
| `VDDA` / IMU VDD | FB1 -> C18, C19, U2.13 / FB2 -> C30, C31, U5.8 | PASS |

Bilance `+3V3`, nejhorší součet asi **187 mA**: STM32 102 mA (168 MHz, všechny periferie, 85 °C, DS8626 tab. 20) + 3x ADC 4,8 + E28 vysílání 45 + flash 25 + IMU 0,9 + BMP280 1,1 + pull-upy I2C 3 + LED asi 5. LDO dá 600 mA.
GPS deska: SAM-M10Q max. asi 13 mA + 2,3 mA, při startu až 100 mA (datasheet). LED D5 asi 3 mA. Bzučák asi 30 mA je odhad, typ není určený. Přijímač na TP9 záleží na typu.
Celkem z bucku asi 0,2-0,35 A, s přijímačem do 0,6 A. Buck má 3 A.

### 2. TPS54331D
- Piny 1-8 sedí s datasheetem (tab. 5-1). Pouzdro na B.Cu má správné pořadí pinů.
- Výstup 4,96 V (4,71-5,22 V s tolerancemi).
- UVLO: start 7,0 V, vypnutí 6,0 V. Pro 4S v pořádku, za letu FC nevypne. Vybitou baterii to nehlídá.
- EN: 3,1 V při 16,8 V; 5,2 V při 29,2 V. Limit je 6 V.
- Soft-start 4 ms (povoleno 1-10 ms). C4 100 nF přesně podle datasheetu.
- L1 SRP7028A-6R8M: Isat 8 A, Irms 4,5 A, 60 mΩ max. (údaje distributorů). Zvlnění 0,91 A, nejhůř 1,42 A. Proudový limit čipu je typicky 5,8 A, tedy pod Isat.
- Doba sepnutí 522 ns, minimum čipu 130 ns.
- Teplota: při 0,6 A jen asi +9 K, při 1 A +16 K, při 3 A asi +77 K (tabulkových 116 °C/W).
- D1 B340A: 40 V proti 16,8 V, ztráta 0,2 W při 0,6 A.

**Kompenzace (R3 29,4k, C6 1 nF, C7 47 pF)**, gm 92 µA/V, 12 A/V, vliv vzorkování zahrnutý:

| Účinná C8+C9 | Osazené hodnoty, 0,3 A | TI tabulka 49,9k/4,7n/39p, 0,3 A |
|---|---|---|
| 94 µF (bez poklesu) | 9,7 kHz, rezerva 56° | 14,7 kHz, 77° |
| 54 µF (hodnota TI) | 15,5 kHz, 63° | 24,9 kHz, 70° |
| 36 µF | 22,4 kHz, 64° | 36,1 kHz, 62° |
| 28 µF | 28,4 kHz, 64° | 44,8 kHz, 56° |
| 20 µF | 38,8 kHz, 61° | 58,9 kHz, 48° |
| Nejhorší kombinace tolerancí | 41° (při 5,7 kHz) | 39° (při 63,8 kHz) |

Tolerance gm ±30 % a zesílení ±20 % jsou můj předpoklad, datasheet je neudává. Model platí pro spojitý režim. Pod asi 0,45 A jede měnič přerušovaně, tam rezerva není spočítaná.
**Rozhodnutí: úkol z TODO není nutný.** Hodnoty TI z tabulky jsou pro 2x 33 µF. S málo kapacitními kondenzátory by přechod vyšel výš než doporučených 25 kHz, takže by šlo spíš o zhoršení.

### 3. TVS D4 SMF18A
- Pracovní napětí 18 V > 16,8 V (i 17,4 V u LiHV). Průraz od 20 V, omezení 29,2 V při 6,8 A. U1 má abs. max. 30 V, doporučeno 28 V. Rezerva při plné špičce je jen 0,8 V, ale před FC je na ESC SMCJ18A, další SMF18A a 1000 µF.
- D4 je na trase před C1, C2 i U1. Katoda na `+BATT` je správně.

### 4. LDO

| Stav | Vin LDO | Rezerva nad 3,3 V (+2 %) | Oteplení při 187 mA |
|---|---|---|---|
| Baterie, max. | 4,84 V | 1,47 V | 29-54 K |
| USB 5,25 V | 4,95 V | 1,58 V | 31-58 K |
| USB 4,75 V | 4,35 V | 0,98 V | 20-37 K |
| USB 4,40 V | 4,00 V | 0,63 V | 13-25 K |

- RT9080: Vin max. 5,5 V, úbytek max. 0,53 V při 600 mA. AP2112K: Vin 2,5-6 V, úbytek max. 0,2 V při 300 mA. Obě verze vyhoví, při okolí 45 °C asi do 103 °C.
- Piny obou typů sedí (1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT). Nezapojený pin 4 je v pořádku, `RT9080-33GJ5` nemá SNS.
- EN je na VIN (práh 0,9 V, resp. 1,5 V). Vstup C10 1 µF a výstup C11 4,7 µF splňují minimum 1 µF obou výrobců.

### 5. ORing a zpětné proudy

| Stav | Chování |
|---|---|
| Jen baterie | Buck -> D3 -> `+5V_SYS`. D2 nepustí proud do USB. |
| Jen USB | D2 -> `+5V_SYS`. FC i GPS běží. `+5V` je bez napětí, tedy bez bzučáku, LED D5 a TP9. |
| USB + baterie | Napájí vyšší napětí, zpětný proud nikam neteče. |
| Napájení přes J3.1 | Viz FA-01. |
| Cizích 5 V na TP9 | Viz FA-10. |

### 6. Cesty a prokovy
- `+BATT` 0,508 mm: 1,46 A při +10 K. `+5V` 0,762 mm na In2: 0,98 A (35 µm) nebo 0,54 A (0,5 oz). `+5V_SYS` 0,508 mm na In2: 0,40 A (0,5 oz).
- I s vnitřní mědí 0,5 oz to stačí, 1 oz není nutné objednávat.
- `+5V` k D3 jde třemi prokovy, k J2 a TP9 po jednom. Při desetinách ampéru v pořádku.
- Zóny nemají úzké hrdlo, které by omezilo proud.

### 7. Blokovací kondenzátory (vzdálenost středů plošek)

| Pin | Kondenzátor | Vzdálenost |
|---|---|---|
| U2.1 VBAT | C16 100 nF | 2,6 mm |
| U2.19 | C13 100 nF, C17 4,7 µF | 2,0 / 3,8 mm |
| U2.32 | C14 100 nF | 1,8 mm |
| U2.48 | C15 100 nF | 1,5 mm |
| U2.64 | C16 100 nF | 1,5 mm |
| U2.13 VDDA | C19 100 nF, C18 1 µF | 2,3 / 3,9 mm |
| U2.31, U2.47 VCAP | C20, C21 2,2 µF | 2,2 / 2,1 mm |
| U5.8, U5.5 | C31 2,2 µF, C30 100 nF; C32 10 nF | 1,9 / 3,7; 1,6 mm |
| U3.8 flash | **C28 100 nF** | **1,6 mm** |
| U6.6, U6.8 | C34 100 nF | 1,9 mm |
| U7.1 rádio | C33 100 nF, C29 10 µF | 2,3 / 4,1 mm |

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| Kompenzaci TPS54331D je nutné přepočítat (`AUDIT_TODO.md`) | **NEPLATÍ** | Rezerva 56-64°, tabulka výše |
| Přechod je asi 19 kHz (`kontrola_pred_objednanim.md`) | PLATÍ přibližně | 15,5 kHz při 54 µF, 19 kHz odpovídá asi 43 µF |
| Flash U3 má 100 nF až 8,5 mm daleko | **NEPLATÍ** | C28 je 1,6 mm od U3.8 |
| AP2112K je pinově shodná náhrada | PLATÍ | datasheet DS39724, SOT25 |
| Tenká `+BATT` vede zakázanou oblastí | PLATÍ, nevadí | FA-08; současné DRC to nehlásí |
| ORing je přes D1 (buck) a D2 (USB) | **NEPLATÍ** | je to D3 a D2 |
| GPS z USB neběží (bod 2.5) | **NEPLATÍ** | J2.1 na `+5V_SYS` |
| Na TP9 není z USB 5 V | PLATÍ | TP9 je na `+5V` před D3 |

## NEOVĚŘENO
- Skutečná kapacita C8/C9 při 5 V: v BOM není typ a křivku jsem nenašel. Proto rozsah 20-94 µF.
- Smyčka měniče v přerušovaném režimu, zvlnění, překmit na U1.8, špičky při připojení baterie a teploty: chce to měření na desce.
- Bzučák: typ není určený. Na R17 47 Ω ztratí při 30 mA asi 1,4 V, takže může hrát tišeji.
- Datasheet SMF18A a L1 od výrobce jsem neotevřel, hodnoty jsou z výpisů distributorů. Limit kontaktů JST-GH je z paměti.
- Skutečná délka a průřez kabelu J1.
