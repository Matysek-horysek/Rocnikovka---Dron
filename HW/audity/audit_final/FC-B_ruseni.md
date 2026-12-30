# FC-B: délky tras, vzájemná poloha a rušení (deska Dron)

## 1. Závěr
**Délky tras ani rušení objednání neblokují: žádný P0 ani P1.** Před objednáním doporučuji jednu malou úpravu: posílit napájení +3V3 v In2 (FB-01).

Jde o výpočty z geometrie desky (vlastní 2D řešič pole a časová simulace), nic není měřené. Dvojice hodnot „a / b“ platí pro prepreg 0,1 mm (skladba v souboru) a 0,21 mm (JLCPCB 7628).

## 2. Nálezy

| ID | Záv. | Stav | Místo | Nález a důkaz | Dopad | Oprava | Ověření |
|---|---|---|---|---|---|---|---|
| FB-01 | P2 | POTVRZENO (geometrie), RIZIKO (dopad) | In2.Cu pod H3, (141,5; 91,25–91,5) | Trasa +5V dělí plochu +3V3 na dvě části. Levá drží se zbytkem **jen přes pruh široký 0,249 mm** mezi kruhem kolem H3 a okrajem zóny. Po jeho odříznutí ve výpočtu ztratí napájení U2.1 (VBAT), FB1 (VDDA procesoru), R13 (pull-up SCL), D7.2 a JP1. Před úpravou desky tam pruh nebyl, vznikl zvětšením kruhu kolem děr na 6,5 mm. | Elektricky stačí: asi 12 mΩ. Je to ale jediný přívod VDDA, má právě minimální šířku zóny (0,25 mm) a leží 0,5 mm od hrany desky. Při přerušení procesor nenaběhne. | Přidat druhý spoj: F.Cu 0,25 mm z prokovu +3V3 (143,2; 70,3) do nového prokovu 0,45/0,2 mm na (145,7; 71,0). Místo je volné na F.Cu, In2 i B.Cu. Pak přelít zóny, DRC a nový export production/. | DRC bez chyb. Na hotové desce odpor FB1.1 proti U2.64 pod 0,1 Ω. |
| FB-02 | P3 | RIZIKO | J1, kabel FC–ESC, DSH1–4 | Na FC ani ESC nejsou sériové odpory, GND je jen na pinu 2. Model kabelu (28 AWG, rozteč 1,25 mm, hrana 4 ns): když tři linky padají a čtvrtá drží 1, klesne na 2,67 V (50 mm), 2,04 V (100 mm), 1,61 V (150 mm). Mez pro 0 je 0,99 V. | Chybu nečekám, při delším kabelu ale mizí rezerva. Většinu přeslechu dělá kabel, ne deska. | Kabel do 100 mm. V příští revizi 47–100 Ω do DSH1–4 u U2. | Osciloskop na TP9, TP13, TP17 a TP21 na ESC. |
| FB-03 | P3 | POTVRZENO | B.Cu, SPI3 | Mezera SCK–MISO 0,09 mm v délce 38 mm, SCK–MOSI 0,09 mm v délce 22 mm. To je přesně limit JLCPCB. | Přeslech nevadí (kapitola 3). Zbývá vyšší riziko zkratu při leptání. | Volitelně roztáhnout na 0,15 mm. Jinak nechat zapnutý elektrický test desek. | Elektrický test JLCPCB. |
| FB-04 | P3 | RIZIKO | U7 (F.Cu) nad měničem a DSH1–4 (B.Cu) | U1 je 6,1 mm a L1 16,5 mm od U7 (středy). Mezi nimi je souvislá GND v In1. | Možná o něco horší citlivost rádia, neměřeno. | Desku neměnit. Kabel antény vést od L1 a U1. | Porovnat RSSI/LQ z USB a z baterie. |
| FB-05 | P3 | RIZIKO | BZ1 (B.Cu) a U5 (F.Cu) | Středy 8,6 mm od sebe, bzučák končí těsně u gyra. | Pípání za letu (slabá baterie) může přidat šum do gyra. | Neměnit, za letu nepípat zbytečně. | Blackbox s pípáním a bez něj. |

## 3. Co prošlo

