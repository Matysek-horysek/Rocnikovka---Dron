# GPS-B: RF a rušení, deska Dron_GPS (závěrečná kontrola)

**Závěr: desku lze z hlediska RF a rušení objednat, žádný P0 ani P1. Výsledek v letu rozhodne hlavně montáž: nemagnetický šroub v H3, odstup od silových vodičů, rádia, FC a ESC.**

Podklady: `HW/Dron_GPS/Dron_GPS.kicad_pcb`, datasheet SAM-M10Q UBX-22013293 R05 (DS), integrační manuál SAM-M10Q UBX-22020019 R02 z webu u-blox (IM), datasheet QMC5883L. Hodnoty označené „odhad“ jsou výpočet, ne měření.

## Nálezy

| ID | Záv. | Stav | Místo | Nález a důkaz | Dopad | Oprava | Ověření |
|---|---|---|---|---|---|---|---|
| GPS-B-01 | P2 | POTVRZENO (poloha), RIZIKO (dopad) | H3 (101; 98,5) a U2 (110,225; 93,525) | Střed otvoru M3 je 10,5 mm od středu kompasu (H4 23,3, H1 28,6, H2 35,3 mm). QMC5883L kap. 4.4 chce železné díly dál od čipu, vzdálenost neuvádí. | Odhad pro ocelový šroub M3x10: jednotky µT z pole Země (mění se s náklonem, kalibrace to celé neodstraní), při zmagnetování desítky až asi 150 µT. Vodorovné pole Země je asi 20 µT. | Desku neměnit. V H3, nejlépe ve všech otvorech, nylon nebo mosaz včetně matic a sloupků. | Magnet ke šroubu; kalibrace a otočení o 360° |
| GPS-B-02 | P2 | RIZIKO | Montáž, kabely baterie a ESC | Pár vodičů s roztečí 10 mm při 100 A: 20 µT v 10 cm, 5 µT ve 20 cm, 2,2 µT ve 30 cm. | Chyba kurzu do 5° (1,75 µT) až od 34 cm při 100 A, od 19 cm při 30 A. Do 10° od 24 cm, resp. 13 cm. Pole roste s plynem, kalibrace ho neodstraní. | GPS aspoň 20 cm od silových vodičů, nikdy pod 10 cm. Plus a mínus zkroutit nebo vést těsně u sebe (rozteč 4 mm: 5° od 21 cm při 100 A). | Bez vrtulí sledovat kurz při přidávání plynu |
| GPS-B-03 | P3 | POTVRZENO (rozměr), RIZIKO (dopad) | GND na F.Cu, In1, B.Cu | Deska má 40 x 40 mm, ale měď končí 1 mm od hrany: 38 x 38 mm a v rozích chybí 4x 33,6 mm². In1 GND = 1301 mm², tj. 81 % ze 40 x 40. IM str. 60: pod 40 x 40 mm výrazné zhoršení, optimum 50 x 50. | O něco nižší zisk antény. Velikost ztráty výrobce neuvádí. Proti dřívějším 30 x 30 mm je to zlepšení. | Není nutná. Pokud se deska ještě otevře: zóny až 0,3–0,5 mm od hrany. | C/N0 a počet satelitů venku |
| GPS-B-04 | P3 | POTVRZENO | Obvodové GND prokovy (12 ks) | Rozteč 8,0 mm na stranách, 13,4 mm přes rohy. λ/20 v FR4 (εr 4,5) na 1575 MHz = 4,5 mm. Na λ/20 k nejbližšímu prokovu nedosáhne 3–4 % plochy GND, jen rohy. | Malý: 8 mm = λ/11, úsek mezi prokovy rezonuje až v GHz nad pásmem GPS (odhad 5–9 GHz). | Není nutná. Při úpravě doplnit prokovy mezi stávající a k rohům. | – |
| GPS-B-05 | P3 | POTVRZENO | D2, prokovy u U1, šrouby | IM str. 61: nic blíž než 10 mm od modulu, signál měnit vrstvu až 20 mm od něj. D2 je 5,1 mm od modulu, prokovy signálů a 3V3 jsou hned u padů. Hlava M3 začíná asi 8,9 mm od rohu modulu. | Malý. D2 je nízká 0603 a pravidlo pro vysoké díly platí nad 3 mm (IM str. 60). 20 mm se na desku 40 mm nevejde. | Neměnit. Použít šrouby s nízkou hlavou nebo nylon. | – |
| GPS-B-06 | P3 | RIZIKO | Kabel J1 – FC J2, piny 4, 5, 6 | GPS_TX, SDA a SCL jsou vedle sebe. Odhad propadu sousedního vodiče při 30 cm: asi 0,7 V běžně, 1,1 V v nejhorším případě. Do zaručené log. 1 (0,7 x VDD) zbývá 0,99 V. | Možná ojedinělá chyba I2C u dlouhého kabelu. | Kabel do 20 cm, nejvýš 30 cm, nevést podél fází motorů. | Počet chyb I2C (`status` v CLI) za chodu motorů |
| GPS-B-07 | P3 | RIZIKO | Umístění vůči FC, ESC a rádiu | Viz „Rušení od ostatních desek“. | Nižší C/N0, pomalejší fix. | Aspoň 10 cm od antény E28, FC a ESC. | UBX-MON-SPAN v u-center: vše vypnuto, pak zapnuto |

## Kontroly PASS

