# HORNET-KM — Hardwarová specifikace pro vývoj firmwaru

**Datum:** 29. 12. 2026 | **Stav HW:** finální výrobní revize všech 4 desek (commit `869e563`)
**Určeno pro:** vývoj a oživení firmwaru (`Betaflight` na FC, `AM32` na ESC, vlastní `STM32G4` FW na ovladači).

---

## 0. Společné konvence celého dronu

* **Napájení dronu:** **4S LiPo** (`14,8 V` nom., **`16,8 V` max.**).
* **Směr letu (`FWD`):** všechny 3 desky na dronu (**`Dron_ESC`**, **`Dron` FC**, **`Dron_GPS`**) mají šipku **`<- FWD` shodně DOLEVA** (dron letí užší stranou `42 mm` vpřed, delší `56 mm` podél osy letu).
* **Propojovací kabely:**
  * `FC J1 ↔ ESC J1` (8-pin JST-GH): **1:1 (pin 1 → pin 1 až 8 → 8)**. Před prvním zapojením vždy propípat multimetrem — otočený kabel pustí `16,8 V` do telemetrie všech MCU!
  * `FC J2 ↔ GPS J1` (6-pin JST-GH): **1:1 (pin 1 → pin 1 až 6 → 6)**. Připojovat pouze bez napájení.
* **RF bezpečnost:** Oba moduly `E28-2G4M12SX` (na FC i v ovladači) mají IPEX konektor — **nikdy nezapínat bez připojené 2,4 GHz antény!**

---

## 1. `Dron` — Flight Controller (`STM32F405RGT6`, Betaflight)

Konfigurace je již připravena a opravena v [`SW/Betaflight/src/config/configs/HORNET_KM_F405/config.h`](Betaflight/src/config/configs/HORNET_KM_F405/config.h).

### 1.1 Periferie a sběrnice

| Periferie | Čip | Sběrnice / Piny | Poznámka pro FW |
|---|---|---|---|
| **MCU / HSE** | `STM32F405RGT6` | `Y1 = 8 MHz` (`12 pF`) | `SYSTEM_HSE_MHZ 8`, `PB2/BOOT1` natvrdo na `GND` |
| **IMU (Gyro + Acc)** | `ICM-42688-P` (`U5`) | `SPI1` (`PA5/PA6/PA7`, `CS=PA4`, `INT=PC1`) | **`GYRO_1_ALIGN CW180_DEG`** (pro `FWD` doleva — ověřit 3D modelem v konfigurátoru!) |
| **Barometr** | `BMP280` (`U6`) | `I2C1` (`PB6/PB7`), adresa `0x76` | Zatím neosazeno (EOL), dron létá bez něj; případná náhrada `DPS310`/`DPS368` |
| **Kompas (na GPS)** | `QMC5883L` / `QMC5883P` | `I2C1` (`PB6/PB7`), adresa `0x0D` | **`I2C1_CLOCKSPEED 400`** (max. 400 kHz, výchozí BF 800 kHz nefunguje!) |
| **Blackbox Flash** | `W25Q128JVS` (`U3`) | `SPI3` (`PC10/PC11/PC12`, `CS=PA15`) | Ovladač `USE_FLASH_M25P16` (`w25q128fv` je jen pro QSPI) |
| **Rádio 2,4 GHz** | `SX1280` (`E28-2G4M12SX`) | `SPI2` (`PB13/PB14/PB15`, `CS=PB12`, `DIO1=PC3`, `BUSY=PC2`, `RST=PC4`) | Makra: **`RX_EXPRESSLRS_SPI_BUSY_PIN`** a **`RX_EXPRESSLRS_SPI_RESET_PIN`** (opraveno v `config.h`), časovač `TIM5` |
| **GPS (na `Dron_GPS`)** | `SAM-M10Q` | `USART1` (`TX=PA9`, `RX=PA10`) | `USE_GPS`, protokol UBX (výchozí 9600 Bd, BF si rychlost přepne sám) |
| **ESC Telemetrie** | KISS / AM32 | `USART3_RX` (`PB11`) | Sdílená z 4 ESC, 115200 Bd |
| **Záložní UART** | — | `USART2` (`TX=PA2`, `RX=PA3`) | Pájecí body `TX2`/`RX2` |
| **LED / Bzučák** | `D8`, `D9` / `BZ1` | `LED0=PB5`, `LED1=PB8`, `BEEPER=PC13` | Všechny jsou **aktivní v log. `1`** → v BF `*_INVERTED` |

