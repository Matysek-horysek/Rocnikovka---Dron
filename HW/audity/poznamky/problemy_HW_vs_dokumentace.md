# Problémy a rozdíly: deska FC vs. dokumentace

Porovnání souboru `Dron_kontext_pro_SW.md` (kontext pro firmware) se skutečnou deskou **`HW/Dron/Dron.kicad_pcb`** (stav k commitu `d434c08`, 13. 12. 2026).
Přiřazení pinů bylo vytaženo přímo z netů na padech `U2` (STM32F405RGT6) v PCB, takže **platí deska**. Dokumentaci je potřeba opravit, nebo potvrdit, že deska je správně.

---

## 1. Rozdíly mezi deskou a `.md` (nutno opravit v dokumentaci)

| # | Věc | `.md` uvádí | Deska (PCB/BOM) | Dopad na SW |
|---|---|---|---|---|
| 1 | **Bzučák** | PB4 | **PC13** (pin 2), přes R22 2k2 → Q1 BC847B. PB4 je **nezapojený** | `BEEPER_PIN = PC13`. PC13 zvládne max. 3 mA a 2 MHz, pro zapínání bzučáku to stačí |
| 2 | **LED0** | PB5, „LED0“ | PB5 je síť **`BETA_INAV`** → R20 1k → D8 | Nejspíš stavová LED. **Potvrdit, k čemu název BETA_INAV slouží** |
| 3 | **LED1** | PB8 | PB8 → R21 1k → D9 (sedí) | OK |
| 4 | **Dělič napětí baterie** | 47k / 10k → ×5,7, max. 18,8 V | **R6 = 56k / R7 = 10k → ×6,6**, max. ≈ 21,8 V | Vzorec `U_bat = adc/4095 × 3,3 × 6,6`. V Betaflightu `vbat_scale = 66` |
| 5 | **Barometr BMP280** | v `.md` chybí | **U6 BMP280 na I2C1** (PB6/PB7), CSB = 3V3 (režim I2C), SDO = GND → **adresa 0x76** | Doplnit do dokumentace. Betaflight ho podporuje (`USE_BARO_BMP280`) |
| 6 | **Flash W25Q128JVS (blackbox, 16 MB)** | v `.md` chybí | **U3 na SPI3**: SCK **PC10**, MISO **PC11**, MOSI **PC12**, CS **PA15** | Doplnit. Betaflight: `USE_FLASH_W25Q128FV`, blackbox na flash |
| 7 | **Volné piny** | uvádí i PA15, PC10–PC12, PB4 jako volné / jinak | PA15 a PC10–12 jsou **zabrané flashkou**. Volné jsou: PC5, PC14, PC15, PA1–PA3, PA8, PB0–PB4, PB9, PB10, PD2 | Volné piny **nejsou vyvedené na konektor ani testpoint** (viz 2.4) |
| 8 | **ESC** | „4× ESC“ jako samostatné desky | `HW/Dron_ESC` je **4-in-1 deska** (rozpracováno). Bočník 0,5 mΩ a 68k pro proud jsou na ESC desce | Proud jde do FC po vodiči CURR_SENSE v konektoru J1. Ověřit převod 34 mV/A, až bude ESC hotové |
| 9 | **I2C pull-upy** | „4,7k na desce“ | FC má **R13/R14 = 2k2** na I2C1. GPS deska má vlastní pull-upy, paralelně to vychází ≈ 1,5 kΩ | Funkční. Kvůli delšímu kabelu ke GPS desce doporučeno I2C na **400 kHz, při chybách snížit na 100 kHz** |

## 2. Další zjištění a rizika

### 2.1 Rádio SX1280 vs. Betaflight (hlavní problém)
- Betaflight umí SX1280 obsloužit **jen jako přijímač ExpressLRS přes SPI** (`USE_RX_EXPRESSLRS`, `RX_SPI`). Zapojení na desce tomu odpovídá: SPI2, BUSY PC2, DIO1 PC3 (EXTI3), NRESET PC4, CS PB12. Modul nemá PA/LNA, takže TXEN/RXEN nejsou potřeba.
- **Ovladač (STM32G431) by pak musel vysílat protokolem ExpressLRS** (FHSS, synchronizace, binding phrase, OTA formát paketů). Hotový ELRS firmware pro G431 neexistuje, museli bychom ho napsat.
- Ovladač **nemá krystal** (HSI ±1 %). Pro přesné časování ELRS je to riziko, které je potřeba ověřit.
- Možnosti:
  - **(a)** ELRS vysílač na G431: kompatibilní s Betaflightem, ale náročné.
  - **(b)** Vlastní jednoduchý protokol: do Betaflightu přidat nový SPI přijímač a na G431 napsat odpovídající vysílač. Doporučeno.
  - **(c)** Zatím nechat ELRS a rozhodnout později.
