# SW – firmware dronu

Přehled toho, co je potřeba vědět k softwaru. HW problémy a rozdíly mezi deskou a dokumentací jsou v [`../HW/problemy_HW_vs_dokumentace.md`](../HW/problemy_HW_vs_dokumentace.md).

## 1. Části softwaru

| Zařízení | MCU | Firmware | Stav |
|---|---|---|---|
| Letový kontrolér (FC) | STM32F405RGT6 | **Betaflight** (zatím beze změn) | Zvoleno, zatím se neupravuje |
| ESC (4-in-1) | STM32G071KBU6**N** | **AM32**, skupina `HARDWARE_GROUP_G0_G`, vychází z targetu `AORC_PD_G071` | Hotový open-source, vytvořit vlastní target |
| Ovladač | STM32G431KBT6 | **vlastní** (STM32 HAL/LL) | Nezačato, záleží na volbě rádiového protokolu |
| Android aplikace | – | vlastní | Nezačato |

## 2. Betaflight (FC)

- Lokální kopie: klon `github.com/betaflight/betaflight`, větev `master` (vývojová, `4.5.0-1690-ge83c4e9bf`, commit `e83c4e9bf`), zhruba 590 MB včetně `.git`.
- Složka `SW/Betaflight` je zatím **prázdná** (jen `.gitkeep`, protože git neumí uložit prázdnou složku). Betaflight se do ní doplní později, doporučeně jako git submodul (repo tak zůstane malé), případně z vlastního forku.
- Pro létání doporučeno přejít z `master` na **poslední stabilní vydání**.
- Konfigurace desek (`src/config`) je v Betaflightu samostatný submodul (`betaflight/config`). Pro naši desku bude potřeba vlastní `config.h`.

### 2.1 Co Betaflight podporuje z našeho HW

| HW | Betaflight define / nastavení | Poznámka |
|---|---|---|
| ICM-42688-P (SPI1, INT PC1) | `USE_ACC_SPI_ICM42688P`, `USE_GYRO_SPI_ICM42688P` | ✅ |
| BMP280 (I2C1, 0x76) | `USE_BARO_BMP280`, `BARO_I2C_INSTANCE I2CDEV_1` | ✅ |
| QMC5883L (I2C1, 0x0D) | `USE_MAG_QMC5883`, `MAG_I2C_INSTANCE I2CDEV_1` | ✅ |
| W25Q128JVS (SPI3, CS PA15) | `USE_FLASH_W25Q128FV`, blackbox na flash | ✅ |
| GPS SAM-M10Q (USART1) | `USE_GPS`, protokol UBX | ✅ Výchozí 38400 Bd, Betaflight si rychlost nastaví sám |
| DShot (TIM8, PC6–PC9) | `TIMER_PIN_MAPPING`, DShot 300/600, obousměrný DShot | ✅ Pozor na DMA, viz HW dokument |
| ESC telemetrie (USART3 RX, PB11) | `USE_ESC_SENSOR` | ✅ KISS telemetrie z AM32 |
| Napětí baterie (PC0) | `ADC_VBAT_PIN PC0`, `vbat_scale = 66` | ✅ Dělič 56k/10k |
| Proud (PA0) | `ADC_CURR_PIN PA0`, `ibata_scale = 340` | ✅ 34 mV/A, offset doladit |
| Bzučák (PC13) | `BEEPER_PIN PC13`, ne invertovaný | ✅ Aktivní bzučák |
| LED (PB5, PB8) | `LED0_PIN PB5`, `LED1_PIN PB8` | ✅ |
| USB (PA11/PA12) | VCP | ✅ Konfigurátor, MSC pro stažení blackboxu |
| Passthrough na ESC | ESC passthrough (BLHeli/AM32) | ✅ Nastavování AM32 přes FC |
| **SX1280 (SPI2)** | `USE_RX_EXPRESSLRS`, `RX_SPI_*`, `RX_EXPRESSLRS_SPI_BUSY_PIN PC2`, `RX_SPI_EXTI_PIN PC3`, `RX_EXPRESSLRS_SPI_RESET_PIN PC4` | ⚠️ **Jen protokol ExpressLRS**, viz níže |

### 2.2 Předběžný návrh konfigurace desky (zatím jen poznámka, nic se neměnilo)