**Modul SAM-M10Q**
- Poloha: střed (117; 82,5) je přesně střed desky, 12,25 mm od modulu ke každé hraně (IM chce střed a aspoň 10 mm).
- Zem pod modulem: In1 99,0 %, B.Cu 89,6 %, F.Cu 65,8 % (zbytek jsou hlavně pady a jejich mezery). Pod modulem je 12 GND prokovů, jak chce IM str. 62.
- Mimo modul nemá In1 žádný výřez kromě rohů a mezer kolem prokovů (0,8 mm² každá).
- Protější strana: díly na B.Cu jsou za dvěma GND vrstvami. J1 a U2 leží mimo půdorys modulu.
- Tepelné můstky na GND padech dovoluje IM str. 62–63.

**Kompas: proudy na desce** (Biot-Savart, proud v plochách z odporové sítě 0,5 mm, senzor 0,45 mm pod B.Cu)

| Zdroj | Proud | Pole u U2 | Proti 0,2 µT (rozlišení 2 mG) |
|---|---|---|---|
| Modul, sledování (GND + 5V + 3V3 + kabel) | 12,3 mA | 0,05 µT | pod rozlišením |
| Modul, hledání družic | 15,3 mA | 0,06 µT | pod rozlišením |
| Náběh modulu (DS str. 12) | 100 mA | 0,39 µT | jen při zapnutí |
| LED D2, puls 1x za s | 1,3 mA | 0,01 µT | pod rozlišením |
| Kabel u J1 (5V a GND vedle sebe) | 12–15 mA | 0,001 µT | zanedbatelné |
| Vlastní spoj VDDIO pod čipem | 2,6 mA špička | do 0,8 µT (horní mez) | stálé, odstraní kalibrace |

- Největší část dělá zpětný proud v GND, ne +5V. +5V a LDO jsou přes 20 mm od kompasu.
- Plné plochy F.Cu, In1 a In2 pod U2 stálé pole Země nemění, vadil by jen proud v nich (viz tabulka).
- J1 je 18 mm od U2.

**I2C**
- Kapacita (2D výpočet pole pro prepreg 0,1 i 0,21 mm): FC 77–106 pF/m, GPS 94–138 pF/m, tedy FC 7–10 pF a GPS 2–3 pF.

| Kabel | C celkem | Náběh s 2k2 | Limit 300 ns |
|---|---|---|---|
| 20 cm | 40–64 pF | 75–118 ns | PASS |
| 30 cm | 48–72 pF | 89–133 ns | PASS |
| 100 cm | 104–128 pF | 194–238 ns | PASS (náběh), přeslech už ne |

- Limit 300 ns odpovídá 161 pF. Kabel počítán 80 pF/m, piny 5 až 10 pF.
- Přeslech SCL–SDA na deskách (FC 71 mm, GPS 16 mm, mezera 0,15–0,16 mm): vazba asi 1,2 pF, propad 0,16 V. Mezera 0,15 mm nevadí.
- `config.h` nastavuje `I2C1_CLOCKSPEED 400`, dřívějších 800 kHz je opraveno.

**UART, PPS, napájení, vrstvy**
- UART: na desce 3,4 mm pin–pin, bez souběhu s I2C delšího než 1,5 mm.
- PPS: dlouhý spoj hradla Q1 (16 mm) vede pod modulem za GND vrstvami F.Cu a In1, přepíná 1x za sekundu.
- Napájení VCC: cesta IC1 – U1.17 má asi 10 mm a 11 mΩ, IM str. 57 dovoluje 0,2 Ω. LDO má šum 42 µV RMS; limit šumu u-blox neuvádí.
- B.Cu nad In2 = +3V3_GPS: nevadí. Spoje mají do 20 mm, náběh I2C je kolem 100 ns a kolem spojů je GND výplň. Odhad harmonických I2C na 1575 MHz je −83 dBm přímo na spoji a mezi ním a anténou jsou dvě GND plochy.

## Rušení od ostatních desek
- **Rádio 2,4 GHz (E28 na FC, 12,5–14 dBm):** odolnost modulu je 0 dBm pro 1710–3300 MHz (IM str. 61). Odhad s anténou 2 dBi: 5 cm = +3 až +5 dBm (nad limitem), 10 cm = −3 až −1 dBm, 20 cm = −9 až −7 dBm. Držet aspoň 10 cm, lépe 15 cm.
- **Hodiny FC:** 21 MHz x 75 i 10,5 MHz x 150 = 1575,0 MHz, tedy přímo v pásmu GPS L1. Tyto takty SPI vycházejí z dělení hodin STM32F405, skutečné nastavení jsem neměřil.
- **ESC:** 64 MHz x 25 = 1600 MHz, pásmo GLONASS. Platí, pokud STM32G071 běží na 64 MHz.

**Doporučené umístění:** stožárek nahoře, modul k obloze, aspoň 10 cm nad FC a ESC a co nejdál od antény E28 (ta raději dolů nebo dozadu). Nad modulem žádný kov ani karbon, plastový kryt aspoň 5 mm (IM str. 60). Šipka FWD dopředu, J1 dozadu, `align_mag = CW90FLIP` podle poznámky v `config.h`.

## Neověřeno
- Skutečný zisk antény, C/N0 a doba do fixu (jen měřením venku).
- Rezonance plochy +3V3_GPS (38 mm, odhad 1,86 GHz, tedy nad pásmem GPS). Chtělo by to EM simulaci; silný zdroj buzení na desce nevidím.
- Materiál šroubů a kontaktů J1, délka a typ kabelu, místo GPS na rámu: v podkladech nejsou.
- Vyzařování FC a ESC, zvlnění 5 V z FC a potlačení LDO nad 1 kHz (datasheet má číslo jen pro 1 kHz).
