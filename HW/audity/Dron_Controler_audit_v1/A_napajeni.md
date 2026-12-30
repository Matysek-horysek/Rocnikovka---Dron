# Audit ovladače v1 - agent A: napájení, baterie, ochrany, proudy, teplo

Deska `HW/Dron_Controler/Dron_Controler.kicad_pcb` (sha256 `e78ba1db...`). Měřeno z kopie desky a z `data/pads.csv`, `data/vias.csv`, `data/reexport/netlist.net`. Výpočty: `A_vypocty.csv` (oddělovač `;`).
Odpory cest jsou z vlastního rastrového výpočtu (síť 0,1 mm, měď 35 µm, 20 °C, odhad přesnosti ±15 %). `pcb-toolkit` není k dispozici. Nic není změřeno na hardwaru.

## Verdikt

**Žádný nález P0 ani P1.** Napájení je zapojené správně a pro skutečný odběr (asi 70-120 mA z baterie) má velkou rezervu. Před prvním připojením baterie je nutné změřit polaritu konektoru (OA-02).

Počty: P0 0, P1 0, P2 2, P3 6.

## Nálezy

### OA-01 (P2, RIZIKO) Pin EN2 nabíječky je přímo na V_BUS, a ruší tak její odolnost do 28 V
- Místo: U1.5 (`EN2`), síť `V_BUS`, B.Cu, (168,80; 72,29); schéma `Dron_Controler.kicad_sch:19144`.
- Důkaz: TI SLUS810N, kap. 8.1 (str. 10): pin `IN` snese 28 V, ale `EN2` jen **7 V**. TI ve vlastním zapojení (obr. 10-12, str. 38) připojuje EN2 na **OUT**, ne na vstup. D2 (SMF5V0A) začíná vést při 6,40-7,1 V a při 21,7 A drží 9,2 V (Vishay 85881), takže 7 V spolehlivě nezaručí.
- Dopad: při vadném zdroji nebo překmitu při zasunutí kabelu může EN2 překročit limit. Ochrana proti přepětí uvnitř U1 (6,6 V) tento pin nechrání.
- Proti nálezu: zdroj USB-C dává s 5k1 na CC jen 5 V a krátké překmity D2 uřízne těsně kolem 7 V. S normální 5V nabíječkou se nic nestane, proto ne P1.
- Oprava: přepojit U1.5 z `V_BUS` na `OUT` (jako TI). Funkce zůstane stejná, režim ILIM. Bez změny desky: nabíjet jen z běžného 5V USB zdroje, nikdy z laboratorního zdroje nastaveného nad 5,5 V.
- Ověření: v netlistu U1.5 na `OUT`; na desce osciloskopem špička na `V_BUS` při zasunutí kabelu pod 7 V.

### OA-02 (P2, RIZIKO) Baterie nemá ochranu proti přepólování a polarita není na desce vyznačená
- Místo: J3, B.Cu; J3.1 (202,43; 66,40) = baterie +, J3.2 (202,43; 67,40) = GND; schéma `:19430`.
- Důkaz: J3.1 vede přímo na U1.2, U1.3 a C3, bez jakéhokoli prvku v sérii. `BAT` snese nejméně **-0,3 V** (SLUS810N, kap. 8.1). U J3 není na potisku `+` ani `-` (`data/texts.txt`).
- Dopad: opačně zapojená baterie nejspíš zničí U1. Proud pak omezí jen ochrana v baterii.
- Proti nálezu: na fotkách prodejce (LaskaKit 902545, JST-SH) je červený vodič na straně kontaktu č. 1 podle výkresu JST eSH (str. 2). To **odpovídá** J3.1 = plus. Stránka ale polaritu nikde neuvádí a fotka není záruka pro koupený kus.
- Oprava: před prvním připojením změřit multimetrem, že na pozici J3.1 je plus. Při opačné polaritě přehodit kontakty v konektoru. Do příští revize popisky `+`/`-` a P-MOSFET proti přepólování.
- Ověření: +3,0 až +4,2 V mezi pozicí 1 a 2 volného konektoru; teprve pak zapojit.