```c
#define FC_TARGET_MCU     STM32F405
#define BOARD_NAME        DRON_FC

#define USE_ACC_SPI_ICM42688P
#define USE_GYRO_SPI_ICM42688P
#define USE_BARO_BMP280
#define USE_MAG_QMC5883
#define USE_FLASH_W25Q128FV
#define USE_RX_EXPRESSLRS          // nebo vlastní protokol – zatím nerozhodnuto

#define GYRO_1_SPI_INSTANCE  SPI1
#define GYRO_1_CS_PIN        PA4
#define GYRO_1_EXTI_PIN      PC1
#define SPI1_SCK_PIN PA5
#define SPI1_SDI_PIN PA6
#define SPI1_SDO_PIN PA7

#define RX_SPI_INSTANCE      SPI2
#define RX_SPI_CS_PIN        PB12
#define RX_SPI_EXTI_PIN      PC3
#define RX_EXPRESSLRS_SPI_BUSY_PIN  PC2
#define RX_EXPRESSLRS_SPI_RESET_PIN PC4
#define SPI2_SCK_PIN PB13
#define SPI2_SDI_PIN PB14
#define SPI2_SDO_PIN PB15

#define FLASH_SPI_INSTANCE   SPI3
#define FLASH_CS_PIN         PA15
#define SPI3_SCK_PIN PC10
#define SPI3_SDI_PIN PC11
#define SPI3_SDO_PIN PC12

#define I2C1_SCL_PIN PB6
#define I2C1_SDA_PIN PB7
#define BARO_I2C_INSTANCE I2CDEV_1
#define MAG_I2C_INSTANCE  I2CDEV_1

#define UART1_TX_PIN PA9     // -> GPS
#define UART1_RX_PIN PA10    // <- GPS
#define UART3_RX_PIN PB11    // ESC telemetrie

#define MOTOR1_PIN PC6       // TIM8 CH1
#define MOTOR2_PIN PC7       // TIM8 CH2
#define MOTOR3_PIN PC8       // TIM8 CH3
#define MOTOR4_PIN PC9       // TIM8 CH4

#define ADC_VBAT_PIN PC0
#define ADC_CURR_PIN PA0
#define BEEPER_PIN   PC13
#define LED0_PIN     PB5
#define LED1_PIN     PB8

#define DEFAULT_VOLTAGE_METER_SCALE 66
#define DEFAULT_CURRENT_METER_SCALE 340
```

Názvy defines se mezi verzemi Betaflightu mění. Před použitím je ověřit podle existujícího F405 configu v `betaflight/config`.

### 2.3 Pořadí motorů
Betaflight (Quad X) má pevné pořadí: **1 = vzadu vpravo, 2 = vpředu vpravo, 3 = vzadu vlevo, 4 = vpředu vlevo**. Buď se tak zapojí DSH1–4 na rámu, nebo se pořadí přemapuje (`resource`/`MOTORx_PIN`, případně v konfigurátoru). Směr otáčení se nastaví v AM32 (reverse), ne zapojením.

## 3. Rádiový link – hlavní otevřené rozhodnutí

Betaflight umí SX1280 obsloužit jen jako **přijímač ExpressLRS**. Varianty:

| Varianta | FC (Betaflight) | Ovladač (G431) | Náročnost |
|---|---|---|---|
| **A – ExpressLRS** | hotové (ELRS SPI RX) | napsat ELRS vysílač (FHSS, sync, binding phrase, OTA pakety, telemetrie). G431 nemá krystal, časování je riziko | vysoká na ovladači |
| **B – vlastní protokol** | dopsat nový SPI přijímač do `src/main/rx/` (vzor: `expresslrs.c`, `cc2500_*`) | jednoduchý vlastní vysílač | střední, plná kontrola nad telemetrií pro aplikaci |
| **C – odložit** | nastavit ELRS, rozhodnout později | – | – |

Doporučení: **B**. Rozhodnutí zatím nepadlo.

Požadavky na link: povely ≥ 50 Hz, failsafe při výpadku > 0,5–1 s (Betaflight má vlastní failsafe), max. 20 dBm EIRP (ČTÚ/EU). Na ovladači s anténou 8 dBi stáhnout výkon zhruba o 1 dB.

## 4. AM32 (ESC)
- Repo `github.com/am32-firmware/AM32`, skupina `HARDWARE_GROUP_G0_G` (čip ve variantě „N“ nemá PB3–PB5).
- Target odvodit z `AORC_PD_G071`, `TARGET_VOLTAGE_DIVIDER 110` (33k/3,3k), měření proudu na ESC vypnout (proud měří FC).
- První nahrání bootloaderu a firmwaru přes SWD testpointy, další aktualizace přes Betaflight passthrough.

## 5. Ovladač (G431) – poznámky
- Bez krystalu: USB z **HSI48 + CRS**, jádro z HSI16 přes PLL.
- 4× ADC joysticky (kalibrace středu, mrtvá zóna), 6 tlačítek s interním pull-upem, SX1280 na SPI1, USB CDC do Androidu (binární rámce s CRC).
- Programování jen přes SWD.

## 6. Překladové prostředí
- Na tomto PC chybí `make` a `arm-none-eabi-gcc`. Doporučeno postavit přes **WSL** (Ubuntu): `make arm_sdk_install`, potom `make CONFIG=<naše_deska>`.
- Nahrávání do FC: propojka JP1 (BOOT0 → 3V3) a USB DFU přes Betaflight konfigurátor, nebo SWD (ST-Link).

## 7. TODO
- [ ] Rozhodnout rádiový protokol (A/B/C)
- [ ] Doplnit Betaflight do `SW/Betaflight` (doporučeno submodul / fork)
- [ ] Zvolit verzi Betaflightu (stabilní vs. master)
- [ ] Opravit `Dron_kontext_pro_SW.md` podle HW dokumentu
- [ ] Vytvořit config desky pro Betaflight
- [ ] Rozchodit překlad ve WSL
- [ ] AM32 target pro ESC
- [ ] Firmware ovladače