- **Rozhodnutí zatím nepadlo.**

### 2.2 DShot na TIM8 a DMA
- PC6–PC9 = TIM8 CH1–CH4 (DMA2). SPI1 (IMU) i SPI3 (flash) také používají DMA, takže se v konfiguraci musí rozdělit DMA streamy (`dma pin ...`), nebo použít `dshot_burst = ON` (jeden stream TIM8_UP). Konflikty se ověří až na hotové desce příkazem `dma show`.
- Obousměrný DShot (RPM filtr) funguje i na F405, AM32 ho podporuje.

### 2.3 Telemetrie ESC
- PB11 = USART3_RX, jeden společný vodič od všech 4 ESC (open-drain). Betaflight to podporuje jako **ESC sensor** (`USE_ESC_SENSOR`, KISS telemetrie). USART3 TX (PB10) je nezapojený, ale ten není potřeba.

### 2.4 Chybí rezerva na desce
- Nejsou vyvedené **žádné volné UARTy** (USART2 na PA2/PA3 je nezapojený, ale nevyvedený; UART4 nejde, protože PA0 je CURR_SENSE). Pokud by se rádio na SPI nepovedlo rozjet, **není kam připojit klasický UART přijímač** (ELRS/CRSF, SBUS). Doporučení pro příští revizi desky: vyvést PA2/PA3 (USART2) na pájecí body.
- Není OSD čip (MAX7456), analogové video s OSD tedy nepůjde. Pro tento projekt to nevadí.

### 2.5 Napájení při ladění
- Z USB běží jen FC. GPS deska bere +5V_SYS z bucku, tedy z baterie, a bez baterie neběží. Na stole bez baterie **nepůjde testovat GPS, kompas ani ESC**. Barometr a IMU jsou na FC a fungují.

### 2.6 Měření proudu
- PA0 má ochranu R18 1k + BAT54S + 100 nF (OK). `ibata_scale = 340` (34 mV/A). Offset ověřit měřením naprázdno.

## 3. Shrnutí pinů FC podle desky (platné)

| Pin MCU | Signál | Periferie |
|---|---|---|
| PA4 / PA5 / PA6 / PA7 | IMU CS / SCK / MISO / MOSI | SPI1, ICM-42688-P |
| PC1 | IMU_INT | EXTI1 |
| PB12 / PB13 / PB14 / PB15 | LoRa CS / SCK / MISO / MOSI | SPI2, SX1280 |
| PC2 / PC3 / PC4 | LORA_BUSY / LORA_DIO1 / LORA_NRST | GPIO / EXTI3 / GPIO |
| PA15 / PC10 / PC11 / PC12 | FLASH CS / SCK / MISO / MOSI | SPI3, W25Q128JVS |
| PB6 / PB7 | I2C1 SCL / SDA | BMP280 (0x76), QMC5883L (0x0D, na GPS desce) |
| PA9 / PA10 | USART1 TX → GPS / RX ← GPS | SAM-M10Q |
| PB11 | ESC_TLM_ALL | USART3_RX |
| PC6 / PC7 / PC8 / PC9 | DSH1–DSH4 | TIM8 CH1–CH4 |
| PC0 | VBAT_SENSE | ADC123_IN10, ×6,6 |
| PA0 | CURR_SENSE | ADC123_IN0, 34 mV/A |
| PC13 | BUZZER | GPIO, aktivní v 1 |
| PB5 | LED „BETA_INAV“ (D8) | GPIO, aktivní v 1 |
| PB8 | LED1 (D9) | GPIO, aktivní v 1 |
| PA11 / PA12 | USB D− / D+ | OTG FS |
| PA13 / PA14 | SWDIO / SWCLK | SWD |
| BOOT0 | 10k na GND, JP1 → 3V3 = DFU | |
| PH0 / PH1 | HSE 8 MHz | |