### 1.2 Motory (DShot) & DMA — POZOR na mapování!

* Na konektoru `ESC J1` jsou záměrně prohozené `DSH1`/`DSH2` (`J1.3 = ESC2`, `J1.4 = ESC1`).
* Pro směr letu **`FWD` doleva** (`F.Cu` nahoře) platí v Betaflightu (Quad X):

| Betaflight motor | Pozice na dronu | Pin FC (`TIM8`) | Konektor `J1` | Kanál na ESC (potisk) |
|---|---|---|---|---|
| **Motor 1** | vzadu vpravo | **`PC6`** (`TIM8_CH1`) | `J1.3` | `ESC2` (potisk `M2`) |
| **Motor 2** | vpředu vpravo | **`PC7`** (`TIM8_CH2`) | `J1.4` | `ESC1` (potisk `M1`) |
| **Motor 3** | vzadu vlevo | **`PC9`** (`TIM8_CH4`) | `J1.6` | `ESC4` (potisk `M4`) |
| **Motor 4** | vpředu vlevo | **`PC8`** (`TIM8_CH3`) | `J1.5` | `ESC3` (potisk `M3`) |

* **DMA (DShot burst):** V `config.h` je již zapnuto **`#define DEFAULT_DSHOT_BURST DSHOT_DMAR_ON`** s nekolizními DMA volbami (`1, 1, 0, 1`) — bez burstu by `TIM8 CH1–CH3` kolidovaly na `DMA2 Stream2` a nespustil by se žádný motor ani AM32 passthrough! Po prvním nahrání ověřit v CLI přes `dma show`.

### 1.3 Měření napětí a proudu (ADC)

* **Napětí (`PC0`):** dělič `56 kΩ / 10 kΩ` (poměr `6,6×`) → **`DEFAULT_VOLTAGE_METER_SCALE 66`**.
* **Proud (`PA0`):** na ESC je bočník `R4 = 0,20 mΩ` (`Bourns CSS2H-3920R-L200FE`) + `INA139` (`1 mA/V`) + `R5 = 100 kΩ` = **`20 mV/A`** (rozsah `0–165 A` při `3,3 V`) → **`DEFAULT_CURRENT_METER_SCALE 200`**.
  * *Kalibrace:* `INA139` má vstupní offset (`±1 A` typ., až `±7,5 A` max.) → po oživení na zahřáté desce zkalibrovat `ibata_offset` bez zátěže a ověřit `ibata_scale` klešťovým ampérmetrem.

### 1.4 Programování FC
* **USB DFU:** propojit `JP1` (`BOOT0=1`, `BOOT1=0` natvrdo přes `PB2→GND`), **před DFU odpojit `J2` (GPS)** (může blokovat USART1 bootloader detekci).
* **SWD (`J3`):** na pin `J3.1` (`+3V3`) **nikdy nepřivádět cizí napětí** (limit zpětného napětí LDO je `0,3 V`).

---

## 2. `Dron_ESC` — 4-in-1 ESC (`4× STM32G071K8U6`, AM32)

> **KRITICKÉ UPOZORNĚNÍ:** Deska používá standardní **`STM32G071K8U6`** (`64 KB` Flash, **bez `N`**) se spodní fází W (`IN_WL`) na **`PB1` (Pin 16)**. **NEPOUŽÍVAT hotový release `AM32_AORC_PD_G071_2.22.hex`** (ten budí fázi W z `PB15`, spodní MOSFET fáze W by vůbec nespínal)!

### 2.1 Přesné mapování pinů (shodné pro všechny 4 kanály `U4`, `U6`, `U9`, `U11`)

