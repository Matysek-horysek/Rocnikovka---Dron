# CTL-B: ovladač, napájení, délky tras a rušení

**Závěr: z pohledu napájení, délek a rušení nic nebrání objednání. P0 ani P1 jsem nenašel.** Zbývají tři P2, z toho jeden jen v dokumentaci pro firmware.

Podklad: `HW/Dron_Controler/Dron_Controler.kicad_pcb` a netlist z 29. 12. 2026, datasheety v `HW/Dron_Controler/datasheets/`. Délky pin-pin jsou v `CTL-B_delky.csv`. Nic nebylo změřeno na hardwaru. Kapacity vazeb jsou z vlastního 2D výpočtu pro obě skladby (0,48 mm v souboru, 0,21 mm běžná JLCPCB).

## Nálezy

| ID | Záv. | Stav | Místo | Nález a důkaz | Dopad | Oprava | Ověření |
|---|---|---|---|---|---|---|---|
| CB-01 (OV-04) | P2 | RIZIKO, zůstává otevřené | U1.5 (EN2), B.Cu 168,80/72,29 | EN2 je pořád přímo na `V_BUS`. BQ24072 str. 10: IN snese 28 V, EN2 jen 7 V. TI v obr. 10-12 (str. 38) připojuje EN2 na OUT. | Vadný zdroj nebo překmit nad 7 V může zničit nabíječku. S běžnými 5 V se nic nestane. | Přepojit U1.5 na `OUT`. Bez změny desky nabíjet jen z běžného 5V USB, ne z laboratorního zdroje nad 5,5 V. | Netlist: U1.5 na `OUT`. Osciloskop: špička `V_BUS` při zasunutí pod 7 V. |
| CB-02 (OV-03) | P2 | RIZIKO, částečně vyřešené | J3, B.Cu 202,43/66,40 | Popisky `+` a `-` jsou doplněné a sedí na piny (J3.1 = baterie +). Ochrana proti přepólování chybí, J3.1 vede přímo na U1.2 a U1.3. BAT snese nejméně -0,3 V (str. 10). | Kabel s opačnou polaritou nejspíš zničí U1. | Před prvním připojením změřit konektor baterie multimetrem. | +3,0 až +4,2 V na pozici u `+`. |
| CB-03 | P2 (jen firmware) | POTVRZENO | `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md`, řádek 141 | Pro PF1 (`/VBAT_SENSE`) uvádí `ADC1_IN10`. Podle DS12589 str. 51 má PF1 `ADC2_IN10`, `ADC1_IN10` je PF0, tedy tlačítko SW4. | Firmware by místo baterie četl tlačítko (v klidu 3,3 V, tedy „6,6 V“) a nevaroval by před vybitím. | Opravit na `ADC2_IN10`. Deska je správně. | Porovnat přečtené napětí s multimetrem. |
| CB-04 | P3 | RIZIKO | `/HL`, B.Cu 124,9/58,4 a F.Cu 124,6/58,7 | Souběh s `/BUSY` 5,2 mm (mezera 0,307 mm) a s `/NSS_CTS` 5,3 mm (0,472 mm). Osy nemají RC filtr. Výpočet: hrana 3,3 V na `/BUSY` udělá špičku asi 24 mV (29 LSB), při prepregu 0,21 mm asi 9 mV (11 LSB). Do 0,2 µs klesne pod 1 LSB. | Ojedinělý špatný vzorek, když se měří přesně při komunikaci s rádiem. | Měřit osy mimo SPI a vysílání, vzorkovat 247,5 cyklu a průměrovat 16 vzorků. V další revizi 10 nF na PA0 až PA3. | Rozptyl vzorků s rádiem zapnutým a vypnutým. |
| CB-05 | P3 | RIZIKO | CC2 a `VBUS_DATA` u J1, B.Cu 137,7 až 138,9/86,9 | Mezera 0,090 mm na délce asi 2,2 mm, přesně na limitu JLCPCB. | Zkrat by vyřadil datové USB v jedné poloze kabelu C-C. | Objednat elektrický test. Při další úpravě rozšířit na 0,15 mm. | Bez napájení změřit J1.B5 proti VBUS, nesmí být zkrat. |
| CB-06 | P3 (jen firmware) | POTVRZENO | stejný soubor, kap. 4.2 bod 3 | Povoluje +6 až +8 dBm s anténou 2 dBi. 8 + 2 = 10 dBm a modul má toleranci +1,5 dB (E28 str. 3: typ. 12,5, max. 14 dBm). | Možné překročení 10 dBm EIRP. | Nastavovat nejvýš +6 dBm. | Hodnota ve firmwaru. |
| CB-07 | P3 | RIZIKO | U7, U8 | Datasheet FJ08K str. 75 nabízí i variantu 2 s izolační vrstvou 0,55 mm uprostřed dráhy. Jaká varianta je koupená, není známo. | U varianty 2 by ve středu nebyla hodnota definovaná. | Před zapájením změřit odpor jezdec-krajní vývod ve středu. | Asi 5 kΩ, ne nekonečno. |

## PASS

