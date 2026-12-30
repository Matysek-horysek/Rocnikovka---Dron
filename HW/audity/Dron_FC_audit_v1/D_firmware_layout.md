# FC audit v1 – D: firmware, piny, layout signálů, návaznost na ESC a GPS

- **Podklad:** `HW/Dron/Dron.kicad_pcb` (sha256 `767a258e…`), aktuální deska ESC (sha256 `6e8de7ba…`), `HW/Dron_GPS`, zdrojový kód v `SW/Betaflight`.
- **Tabulka všech 64 pinů U2:** `D_piny.csv`.
- **Metoda:** jen čtení. Délky, vzdálenosti a impedance počítaly vlastní skripty (pcbnew nad kopií), `pcb-toolkit` není k dispozici. Firmware jsem nepřekládal a na hardwaru nic neměřil.

## Závěr

**V zapojení a layoutu této oblasti není P0 ani P1.** Piny, časovače, DMA, orientace gyra, pořadí motorů a konektory sedí.

- Jediný P1 je chyba ve **firmwaru** (názvy dvou maker rádia). Objednání desky neblokuje.
- Před objednáním doporučuji jednu levnou úpravu desky: spojit `PB2/BOOT1` s GND (FD-02).

| ID | Záv. | Stav | Nález | Mění desku? |
|---|---|---|---|---|
| FD-01 | **P1** | POTVRZENO | `config.h`: špatné názvy maker BUSY a RESET rádia, firmware je nepoužije | ne, firmware |
| FD-02 | P2 | RIZIKO | `PB2/BOOT1` (U2.28) nezapojený, USB DFU přes JP1 nemusí naběhnout | **doporučeno ano** |
| FD-03 | P2 | RIZIKO | Připojená GPS může zablokovat DFU | ne, postup |
| FD-04 | P2 | POTVRZENO | I2C1 poběží na 800 kHz, kompas QMC5883L má maximum 400 kHz | ne, firmware |
| FD-05 | P2 | RIZIKO | Únik diody D7 (BAT54S) posouvá měření proudu, posun roste s teplotou | volitelně, jiný díl |
| FD-06 | P2 | RIZIKO | Měnič 5 V a signály DShot leží přímo pod rádiovým modulem | ne, ověřit měřením |
| FD-07 | P3 | POTVRZENO | PC13 budí bázi Q1 (cca 1,2 mA), datasheet to u PC13 nedoporučuje | ne, hodnota R22 |
| FD-08 | P3 | POTVRZENO | U5.9 (FSYNC) není na GND | volitelně |
| FD-09 | P3 | POTVRZENO | SPI rádia 10,5 MHz, modul uvádí max. 10 Mb/s | ne |
| FD-10 | P3 | RIZIKO | BMP280 míří k ESC, IMU je 8,6 mm od bzučáku | ne, montáž |
| FD-11 | P3 | RIZIKO | Impedance USB závisí na skladbě vrstev u JLCPCB | ne |
| FD-12 | P3 | POTVRZENO | Dlouhé stopy NRST (74 mm) a FLASH_CS (94 mm), RX2 přes výřez roviny | ne |
| FD-13 | P3 | POTVRZENO | Dokumentace na více místech neodpovídá desce | ne |
| FD-14 | P3 | známý úkol | Důsledek šipky FWD na FC | už je v úkolech |

---

## Nálezy

### FD-01 | P1 (firmware) | POTVRZENO | BUSY a RESET rádia se do firmwaru nedostanou
- **Místo:** `SW/Betaflight/src/config/configs/HORNET_KM_F405/config.h:102-103`.
- **Důkaz:**
  - Config definuje `RX_SPI_EXPRESSLRS_BUSY_PIN PC2` a `RX_SPI_EXPRESSLRS_RESET_PIN PC4`.
  - Kód čte `RX_EXPRESSLRS_SPI_BUSY_PIN` a `RX_EXPRESSLRS_SPI_RESET_PIN` (`src/main/pg/rx_spi_expresslrs.c:32-44`). Když chybí, použije `NONE`.
  - Hledání v `src/`, `mk/` a `Makefile`: názvy z configu nepoužívá žádný jiný soubor.
  - `IORead(NONE)` vrací `false` (`io_stm32.c:147-151`), takže `sx1280PollBusy()` nikdy nečeká. Hardwarový reset v `sx1280Init()` nic neudělá.