| Funkce | Pin MCU | Port | Poznámka |
|---|---|---|---|
| **DShot vstup** | Pin `13` | **`PA6`** | `TIM3_CH1` (`AF1`) |
| **Fáze U (Phase C) HI / LO** | Pin `18` / Pin `14` | **`PA8`** / **`PA7`** | `TIM1_CH1` / `TIM1_CH1N` (`AF2`) |
| **Fáze V (Phase B) HI / LO** | Pin `22` / Pin `15` | **`PA11 [PA9]`** / **`PB0`** | `TIM1_CH2` (PA11 remap) / `TIM1_CH2N` (`AF2`) |
| **Fáze W (Phase A) HI / LO** | Pin `23` / Pin `16` | **`PA12 [PA10]`** / **`PB1`** | `TIM1_CH3` (PA12 remap) / `TIM1_CH3N` (`AF2`) |
| **BEMF U / V / W** | Pin `7` / `9` / `31` | **`PA0`** / **`PA2`** / **`PB7`** | `COMP1_INM IO3` / `COMP2_INM IO3` / `COMP2_INM IO2` |
| **Virtuální střed (`COMP_N`)** | Pin `8`, `10` | **`PA1`**, **`PA3`** | `COMP1_INP IO3` / `COMP2_INP IO3` (dělič `3×33k` vs `1,1k`) |
| **Napětí baterie (`VBAT`)** | Pin `12` | **`PA5`** | Dělič `33 kΩ / 3,3 kΩ` (`11:1`) → **`TARGET_VOLTAGE_DIVIDER 110`** |
| **Telemetrie (`ESC_TLM`)** | Pin `30` | **`PB6`** | `USART1_TX` (`AF0`), open-drain + společný `4,7 kΩ` pull-up |
| **Proud (`CURR`)** | Pin `11` | `PA4` | **NEZAPOJENO** — v AM32 proudové ADC vypnout (proud měří FC) |
| **LED strip** | Pin `32` | `PB8` | **NEZAPOJENO** — `USE_LED_STRIP` vypnout |
| **SWDIO / SWCLK / NRST** | Pin `24` / `25` / `6` | `PA13` / `PA14` / `PF2` | Vyvedeno na testpointy |

### 2.2 Jak vytvořit vlastní AM32 target (`HORNET_KM_G071`)

1. **Bootloader (hotový, netřeba překládat):** **`AM32_G071_BOOTLOADER_PA6_64K_V20.hex`**.
2. **Firmware (vlastní target v `AM32/Inc/targets.h`):**
   * Zkopírovat definici **`HARDWARE_GROUP_G0_G`** jako novou skupinu (např. `HARDWARE_GROUP_HORNET_KM`) a provést **přesně 2 změny**:
     * **SMAZAT** `#define N_VARIANT`
     * **ZMĚNIT** `#define PHASE_A_GPIO_LOW LL_GPIO_PIN_15` → **`#define PHASE_A_GPIO_LOW LL_GPIO_PIN_1`** (`GPIOB`)
   * Definice targetu:
     * `#define SIXTY_FOUR_KB_MEMORY` (`K8U6` má 64 KB Flash)
     * `#define DEAD_TIME 60` (`0,94 µs` při 64 MHz — bezpečná rezerva pro `BSC028N06NS`, `FD6288Q` má neinvertovaný `HIN`/`LIN`)
     * `#define TARGET_VOLTAGE_DIVIDER 110`
     * `#define USE_SERIAL_TELEMETRY`
     * **NEZAPÍNAT** `USE_LED_STRIP`, **NEZAPÍNAT** proudový limit na ESC, v konfigurátoru **vypnout „30ms telemetry“** (4 ESC sdílejí jeden vodič, používat polling z FC).
   * **Doporučená PWM frekvence:** **`24 kHz`** (minimální spínací ztráty; trvalý proud v ofuku ~`18 A/motor`, špičky `30–35 A/motor` max. ~`5 s`).
   * **Po nahrání přes SWD:** ESC bude vypadat mrtvě, dokud v AM32 konfigurátoru (přes FC passthrough) poprvé **neuložíš výchozí EEPROM nastavení**!

### 2.3 Testpointy pro programování 4× STM32 na `Dron_ESC`

| ESC | Strana PCB | SWDIO | SWCLK | NRST | GND |
|---|---|---|---|---|---|
| **ESC1** (`U4`) | Top (`F.Cu`) | `TP10` | `TP11` | `TP8` | `TP7` (Top) / `TP2` (Bot) |
| **ESC2** (`U6`) | Top (`F.Cu`) | `TP14` | `TP15` | `TP12` | `TP7` / `TP2` |
| **ESC3** (`U9`) | Bottom (`B.Cu`) | `TP18` | `TP19` | `TP16` | `TP7` / `TP2` |
| **ESC4** (`U11`) | Bottom (`B.Cu`) | `TP22` | `TP23` | `TP20` | `TP7` / `TP2` |