| Kontrola | Výsledek |
|---|---|
| **SPI3, rychlost** | PASS. Ovladač `flash_m25p16.c` chce 104 MHz zápis a 50 MHz čtení, `bus_spi_stdperiph.c` to na SPI3 omezí na **21 MHz**, tedy na maximum z DS8626 (tab. 55). |
| **SPI3, časování čtení** | PASS. Zpoždění SCK 0,6 + výstup flash 6 + návrat 0,6 + předstih procesoru 6,5 = asi 13,7 ns. K dispozici je 21,8 ns, rezerva asi 8 ns. |
| **SPI3, přeslech** | PASS. Cm 0,026 / 0,032 pF/mm, Lm 0,085 / 0,17 nH/mm. Rušení na SCK u flash při hraně 2 ns: **104 / 137 mV**, při 1 ns 174 / 227 mV. Mez je 0,99 V. Hrana SCK je monotónní. MISO dostane 149 / 268 mV (při 1 ns až 663 mV), ale jen kolem hrany. Vzorkuje se asi o 24 ns později. |
| **FLASH_CS 93 mm** | PASS. Pomalý signál, R19 10k drží klid. |
| **SPI2 a rádio** | PASS. 10,5 MHz, 26–29 mm. DIO1, BUSY a NRST 36–37 mm, nad GND kromě krátkých úseků na B.Cu. |
| **SPI1 gyra** | PASS. 7–10 mm. INT 21 mm, vedle BUZZER s mezerou 0,09 mm dostane jen 11 / 18 mV. |
| **Gyro a měnič** | PASS. L1 19,6 mm, U1 18,0 mm od U5. |
| **DSH1–4 na desce** | PASS. 54–62 mm, hrany podle nastavení 50 MHz (max. 4–6 ns). Tři linky proti jedné při hraně 2 ns: nejvýš 132 / 318 mV, mez 0,99 V. |
| **I2C1** | PASS. Trasa na FC má 11 / 8 pF. S 2k2 vyjde náběh 149 ns při 80 pF, limit 300 ns se dosáhne až při asi 160 pF. Propad SDA od SCL do 144 mV, od GPS_TX do 34 mV. Config má 400 kHz. |
| **CURR_SENSE** | PASS. 62 mm. Vazba ze SPI3_MISO 0,035 / 0,088 pF proti C27 100 nF dá pod 3 µV, krok ADC je 806 µV (0,04 A). S R5 100k na ESC a dvakrát 100 nF je měření pomalé, asi 8 Hz. |
| **VBAT_SENSE** | PASS. C12 100 nF je u děliče, k pinu 21 mm, filtr asi 190 Hz. |
| **USB** | PASS. Celkem asi 34 a 38 mm, rozdíl do 4 mm (asi 25 ps). Zdiff asi 98 / 121 Ω místo 90 Ω, pro Full Speed s hranami 4–20 ns to nevadí. ESD čip U4 je v cestě mezi J4 a R15/R16. |
| **Krystal** | PASS. 4,6 a 4,0 mm. Pod ním je celá GND v In1. Trasa +5V (In2) a sběrnice (B.Cu) jsou až pod ní. |
| **NRST 74 mm** | PASS. C24 100 nF je 12,8 mm od pinu. Procesor navíc filtruje pulzy do 100 ns (DS8626, tab. 51). |
| **GPS UART, telemetrie ESC** | PASS. 54–68 mm, pomalé signály. |
| **Měnič 5 V** | PASS. Smyčka C3–U1–D1 asi 37 mm², s C2 asi 50 mm². SW měď 53 mm² na B.Cu, proti horní straně ji stíní In1. Zpětná vazba 12,7 mm, od SW dál než 2 mm. Nejblíž k SW je RX2 (0,2 mm, 3,3 mm délky v pásmu 1 mm), záložní UART. |
| **Zem pod F.Cu** | PASS. In1 je jedna GND plocha bez tras, úseky na F.Cu mají GND pod sebou. |

**Zem u B.Cu:** pod ní je In2 s +3V3, ne GND. Přijatelné, ale ne ideální:
- Návrat vede přes plochu +3V3 a přes GND nalitou vedle tras (0,2–0,8 mm).
- Od prokovů SPI3 u U2 je GND prokov 1,2–2,0 mm a kondenzátor C16 6–7 mm. U DSH1–4 jsou kondenzátory 4–9 mm.
- SPI3 kříží štěrbinu kolem +BATT v In2 (0,75 mm). I2C kříží +5V (1,6 mm) a +5V_SYS (1,3 mm). Hrubý horní odhad rušení pro tři linky najednou je 0,25 V. I s přeslechem na SCK to zůstane pod 0,99 V.

## 4. Neověřeno
- Skutečná skladba JLCPCB. Obě počítané varianty vyšly.
- Hrany STM32: datasheet uvádí jen maximum (4–6 ns). Počítal jsem i 2 a 1 ns. Výstupní odpor 30 Ω je předpoklad.
- Délka a typ kabelů k ESC a GPS, a tedy i skutečná kapacita I2C.
- Vyzařování, citlivost rádia a šum gyra: jen měřením na hotové desce.
- Rušení přes štěrbiny v In2 je odhad, ne 3D simulace.

Délky všech důležitých spojů: `FC-B_delky.csv`.