### OA-03 (P3, POTVRZENO) R10 a R14 (0R) vyřazují celý člen stínění
- Místo: R10 (175,90; 89,30) paralelně s R11 a C4; R14 (133,59; 91,40) paralelně s R15 a C5; schéma `:14778`, `:13571`.
- Důkaz: netlist, `SH_GND2` = C4.2, J2.SH, R10.1, R11.1 a `SH_GND1` = C5.2, J1.SH, R14.1, R15.1; druhé konce jsou na GND.
- Dopad: stínění obou USB je natvrdo na GND. Pro malé bateriové zařízení je to v pořádku. R11, R15, C4 a C5 nemají žádný účinek, a proto **nevadí ani rozdíl 47 nF (schéma) a 2,2 nF (BOM)**.
- Oprava: osadit R10 a R14, zbylé čtyři díly není nutné kupovat. Kdo chce oddělené stínění, musí naopak R10 a R14 vynechat. Hodnotu C4/C5 sjednotit jen kvůli pořádku.
- Ověření: ohmmetr mezi pláštěm J1/J2 a GND, asi 0 Ω.

### OA-04 (P3, RIZIKO) VBUS_SENSE po vytažení kabelu J1 nemusí spadnout do nuly
- Místo: R16/R17, C9, U5.28 (PB5), U2.5, síť `VBUS_DATA`.
- Důkaz: když má MCU zapnutý pull-up na D+, teče proud přes diodu v U2 (I/O -> VBUS) do `VBUS_DATA`. Na PB5 vychází **1,6-1,7 V**. Zaručená nula je pod 0,99 V a zaručená jednička nad 2,31 V (DS12589, tab. 53).
- Dopad: firmware nemusí poznat odpojení USB. Napájení to neohrozí.
- Oprava (firmware): po uspání sběrnice vypnout pull-up D+, počkat asi 50 ms a pak číst PB5. PB5 je jen digitální vstup.
- Ověření: změřit PB5 s vytaženým kabelem a zapnutým USB.

### OA-05 (P3, RIZIKO) Napájení přes SWD pin 3V3
- Místo: J4.1 -> `+3V3` -> U4.4/U4.5.
- Důkaz: J4.1 je přímo na výstupu měniče. U4 běží trvale v PWM (PS/SYNC = VINA) a datasheet neuvádí, jak se chová s cizím napětím na výstupu.
- Dopad: při zapnutém U3 by se dva zdroje 3,3 V mohly přetahovat.
- Oprava: J4.1 používat jen jako referenci napětí pro ST-LINK. Programátor, který na pinu 3,3 V sám dodává, zapojit bez tohoto vodiče.
- Ověření: před připojením změřit, že programátor na pinu 1 nemá napětí.

### OA-06 (P3, POTVRZENO) Desku nic nevypne při vybité baterii, hlídá ji jen ochrana v článku
- Důkaz: BQ24072 nemá odpojení při podpětí a U4 pracuje až do 1,8 V (vypíná při 1,4-1,6 V). Prodejce udává ochranu článku proti vybití při 3,0 V, proti přebití (4,26 V) a zkratu.
- Dopad: zapomenutý zapnutý ovladač vybije článek na 3,0 V. S ochranou v článku to není nebezpečné. Článek **bez** ochrany by se zničil.
- Oprava: kupovat jen články s ochranou. Firmware: varování asi při 3,5 V, konec asi při 3,3 V. Při zapojeném J2 měří `VBAT_SENSE` výstup nabíječky, tedy asi o 0,2 V víc než článek.
- Ověření: laboratorním zdrojem na J3 snižovat napětí a sledovat varování.