* **Napájení při programování:** laboratorní zdroj `12 V` s proudovým limitem **`0,2 A`** na silové pady `J2` (s odpojeným FC a bez motorů). Měření napětí: `+10V` na `TP6` (Top) / `TP3` (Bot), `+3V3` na `TP4`. **NIKDY nepřivádět napětí na `TP9` (to je `/DSH1`!) ani `3,3 V` přímo do `TP4`!**

---

## 3. `Dron_GPS` (`SAM-M10Q` + `QMC5883L`, `40 × 40 mm`)

* **Napájení:** `5 V` z FC `J2` → interní LDO `RT9080-33GJ5` (`3,3 V`).
* **Připojení k FC:** `USART1` (`PA9/PA10`) pro GPS (UBX) + `I2C1` (`PB6/PB7`, **`400 kHz`**) pro kompas (`0x0D`).
* **Orientace šipky `<- FWD`:** míří **doleva** (stejně jako FC a ESC), konektor `J1` míří **dozadu** do těla dronu.
* **Nastavení v Betaflight CLI:**
  ```text
  feature GPS
  set i2c1_clockspeed_khz = 400
  set align_mag = CW90FLIP
  save
  ```
  *(Pozn.: `CW90FLIP` platí pro **`QMC5883L`**. Pokud by byl osazen novější **`QMC5883P`**, má otočené osy — ověřit venku proti buzole!)*

---

## 4. `Dron_Controler` — Ruční RC ovladač (`STM32G431KBT6`, vlastní FW)

* **MCU:** `STM32G431KBT6` (`LQFP32`, `128 KB` Flash, `32 KB` RAM, až `170 MHz`).
* **Hodiny:** **bez externího krystalu** (`HSI16` + PLL; pro `USB FS` použít **`HSI48` + `CRS`** synchronizované z USB SOF).
* **Napájení:** 1S LiPo (`3,0–4,2 V`) přes nabíječku `BQ24072` (`J2` = pouze nabíjení `CHG`) a buck-boost `TPS63021` (`+3V3`). Konektor `J1` (`DATA`) slouží jen pro USB komunikaci s PC.

### 4.1 Kompletní ověřený pinout `U5` (`STM32G431KBT6`)