## 4. Otázky na autora HW
1. Je PB5 („BETA_INAV“) jen stavová LED, nebo má mít jinou funkci?
2. Potvrdit bzučák na **PC13** a dělič **56k/10k** (pak opravit `.md`).
3. Šlo by v příští revizi vyvést USART2 (PA2/PA3) na pájecí body jako záložní vstup pro přijímač?
4. Jaký bude u ESC desky přesný převod proudového senzoru (bočník + zesilovač + odpor)?

---

## 5. Odpovědi autora HW (16. 12. 2026)

1. **`PB5` (`BETA_INAV` → `R20 1k` → `D8`):** Ano, je to čistě **stavová LED (`LED0`)**. Název `BETA_INAV` zůstal jen historicky z původního návrhu schématu, žádnou jinou funkci nemá.
2. **Bzučák `PC13`, dělič `56k / 10k` a ostatní rozdíly z tabulky 1:** **Potvrzeno — platí aktuální deska `HW/Dron/Dron.kicad_pcb`**, tj.:
   - Bzučák je na **`PC13`** (`R22 = 2k2` → `Q1 BC847B`, aktivní v `1`), `PB4` je volný.
   - Napěťový dělič je **`R6 = 56k` / `R7 = 10k`** (`×6,6`, `vbat_scale = 66`).
   - Barometr **`U6` (`BMP280`)** na `I2C1` (`PB6/PB7`, adresa `0x76`) a Blackbox flash **`U3` (`W25Q128JVS`)** na `SPI3` (`PA15, PC10–PC12`) jsou osazené a zapojené přesně tak, jak jsi vytáhl z PCB.
3. **Záložní `USART2` (`PA2/PA3`) — DOPLNĚNO NA DESKU (`16. 12. 2026`):**
   - Na horní stranu **`F.Cu`** desky `HW/Dron/Dron.kicad_pcb` (u horní hrany pod textem `FC F405`, přístupné přímo shora i ve stacku) byly přidány **4 pájecí pady `Ø 1,5 mm` s roztečí `2,54 mm`** a popisky **`5V`**, **`GND`**, **`TX2`**, **`RX2`**:
     - `TP9` (`5V`) → **`+5V`** *(výstup z bucku `TPS54331D` — při letu z baterie bez úbytku na diodě; pozor: při napájení jen z USB bez baterie na něm `+5V` není)*
     - `TP10` (`GND`) → **`GND`**
     - `TP11` (`TX2`) → **`PA2` (`USART2_TX`, `U2` pin `16`)**
     - `TP12` (`RX2`) → **`PA3` (`USART2_RX`, `U2` pin `17`)**
   - Deska je znovu ověřená (`ERC / DRC / Parity = 0 / 0 / 0`), výrobní Gerbery v `HW/Dron/production/Dron_JLCPCB.zip` i 3D náhledy jsou přegenerované. Kdykoli teď půjde snadno připájet záložní UART přijímač (ELRS / CRSF / SBUS) na `USART2`.
4. **Převod proudového senzoru na 4-in-1 ESC (`HW/Dron_ESC`):**
   - Na ESC je **`INA139`** (`g_m = 1 mA/V`, napájený z `+10V_DRV`, lineární rozsah `0–3,3 V`), bočník **`R3 = 0,25 mΩ`** a zátěžový odpor **`R4 = 100 kΩ`** (+ ochranný sériový `R5 = 1 kΩ` do `/CURR_SENSE`).
   - Převod vychází přesně **`25 mV/A`** (rozsah `0–132 A` při `3,3 V`) → v Betaflightu **`ibata_scale = 250`** *(místo původních `340`)*.
   - *Poznámka k nákupu součástek:* pokud bychom při objednávání místo `0,25 mΩ` vzali běžnější bočník (`0,2 mΩ` / `0,3 mΩ` / `0,5 mΩ`), upravíme k němu odpovídajícím způsobem `R4` (`120k` / `82k` / `51k`), aby převod zůstal těsně kolem **`25 mV/A` (`ibata_scale ≈ 250`)** — přesnou finální hodnotu potvrdíme po objednání BOMu.

### Doplňující upřesnění k bodu 2.5 (napájení při ladění z USB)
- **`+5V_SYS` je napájené přes ORing Schottky diody jak z bucku (`D1`), tak z `+5V_USB` (`D2`)** — a konektor `J2` (GPS + kompas) bere napájení právě ze **`+5V_SYS`**.
- Při ladění na stole **jen přes USB tedy poběží celý FC, IMU, barometr, flash, LoRa i externí GPS + kompas** (bez baterie neběží jen ESC a bzučák na `+5V` za buckem).