- **Dopad:** firmware posílá povely do SX1280, i když je zaneprázdněný. Rádio nejspíš nebude spolehlivě fungovat a po chybě ho nejde resetovat.
- **Pokus o vyvrácení:** po zapnutí se SX1280 resetuje sám a NRESET má v modulu pull-up 50k, takže se čip může ohlásit a zčásti fungovat. Proto to není P0. Důvod, proč by neúčinná makra nevadila, jsem nenašel.
- **Oprava:** přejmenovat obě makra na `RX_EXPRESSLRS_SPI_BUSY_PIN` a `RX_EXPRESSLRS_SPI_RESET_PIN`. Bez překladu jde totéž v CLI: `resource RX_SPI_EXPRESSLRS_BUSY 1 C02`, `resource RX_SPI_EXPRESSLRS_RESET 1 C04`, `save`.
- **Ověření:** v CLI příkaz `resource` ukáže C02 a C04 u těchto funkcí.
- **Poznámka:** když se zvolí vlastní protokol místo ExpressLRS, piny na desce jsou i tak správně.

### FD-02 | P2 | RIZIKO | `PB2/BOOT1` není zapojený
- **Místo:** U2.28, F.Cu, (161,58; 64,56) mm, síť `unconnected`.
- **Důkaz:**
  - RM0090 Rev 23, str. 69: BOOT0 = 1 a BOOT1 = 0 spustí systémový bootloader, BOOT0 = 1 a BOOT1 = 1 spustí **SRAM**.
  - AN2606 Rev 71, tabulka 2 a kapitola 34: STM32F405 potřebuje `Boot0 = 1` a `Boot1 = 0`.
  - PB2 je při resetu plovoucí vstup, na desce ho nic nedrží.
- **Dopad:** při propojeném JP1 může čip místo DFU skočit do prázdné SRAM a počítač ho neuvidí. Bude se to chovat náhodně. První nahrání přes USB je přitom popsané jako hlavní postup (`HORNET_KM.md:26`).
- **Je to nutné před výrobou?** Nutné ne. Funguje náhrada: první nahrání přes SWD (J3). Další aktualizace spouští Betaflight softwarově a na BOOT1 nezávisí (`system_stm32f4xx.c:63-78`). **Doporučuji to ale udělat**, po výrobě se to na 0,5mm rozteči opravuje špatně.
- **Oprava:** 10 kΩ z U2.28 na GND. Stačí i přímé spojení na GND, protože firmware nechává volné piny jako vstup s pull-upem. Nejbližší GND prokov je 4,2 mm daleko (161,6; 68,8), nalitá GND zóna na F.Cu začíná asi 1,5 mm pod padem. Mezi U2.27 a U2.29 (oba nezapojené) je místo na vyvedení.
- **Ověření:** v novém `pads.csv` má U2.28 síť GND nebo síť s odporem. Na hotové desce 10 startů s JP1 za sebou, vždy se objeví „STM32 BOOTLOADER“.