**Joysticky a analogová část** (1 LSB = 0,81 mV, zdroj 2,5 kΩ ve středu)
- **VR/SW7 (28 mm, mezera 0,346 mm):** `/SW7` je v klidu stálé, při stisku ho C27 zpomalí na jednotky ms. Přeslech je v řádu µV.
- **HL/VL (15 + 12 mm) a HL/HR (0,146 mm):** oba signály jsou pomalé, měřitelný přeslech nevzniká.
- **VR a spínací uzel U4:** vzdálenost 1,58 mm, vazba asi 0,001 až 0,003 pF, špička 0,5 až 1,5 mV, nejvýš asi 2 LSB. Průměrování stačí.
- **Zvlnění `+3V3` přes In2 do `/VR`:** při předpokládaných 10 mVpp vychází asi 2 až 3 LSB. Skutečné zvlnění se musí změřit.
- **`+3V3A` (168 mm):** nejdelší větev k U8 má 207 mΩ a teče jí asi 0,7 mA, úbytek 0,14 mV (0,2 LSB). Měření je navíc poměrové, protože VDDA i potenciometry jsou za FB1. C23 a C24 jsou 3,4 a 4,1 mm od joysticků.
- **Vzorkování:** nejhorší odpor zdroje asi 5,4 kΩ, limit při 247,5 cyklu je 12 kΩ (DS12589 str. 121).
- **`/VBAT_SENSE`:** 0,85 mm od spínacího uzlu, ale C11 100 nF je 7,3 mm od U5 a rušení pohltí.

**Rádio E28**
- **SPI:** 31 až 39 mm. Limit modulu je 10 MHz (str. 4), odpory na sběrnici nejsou potřeba. SCK, MISO a NSS jsou celé nad GND.
- **BUSY 61, DIO1 95, NRESET 88 mm:** pomalé signály, vzájemné souběhy nevadí.
- **Pod modulem** je na F.Cu a In1 GND, na B.Cu nevede žádná trasa. `/SEL_L` jen protíná dolní levý roh, je to pomalý signál.
- **Anténa:** varianta SX má jen IPEX, keepout 6,9 x 6,5 mm pod konektorem je v pořádku. Cívka U4 je asi 7 mm od okraje modulu na opačné straně, mezi nimi jsou dvě plné vrstvy. J1 je asi 32 mm daleko.

**USB**
- **Délka J1 -> U5 bez délky 0R:** D+ 36,07 mm, D- 36,22 mm, rozdíl 0,15 mm. Druhá strana kabelu 42,7 a 39,0 mm, rozdíl 3,7 mm (asi 25 ps).
- **Impedance:** asi 136 až 144 Ω (0,48 mm) nebo 118 až 120 Ω (0,21 mm) místo 90 Ω. Při 12 Mb/s a 4 cm to nevadí, skladbu kvůli USB není třeba zadávat.
- **ESD:** U2 je 3 až 6 mm od J1, trasa přes něj prochází. 100 nF u U2.5 stále chybí, jen zhoršuje ochranu.

**Referenční zem**
- B.Cu má pod sebou `+3V3` (In2). Žádná rychlá sběrnice tam nevede, jen 8,7 mm MOSI a USB 12 Mb/s. Dopad je zanedbatelný.

**Napájení**
- **BQ24072:** EN2 = 1, EN1 = 0, proud řídí ILIM. R1 3k3 dává 462 mA, R2 2k7 dává 330 mA, TS má 10 kΩ, TMR je volný (výchozí čas), CE a TD na GND. Odpovídá str. 8 až 13.
- **Dráha baterie:** 37,4 + 27,0 + 24,9 = 89 mΩ v trasách. Při 0,12 A je úbytek 11 mV, při 0,33 A nabíjení na trase J3 12 mV.
- **Brown-out:** U4 vypíná při 1,4 až 1,6 V, baterie končí kolem 3 V. Rádio bere 45 mA (E28 str. 3), limit U4 je nejméně 3,5 A.
- **TPS63021:** rozmístění beze změny proti v1. C6 2,0 mm od VIN, C18 2,3 mm od VOUT, C8 2,9 mm od VINA, L1 5,2 mm, spínací plochy po 20 mm². FB na VOUT, PG volný (dovoleno, str. 10).
- **Zapnutí:** U4 rozbíhá proud od 400 mA (str. 10), výstupních 88 µF nevadí.
- **Vypínač U3:** popisek `ON` je na straně V_BAT (U3.1), odběr asi 0,12 A.

**Procesor**
- Všech 32 pinů U5 sedí s DS12589 str. 44. BOOT0 má 10 kΩ na GND, C12 100 nF je 2,9 mm od NRST.
- **J4:** popisky už sedí na výšku pinů (3V3, SWCLK, GND, SWDIO, NRST), OV-02 je vyřešené.
- **Joysticky:** jezdce jsou na prostředních pinech H2 a V2, krajní na `+3V3A` a GND. Po otočení o 180° se mění jen směr os, vyřeší kalibrace.
- **Tlačítka:** externí 10 kΩ + RC beze změny. SEL_L a SEL_R potřebují interní pull-up a nastavený bit `UCPD_DBDIS` = 1, ve specifikaci to je.

## Stav starých nálezů

| ID | Stav |
|---|---|
| OV-03 | Popisky doplněné, ochrana ne: CB-02 |
| OV-04 | Otevřené: CB-01 |
| OV-05 | Platí dál, U1 a U4 mají plošku pod čipem. Osazení řeší CTL-A |
| OV-06 | Krabička a držák baterie v podkladech nejsou, otevřené |
| OV-07 | Popsané ve specifikaci firmwaru, firmware neexistuje |
| OV-08 | Popsané, ale s příliš volnou horní hranicí: CB-06 |
| OV-09 | Popsané ve specifikaci, řeší až firmware |

## Neověřeno

- Zvlnění `+3V3`, šum ADC, překmit na `V_BUS`, teploty a dosah rádia: jen měřením.
- Vypínací napětí ochrany baterie a polarita kabelu: datasheet článku není v projektu.
- Chování ochranné diody D2 (9,2 V) je převzaté z auditu v1, její datasheet v projektu není.
- Skutečné polohy ON/OFF u kusu U3 „doma“: před osazením prozvonit.
- Vysílač může rušit dlouhé osy bez filtru i přes anténu, výpočet to nezachytí. Proto měřit mimo vysílání.