### OA-07 (P3, POTVRZENO) Nabíjecí proud je mírně nad doporučením prodejce a teplota článku se neměří
- Důkaz: R2 = 2k7 dává 292 / **330** / 365 mA (min/typ/max). Prodejce doporučuje 300 mA nebo méně, uvádí i 650 mA pro rychlejší nabíjení a maximum 1 A. R9 = 10k na TS drží 0,75 V, tedy trvale v povoleném okně (postup podle SLUS810N, 10.2.2.3).
- Časovač (TMR volný): typicky 5 h, nejméně 4 h. Odhad nabíjení je typicky 3,5 h, v nejhorším případě asi 4,0 h. Kdyby časovač vypršel, D1 bude blikat asi 2 Hz a článek bude téměř plný.
- Oprava: žádná nutná. Nenabíjet pod 0 °C a bez dozoru. **Nezvyšovat R2** bez rezistoru na TMR, časovač by pak nestačil.
- Ověření: změřit proud do baterie a dobu do zhasnutí D1.

### OA-08 (P3, POTVRZENO) Chyba v poznámce BOM u C1
- Místo: `production/Dron_Controler_BOM.csv`, řádek `C1,C19`: "C11 je na 5V V_BUS".
- Důkaz: na `V_BUS` je C1, C11 je na `/VBAT_SENSE`. Hodnoty i napětí vyhovují.
- Oprava: přepsat C11 na C1.

## Co je v pořádku (s důkazem)

| Oblast | Výsledek |
|---|---|
| Režim U1 | EN2 = 1, EN1 = 0: proud určuje ILIM. CE = GND (nabíjení zapnuté), TD = GND (ukončení zapnuté), TMR volný = vnitřní čas. Odpovídá tab. 7-2 a kap. 9.3.5 |
| Vstupní proud | R1 = 3k3: 399 / **462** / 526 mA. Zdroj USB-C dává aspoň 500 mA, u nabíječky je rezerva. Jen krajní kus přesáhne 500 mA u starého portu PC, a to pouze když je opravdu potřeba |
| Nabíjecí napětí | 4,16-4,23 V, článek 4,2 V, jeho ochrana 4,26 V |
| Ukončení, předrážení | asi 33 mA; pod 3,0 V jen asi 33 mA |
| Výstup OUT | článek + 0,225 V, nejméně asi 3,4 V, nejvýš 4,5 V. U4 snese 5,5 V |
| Jen baterie 3,0-4,2 V | U4 drží 3,3 V, úbytek baterie -> U4 asi 24 mV ve špičce |
| USB + baterie | nejdřív se živí ovladač, zbytek jde do článku. 462 mA pokryje nabíjení i odběr ovladače |
| USB bez baterie | OUT asi 3,4 V, ovladač poběží. D1 může blikat, U1 hledá baterii |
| Vypnutý ovladač | nabíjí se dál, LED jsou před U3. Bez USB bere U1 z článku jen 4,3-6,5 µA |
| Jen J1, U3 vypnutý | deska se nenapájí. PB5 má 3,0 V (3,3 V při 5,5 V), limit bez napájení je 4,0 V (DS12589, tab. 14). Hostitel D+/D- jen stahuje k zemi |
| L1 | 2,2 µH je povoleno se 4x 22 µF (SLVS916I, tab. 1, str. 13), deska má přesně 4 kusy. Špička asi 0,3 A proti Isat 3 A |
| Kondenzátory U4 | TI počítá se ztrátou až 50 % kapacity. C6 + C7 a C10, C13, C17, C18 odpovídají doporučení TI |
| Zapojení U4 | VINA + EN + PS/SYNC + C8 100 nF přesně podle obr. 7; FB na VOUT; EP na GND, 6 prokovů |
| Layout U4 | C6 2,0 mm od VIN, C18 2,3 mm od VOUT, smyčky 4,3 a 4,6 mm², L1 asi 5 mm, plocha spínacích uzlů po 20 mm², pod měničem celistvá zem In1 |
| Zvlnění +3V3 | výpočtem 0,2 mV bez vlivu ESR/ESL. ADC je za FB1 a joysticky mají stejnou referenci |
| U3 | špička asi 0,12 A, tedy 40 % z 0,3 A |
| J3 | JST-SH 1,0 A na kontakt při AWG 28 (JST eSH, str. 1). Špička 0,12 A, nabíjení 0,37 A |
| Cesty 0,508 mm | 1,46 A při +10 K; největší proud je asi 0,53 A |
| Teplo | U1 typicky 0,5 W a +23 K, nejhůř 1,1 W a +48 K. U4 asi 40 mW a +2 K |
| D2 | hned u J2, na síti `V_BUS`, správně otočená (D2.1 = `V_BUS`) |
| FB1 | rezonance s C19, C20, C23, C24 odhadem 110-220 kHz, Q asi 2-4. Měnič spíná na 2,4 MHz, takže ji nebudí |