| Pin | Port STM32G431 | Síť v PCB | Funkce / Poznámka pro FW |
|---|---|---|---|
| `1` | `VDD` | `+3V3` | Napájení |
| `2` | **`PF0`** | `/SW8` | Tlačítko `SW4` (externí pull-up `10k` na `+3V3` + `10k` sériový, aktivní v `0`) |
| `3` | **`PF1`** | `/VBAT_SENSE` | **ADC (`ADC1_IN10`)** — dělič `R18=100k / R19=100k` (**`1:2`** → `V_BAT = 2 × V_ADC`) |
| `4` | `PG10-NRST` | `/NRST` | Reset (`J4.5`) |
| `5` | **`PA0`** | `/VL` | **ADC (`ADC1_IN1`)** — levý joystick `U7`, vertikální osa |
| `6` | **`PA1`** | `/HL` | **ADC (`ADC1_IN2`)** — levý joystick `U7`, horizontální osa |
| `7` | **`PA2`** | `/HR` | **ADC (`ADC1_IN3`)** — pravý joystick `U8`, horizontální osa |
| `8` | **`PA3`** | `/VR` | **ADC (`ADC1_IN4`)** — pravý joystick `U8`, vertikální osa |
| `9` | **`PA4`** | `/NSS_CTS` | **`SPI1_NSS`** (SW CS) → rádio `E28-2G4M12SX` (`SX1280`) |
| `10` | **`PA5`** | `/SCK_RTS` | **`SPI1_SCK`** → rádio `SX1280` |
| `11` | **`PA6`** | `/MISO` | **`SPI1_MISO`** → rádio `SX1280` |
| `12` | **`PA7`** | `/MOSI` | **`SPI1_MOSI`** → rádio `SX1280` |
| `13` | **`PB0`** | `/BUSY` | Rádio `SX1280` `BUSY` (digitální vstup — čekat na `0` před každým SPI příkazem!) |
| `14` | `VSSA` | `GND` | Analogová zem |
| `15` | `VDDA` | `+3V3A` | Analogové napájení (`FB1` ferit + blokování) |
| `16` | `VSS` | `GND` | Zem |
| `17` | `VDD` | `+3V3` | Napájení |
| `18` | **`PA8`** | `/SW5` | Tlačítko `SW1` (externí pull-up `10k`, aktivní v `0`) |
| `19` | **`PA9`** | `/SW6` | Tlačítko `SW2` (externí pull-up `10k`, aktivní v `0`) |
| `20` | **`PA10`** | `/SW7` | Tlačítko `SW3` (externí pull-up `10k`, aktivní v `0`) |
| `21` | **`PA11`** | `/D-_PA11` | `USB_DM` (`J1` DATA) |
| `22` | **`PA12`** | `/D+_PA12` | `USB_DP` (`J1` DATA) |
| `23` | **`PA13`** | `/SWDIO` | SWD (`J4.4`) |
| `24` | **`PA14`** | `/SWCLK` | SWD (`J4.2`) |
| `25` | `PA15` | `NC` | Nezapojeno |
| `26` | **`PB3`** | `/DIO1` | Rádio `SX1280` `DIO1` (`EXTI` přerušení TX/RX done) |
| `27` | **`PB4`** | `/NRESET` | Rádio `SX1280` `NRESET` (výstup, aktivní v `0`) |
| `28` | **`PB5`** | `/VBUS_SENSE` | **Pouze digitální vstup!** (PB5 nemá ADC; dělič `100k/150k` dává `3,0 V` při `5 V` na `J1`) |
| `29` | **`PB6`** | `/SEL_L` | Tlačítko levého joysticku `U7` (**zapnout interní pull-up**, aktivní v `0`) |
| `30` | **`PB7`** | `/SEL_R` | Tlačítko pravého joysticku `U8` (**zapnout interní pull-up**, aktivní v `0`) |
| `31` | **`PB8-BOOT0`** | `Net-(U5-PB8)` | `R20 = 10 kΩ` pull-down na `GND` (normální boot z Flash) |
| `32` | `VSS` | `GND` | Zem |

### 4.2 Čtyři povinné věci ve firmwaru ovladače (chytáky z auditu!)

1. **Hned po startu vypnout UCPD dead-battery pull-downy (`OB-02`):**
   ```c
   RCC->APB1ENR1 |= RCC_APB1ENR1_PWREN;
   PWR->CR3 |= PWR_CR3_UCPD_DBDIS;
   ```
   *Bez tohoto řádku drží interní `5,1 kΩ` odpory STM32G4 pin `PB6` (`/SEL_L`) v log. `0` (trvale „stisknuté“ tlačítko) a ovlivňují i `PB4` (`/NRESET` rádia)!*
2. **Středící joysticky `FJ08K-S` a bezpečnost plynu (`OV-07`):**
   * Oba joysticky se mechanicky vracejí do středu (~`50 %` ADC). Pokud by plyn šel přímo `1:1`, při puštěné páce by posílal `50 %` plynu a dron by nešel armovat (nebo by vystřelil!).
   * **Řešení:** plyn počítat **přírůstkově** (nebo použít horní polovinu dráhy + tlačítko pro arm/nulu), a **vždy po zapnutí nebo při failsafe začínat plynem na `0 %`**. Navíc provést softwarovou kalibraci středu a koncových poloh (`min / mid / max` + deadzone) pro oba `FJ08K-S` (každý je na desce otočen o `180°`).
3. **RF výkon v EU limitu (`OV-08`):**
   * Držet vyzařovaný výkon pod **`10 dBm EIRP`** (při 2 dBi anténě nastavit `SX1280` max. na **`+6` až `+8 dBm`**).
4. **Rádiový protokol bez externího krystalu (`OV-09`):**
   * `STM32G431` běží na interním `HSI16` (±1 %). Pro vlastní protokol na `SX1280` (např. jednoduchý LoRa/FLRC paket 50–100 Hz) to vůbec nevadí; u `ExpressLRS` v nejpomalejších režimech by mohla tolerance hodin dělat problémy se synchronizací.
5. **Konektor `J4` (SWD):** Pin `1 = +3V3` (pouze reference pro ST-LINK, nenapájet přes `J4`), `2 = SWCLK`, `3 = GND`, `4 = SWDIO`, `5 = NRST`.