### FD-03 | P2 | RIZIKO | GPS může zablokovat USB DFU
- **Místo:** J2.4 → `/GPS_TX` → U2.43 (PA10).
- **Důkaz:** PA10 je `USART1_RX` a systémový bootloader na něm čeká na data souběžně s USB (AN2606, kapitola 34). Na str. 50 doporučuje držet RX nepoužitých rozhraní v klidu. GPS deska je na `+5V_SYS`, běží tedy i z USB a sama posílá data. Stejný problém popisuje SpeedyBee jako „DFU Hijacking“ (https://speedybee.zendesk.com/hc/en-us/articles/19666277859355-DFU-Hijacking).
- **Dopad:** bootloader si vybere UART a USB DFU se neobjeví. Hrozí i při pozdějším softwarovém přechodu do DFU.
- **Oprava:** do `HORNET_KM.md` doplnit „před DFU odpojit J2 (GPS)“. Desku neměnit.
- **Ověření:** DFU s odpojenou a s připojenou GPS.

### FD-04 | P2 (firmware) | POTVRZENO | I2C1 na 800 kHz je na kompas moc
- **Místo:** `SW/Betaflight/src/main/target/common_defaults_post.h:30-32`, výchozí `I2C1_CLOCKSPEED 800`. `config.h` ho nepřepisuje.
- **Důkaz:** datasheet QMC5883L (`HW/Dron_GPS/datasheets`) uvádí SCL nejvýš 400 kHz. Sběrnice vede asi 93 mm po FC a pak kabelem. Pull-upy jsou jen na FC (R13/R14 2k2).
- **Dopad:** kompas se nemusí najít nebo bude občas hlásit chyby. Na stejné sběrnici je i barometr.
- **Oprava:** do `config.h` přidat `#define I2C1_CLOCKSPEED 400`. Při dlouhém kabelu 100. Pull-upy 2k2 stačí: při odhadnutých 80 pF je náběh asi 150 ns, limit pro 400 kHz je 300 ns.
- **Ověření:** `status` v CLI, počet I2C chyb po 10 minutách má být 0.

### FD-05 | P2 | RIZIKO | Dioda D7 posouvá měření proudu
- **Místo:** D7 (BAT54S), síť `Net-(D7-COM)`, U2.14 (PA0).
- **Důkaz:**
  - Výstup INA139 má na ESC odpor 100 kΩ (R5). Únik D7 na něm dělá napětí. Citlivost je 20 mV/A, takže 1 µA znamená asi 5 A.
  - Datasheet ST BAT54 (DocID5505, obr. 3 a 4) udává typicky asi 0,045 µA při 25 °C a 0,35 µA při 50 °C (3 V).
  - Nulový proud pak ukáže asi **+0,2 A při 25 °C, +1,8 A při 50 °C a řádově +10 A při 85 °C** (vlastní výpočet, typické hodnoty). Jiný výrobce může mít únik jiný.
- **Dopad:** špatný údaj proudu a spotřebovaných mAh. Na řízení letu to vliv nemá.
- **Oprava:** zkalibrovat `ibata_offset` na zahřáté desce, nebo místo BAT54S osadit **BAV199** v SOT-23 (Diodes Inc.: max. 5 nA při 75 V a 25 °C). Pořadí vývodů BAV199 před záměnou porovnat s D7. Úbytek má kolem 1 V, ochranu pak drží hlavně R18 (1k).
- **Ověření:** proud naprázdno za studena a po zahřátí FC.

### FD-06 | P2 | RIZIKO | Měnič a DShot pod rádiem
- **Místo:** U7 (F.Cu, x 175,9–193,8; y 46,7–63,6 mm). Na B.Cu přímo pod ním: C1, C2, C3, C5, D4, stopy `+BATT` (20 mm), DSH1–4 (13–20 mm každá), ESC_TLM_ALL (16 mm). U1 je 6 mm od obrysu, měď spínacího uzlu L1 asi 4 mm. Na F.Cu pod modulem vede 12 mm CURR_SENSE a výstupy BUSY, DIO1, NRST.
- **Důkaz:** manuál E28 doporučuje nevést pod modulem jiné signály a držet ho dál od napájení. Mezi modulem a měničem je souvislá GND na In1, takže je částečně stíněný.
- **Dopad:** možná nižší citlivost příjmu. Pro krátké vzdálenosti prototypu to nejspíš nebude poznat. Neměřeno.
- **Oprava:** desku kvůli tomu nepředělávat. Kabel antény vést pryč od L1 a U1, anténu dát mimo karbon a ESC. Při další revizi modul odsunout.
- **Ověření:** porovnat RSSI/LQ na stejnou vzdálenost: FC z USB (měnič stojí) a z baterie.

### FD-07 | P3 | POTVRZENO | PC13 jako zdroj proudu
- **Místo:** U2.2 → R22 (2k2) → Q1, cca 1,2 mA.
- **Důkaz:** DS8626, poznámka k PC13–PC15 v tabulce pinů: výstup nemá sloužit jako zdroj proudu. Kapitola 6.3.16 přitom připouští ±3 mA.
- **Dopad:** v praxi bude fungovat, je to jen mimo doporučení.
- **Oprava (volitelná):** R22 4k7, báze dostane asi 0,55 mA. Předtím ověřit proud bzučáku. **Ověření:** U_CE Q1 při pípání pod 0,3 V.

### FD-08 | P3 | POTVRZENO | U5.9 bez GND
- Pin 9 ICM-42688-P (INT2/FSYNC/CLKIN) je nezapojený. Datasheet (tabulka 10) chce GND, když se FSYNC nepoužívá. Výchozí funkce je INT2 a firmware FSYNC nezapíná, proto P3.
- **Oprava:** nechat tak. S GND spojit jen při jiné úpravě desky, a to až po kontrole, že firmware nenastavuje INT2 jako výstup. **Ověření:** gyro bez chyb v `status`.

### FD-09 | P3 | POTVRZENO | SPI rádia lehce nad údajem modulu
- `SX1280_MAX_SPI_MHZ` je 18 MHz (`rx_sx1280.c:50`), z děliček SPI2 vyjde 10,5 MHz. Manuál E28 uvádí 0–10 Mb/s. Překročení je 5 %.
- Ovladač neposílá povel pro DC/DC regulátor, čip zůstává v režimu LDO. Znamená to jen vyšší odběr.
- **Oprava:** jen při chybách SPI snížit konstantu na 10 MHz.

### FD-10 | P3 | RIZIKO | Umístění barometru a IMU
- **BMP280 (U6):** B.Cu, (179,2; 81,6), otvor míří k ESC, tedy k teplu a proudění. Od měniče je 22,7 mm, od LDO 24,9 mm. Doporučení: přes otvor kousek měkké prodyšné pěny, nelepit a nelakovat.
- **IMU (U5):** F.Cu, (160,2; 72,2). U1 18,0 mm, L1 19,6 mm, nejbližší montážní otvor H3 24,5 mm. **Bzučák BZ1 je 8,6 mm** na druhé straně. Doporučení: FC na silikonové tlumiče, bzučák nepouštět za letu bez důvodu.
- **Ověření:** šum gyra v blackboxu, výška v klidu s motory a bez nich.

### FD-11 | P3 | RIZIKO | Impedance USB podle skladby vrstev
| Skladba (F.Cu – In1) | Zdiff (šířka 0,127, mezera 0,16 mm) |
|---|---|
| podle KiCadu, 0,1 mm, εr 4,5 | 101 Ω |
| JLC04161H-7628, 0,2104 mm | 125 Ω |
| JLC04161H-3313 | 105 Ω |
| JLC04161H-1080 | 97 Ω |

- Cíl je 90 Ω. Hodnoty JLC jsou z paměti, před objednáním je ověřit v jejich kalkulačce.
- **Nevadí to:** jde o USB Full Speed, vedení má 38 mm (asi 0,22 ns) a hrany 4–20 ns. Není nutné objednávat řízenou impedanci.

### FD-12 | P3 | POTVRZENO | Dlouhé a rušitelné stopy
- NRST 74,3 mm, C24 (100 nF) je až u (143,3; 60,7). FLASH_CS 93,8 mm. RX2 vede 5,3 mm nad výřezem In2 pod měničem.
- **Dopad:** malý. NRST drží 100 nF. **Oprava:** nic, jen při náhodných resetech začít u NRST.

### FD-13 | P3 | POTVRZENO | Rozdíly v dokumentaci
| Místo | Co nesedí | Správně |
|---|---|---|
| `SW/Betaflight/HORNET_KM.md:39` | rádio „BUSY PC2, RESET PC4“ jako zapnuté | platí až po opravě FD-01 |
| `HORNET_KM.md:26` | DFU bez varování | doplnit FD-02 a FD-03, uvést SWD jako jistější cestu |
| `SW/README.md:29` | GPS „výchozí 38400 Bd“ | SAM-M10Q má podle datasheetu 9600 Bd, Betaflight si rychlost najde sám |
| `SW/README.md`, kap. 4 | „varianta N nemá PB3–PB5“, stock target | na ESC je K8U6, viz poznámka k ESC |
| `SW/README.md`, kap. 6–7 | chybí překladač, Betaflight „doplnit“ | Betaflight i config v repu jsou |
| `HW/problemy_HW_vs_dokumentace.md:19, 49, 65, 97-98` | `ibata_scale` 340 nebo 250, bočník 0,5/0,25 mΩ | 200, R4 0,2 mΩ, R5 100k |
| tamtéž, řádek „Flash“ | `USE_FLASH_W25Q128FV` | `USE_FLASH_M25P16` |
| tamtéž, řádek „I2C pull-upy“ | GPS deska má vlastní pull-upy | nemá, jsou jen na FC |
| tamtéž, 2.4 | USART2 není vyvedený | je: TP11 (TX2), TP12 (RX2), TP9 (5 V), TP10 (GND) |
| tamtéž, 2.5 | GPS bez baterie neběží | běží, `+5V_SYS` napájí i USB přes D2 |
| `kontrola_pred_objednanim.md:52` a `AUDIT_TODO.md` | ESC MCU KBU6N | K8U6 |
| `config.h:25` | cesta `SW_HW_git/HW/Dron` | `HW/Dron` |
| `config.h:97, 107` | `USE_RX_EXPRESSLRS_TELEMETRY`, `RX_CHANNELS_AETR` nic nedělají | lze smazat |

### FD-14 | P3 | známý úkol | Šipka FWD na FC
- Text „FWD“ (169,3; 44,2) a šipka míří nahoru, dohodnutý směr je doleva. Firmware počítá s doleva.
- **Důsledek:** kdo namontuje FC podle šipky, má gyro i motory o 90° vedle a dron se po startu převrátí. Otočit před objednáním, úprava je jen v potisku.

---

## Co je v pořádku (PASS)

### Piny a firmware
| Kontrola | Výsledek a důkaz |
|---|---|
| 64 pinů U2 | 51 zapojených sedí s `config.h` a datasheetem, 13 nezapojených (z toho PB2 = FD-02) |
| DShot | PC6–PC9 = TIM8 CH1–CH4 (AF3), burst TIM8_UP = DMA2 Stream1 |
| DMA | ADC1 DMA2 S0, SPI1 DMA2 S3 a S2, SPI2 DMA1 S4 a S3, SPI3 DMA1 S5 a S0. **Bez kolize**, odvozeno z pořadí inicializace v `init.c`. Potvrdit `dma show` |
| Obousměrný DShot | po zapnutí přejde na bitbang a SPI1 poběží bez DMA (`dshot_bitbang_shared.c:70-75`). Funguje, jen víc zatíží procesor |
| EXTI | PC1 = EXTI1, PC2 = EXTI2, PC3 = EXTI3, bez kolize |
| TIM5 | slouží jen jako časovač ELRS, žádný pin ho nepoužívá |
| 5V tolerance | na MCU nejde žádný signál nad 3,3 V. PA0 a PC0 v analogovém režimu 5 V nesnesou a ani ho nedostanou |
| HSE | Y1 8 MHz, stopy 8,8 a 7,4 mm nad plnou GND, C22/C23 18 pF ke krystalu s CL 12 pF. USB 48 MHz z toho vyjde |
| PA9 a USB | firmware vypíná VBUS sensing (`usb_core.c:397`), PA9 smí být USART1_TX. Detekce VBUS na desce není |
| J3 SWD | 3V3, SWCLK, GND, SWDIO, NRST = piny 1–5 CN4 na Nucleu (UM1724, tab. 5). Na Nucleu sundat propojky CN2 |
| BOOT0 | R10 10k na GND, JP1 na 3V3 |

### Orientace a motory
- **Gyro CW180 sedí.** Datasheet ICM-42688-P, obr. 16 (str. 54): s pinem 1 vlevo nahoře je +X doprava, +Y nahoru. U5 je na F.Cu s rotací 0°. Při letu doleva tedy +X míří dozadu a +Y doprava. Betaflight chce X dopředu, Y doleva, Z nahoru. CW180 dělá `x = −x, y = −y, z = z` (`boardalignment.c:110`), což je přesně potřeba.
- **Motory sedí:**

| Betaflight | Poloha | Pin | J1 | ESC |
|---|---|---|---|---|
| M1 | vzadu vpravo | PC6 | 3 | ESC2 |
| M2 | vpředu vpravo | PC7 | 4 | ESC1 |
| M3 | vzadu vlevo | PC9 | 6 | ESC4 |
| M4 | vpředu vlevo | PC8 | 5 | ESC3 |

- **Kompas (jen poznámka):** na GPS desce je na spodní straně s rotací 180°. `align_mag` nastavit až podle montáže.

### Konektory
| Pin | FC J1 = ESC J1 | FC J2 = GPS J1 |
|---|---|---|
| 1 | +BATT | +5V_SYS |
| 2 | GND | GND |
| 3 | DSH1 (na ESC síť DSH2, záměr) | GPS_RX (z PA9 do RXD) |
| 4 | DSH2 (na ESC síť DSH1, záměr) | GPS_TX (z TXD do PA10) |
| 5 | DSH3 | SDA |
| 6 | DSH4 | SCL |
| 7 | CURR_SENSE | – |
| 8 | ESC_TLM_ALL | – |

Kabely musí být 1:1. Otvory obou desek jsou 56 × 42 mm.

### Rádio E28
- Všech 14 pinů U7 sedí s tabulkou v manuálu (str. 5), natočení není zrcadlové. IPEX leží v horním pravém rohu modulu, zakázaná oblast na F.Cu (187,5–194,5; 47–52,5) je na správném místě.
- Modul nemá PA, proto nepotřebuje TXEN ani RXEN. C33 100 nF je 2,5 mm a C29 10 µF 4,2 mm od napájení. SPI2 má 26–29 mm.

### USB
- D+ jde z J4 A6/B6 přes U4 a R16 na PA12, D− z A7/B7 přes U4 a R15 na PA11. Polarita sedí.
- CC1 a CC2 mají 5k1 na GND. Stínění: R24 1M a C25 47 nF.
- Délky D+ 35,3 mm a D− 37,7 mm, rozdíl 2,4 mm (asi 15 ps). Celé na F.Cu nad plnou GND, bez prokovů.

### Ostatní signály a analog
- SPI1 7,5–9,9 mm. SPI3 56–67 mm, 1 prokov. DShot 54–62 mm, 3 prokovy. SPI, USB ani HSE nepřechází přes štěrbinu v rovině.
- **Baterie:** 56k/10k, ×6,6. Při 16,8 V je na PC0 2,545 V, při 18 V 2,727 V, plný rozsah 21,8 V. RC filtr 188 Hz, C12 100 nF stačí pro ADC. `vbat_scale 66` sedí.
- **Proud:** 0,2 mΩ × 1 mA/V × 100 kΩ = 20 mV/A, `ibata_scale 200` sedí. Rozsah do 165 A.
- **ESC pod napětím a FC bez napájení:** z INA139 tečou jen desítky µA a D7 je svede. FC navíc bere baterii ze stejného J1, takže tento stav při správném kabelu nenastane.

---

## Starší tvrzení a úkoly

| Tvrzení | Stav | Důkaz |
|---|---|---|
| Doplnit 10k na PB2 (`AUDIT_TODO.md:34`) | **OTEVŘENO** | U2.28 je nezapojený (FD-02) |
| „Není kritické, Betaflight umí do DFU příkazem“ (`kontrola…`, kap. 3) | PLATÍ částečně | jen když už ve FC firmware je, pro první nahrání ne |
| Všechny piny MCU sedí s Betaflightem | PLATÍ pro desku, NEPLATÍ pro config | FD-01 |
| Gyro CW180 (audit v5) | PLATÍ | přepočteno znovu |
| Pořadí motorů (audit v5) | PLATÍ | přepočteno na aktuální desce ESC |
| „Vodiče J1 se musí překřížit“ (audit v5, D, kap. 2) | zavádějící | elektricky musí být 1:1, rozhoduje číslo pinu. Propípat |
| `ibata_scale` 200 | PLATÍ | R4 0,2 mΩ, R5 100k v aktuálním ESC |
| Kolize DMA DShotu opravená | PLATÍ | burst na DMA2 S1 |
| J1 FC–ESC a J2 FC–GPS 1:1 | PLATÍ | tabulka výše |
| Šipka FWD na FC | **OTEVŘENO** | `texts.txt`, FD-14 |
| Rádiový protokol (ELRS, nebo vlastní) | **OTEVŘENO** | rozhodnutí uživatele, desku nemění |

---

## Poznámka k ESC (nepočítá se do nálezů FC)

ESC má teď STM32G071**K8U6** a `IN_WL` na pinu 16 (**PB1**), pin 17 je volný.

- Skupina `HARDWARE_GROUP_G0_G` v AM32 řídí dolní spínač této fáze z **PB15** (`targets.h`, `PHASE_A_GPIO_LOW LL_GPIO_PIN_15`). Hotový target `AORC_PD_G071` tuto skupinu používá.
- **Hotový `AORC_PD_G071` proto do tohoto ESC nenahrávat.** Jedna fáze by neměla řízený dolní spínač.
- Žádná jiná hotová skupina G0 se s G0_G neliší jen tímto pinem (porovnal jsem všechny skupiny G0 v `targets.h`).
- Je potřeba vlastní target: kopie skupiny G0_G, kde `PHASE_A_GPIO_LOW` = `LL_GPIO_PIN_1` na GPIOB s AF2 (TIM1_CH3N), dělič napětí 110, bez `USE_LED_STRIP`.
- **`N_VARIANT` v kopii nechat**, i když čip už není varianta N. V kódu jen zapíná střídání obou komparátorů (`comparator.c:24-72`, `peripherals.c:42`) a zapojení BEMF zůstalo stejné. Nový target nikdo nepřeložil ani nezkoušel.

---

## První oživení FC

Vrtule sundané po celou dobu. Hodnoty označené * jsou odhad z výpočtu.

| # | Krok | Očekávání | STOP |
|---|---|---|---|
| 1 | Bez napájení změřit odpor `+BATT` (TP1), `+5V` (TP2), `+5V_SYS` (TP4) a `+3V3` (J3.1) proti GND (TP3) | po nabití kondenzátorů stovky Ω a víc* | pod 10 Ω: zkrat |
| 2 | Jen USB, nic v J1 a J2. Změřit TP4 a J3.1 | TP4 asi 4,5–4,8 V*, 3V3 v rozmezí 3,23–3,37 V | 3V3 mimo rozsah, něco hřeje, proud nad 0,3 A |
| 3 | Napětí na C20 a C21 (VCAP) | asi 1,2 V | 0 V nebo přes 1,4 V |
| 4 | ST-Link na J3 (nejdřív ověřit pin 1), připojit CubeProgrammer | STM32F405, ID 0x413 | nepřipojí se: měřit NRST (3,3 V) a BOOT0 (0 V) |
| 5 | Nahrát `.hex` přes SWD. Případně DFU: JP1 spojit, **J1 a J2 odpojit** | zápis i ověření v pořádku | chyba ověření |
| 6 | JP1 rozpojit, znovu USB, Betaflight konfigurátor | nový COM port, bliká LED | FC se neohlásí: zkontrolovat JP1 a Y1 |
| 7 | CLI: `status`, `resource`, `dma show`, `timer show` | gyro ICM42688P, baro BMP280, flash nalezena, bez kolizí. BUSY C02 a RESET C04 | chybí gyro |
| 8 | Záložka Setup: naklonit desku. „Předek“ je **vlevo** při pohledu shora (ne podle šipky, dokud není otočená) | model se hýbe stejně | jiná osa nebo směr: neletět |
| 9 | Laboratorní zdroj do J1 (1 = +, 2 = −), 13 V, limit 0,2 A, USB odpojené | TP2 asi 4,96 V, TP4 asi 4,6 V*, 3V3 beze změny | zdroj v omezení, TP2 mimo 4,8–5,15 V |
| 10 | Zvednout na 16,8 V, změřit TP5 | 2,55 V, konfigurátor ukáže 16,8 V ± 3 % | TP5 nad 2,8 V |
| 11 | Připojit GPS kabelem 1:1 (propípat) | GPS i kompas nalezené, I2C chyby 0 | FC se resetuje |
| 12 | **Nejdřív anténa**, potom rádio | rádio se inicializuje | nikdy nevysílat bez antény |
| 13 | Oživený ESC, kabel J1 propípat 1:1, zdroj s limitem. Záložka Motors po jednom | pořadí podle tabulky motorů | točí se jiný motor |
| 14 | Proud naprázdno za studena a po 10 minutách | nastavit `ibata_offset` | – |

---

## NEOVĚŘENO

- **Překlad firmwaru a chování na hardwaru:** nepřekládal jsem, deska neexistuje. DMA je odvozené ze zdrojového kódu.
- **Skladby vrstev JLCPCB (FD-11):** hodnoty z paměti.
- **Rezerva krystalu:** ESR a C0 jsem odhadl, z odhadu vychází rezerva asi 17×.
- **Skutečný únik D7** a dosah rádia: chce to měření.
- **Limit SPI samotného SX1280 (18 MHz):** datasheet Semtechu jsem nečetl, ověřený je jen manuál modulu.
- **Pořadí vývodů BAV199** proti D7.
- **Nový target AM32** pro K8U6: jen návrh podle zdrojového kódu.
- **Délka a kapacita kabelu ke GPS**, a tedy skutečné hrany I2C.