## Výdrž na baterii (ODHAD, firmware neexistuje)

Počítáno 1000 mAh x 0,85 a účinnost odečtená z obr. 11 TI. Rádio podle datasheetu E28: vysílání 45 mA, příjem 10 mA (str. 3).

| Stav | Proud z baterie (3,7 V) | Výdrž |
|---|---|---|
| Úsporný (MCU 24 MHz, jen příjem) | 26 mA | asi 33 h |
| Typický (MCU 170 MHz, vysílání 50 % času) | 67 mA | asi 13 h |
| Nejhorší (vysílání trvale, MCU maximum) | 97 mA | asi 9 h |

## Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| `VINA` bez spoje na VIN je v pořádku | PLATÍ | SLVS916I, obr. 7, str. 13 |
| Nabíjení asi 330 mA, vstup asi 470 mA | PLATÍ | 330 mA a 462 mA typicky |
| CTRL-01: rozdíl C4/C5 je blokátor P1 | NEPLATÍ jako blokátor | hodnoty se liší, ale díly přemosťuje 0R (OA-03) |
| CTRL-04: riziko přepólování J3 | PLATÍ, OTEVŘENO | OA-02; fotky prodejce navíc ukazují shodnou polaritu |
| CTRL-05: špička asi 180 mA a rádio 120 mA | NEPLATÍ | rádio má podle datasheetu 45 mA, celek asi 0,12 A z baterie |
| CTRL-05: U3 má jen 0,3 A | PLATÍ, nevadí | využití 40 % |
| CTRL-06: napájecí cesty přes mezeru In2 | PLATÍ, nevadí | jde o stejnosměrné sítě; `/SWCLK` tady neposuzováno |
| Chybí okna pasty na EP U1 | NEPLATÍ | 4 okna 0,69 x 0,69 mm = 74 % plochy (`pads.csv`) |
| CTRL-02: chybí 100 nF u U2.5 | PLATÍ | na `VBUS_DATA` není kondenzátor; ST ho má v obr. 17. Dopad jen na ESD |
| CTRL-09: chybí popisky J3, U3, J1/J2 | PLATÍ | `data/texts.txt` má jen 5 textů u J4 |
| Polaritu baterie ověřit multimetrem (`AUDIT_TODO.md`, ř. 70) | OTEVŘENO | jde udělat až s kusem v ruce |

## NEOVĚŘENO
- Skutečná polarita a ochrana koupené baterie: jen stránka a fotky prodejce, datasheet článku není.
- Kapacita kondenzátorů pod napětím: křivky pro CL10A106MO8NQNC se nenašly a u 22 µF "doma" není znám typ. Použit limit TI -50 %.
- Kontakt U3 "doma": katalogy se rozcházejí (0,3 A a 0,5 A), počítáno s 0,3 A. Odpor 30 mΩ je z příbuzného typu.
- Isat a odpor L1: jen katalogové kopie, ne přímo PDF Taiyo Yuden. Parametry FB1: odhad.
- Překmit na `V_BUS` při zasunutí, chování U4 s cizím napětím na výstupu a skutečné oteplení: jen měřením.
- Odpory cest `+3V3A` a zpětné cesty GND: výpočet nedokončen. `+3V3` od U4 k rádiu vychází asi 9 mΩ.
