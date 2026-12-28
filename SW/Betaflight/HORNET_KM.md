# Betaflight pro HORNET-KM (ročníková práce – dron)

Upravená kopie Betaflightu jen pro náš letový kontrolér **HORNET_KM_F405**
(deska `SW_HW_git/HW/Dron`, STM32F405RGT6). Vše, co naše deska nepotřebuje,
je smazané. Firmware se přeloží a ověřuje se na každém kroku čistým buildem.

- Základ: `betaflight/betaflight` větev `master`, commit `e83c4e9bf` (verze `2027.6.0-dev`)
- Naše změny: lokální git větev **`hornet-km`** (každý krok je samostatný commit, jde vrátit)
- Konfigurace desky: [`src/config/configs/HORNET_KM_F405/config.h`](src/config/configs/HORNET_KM_F405/config.h)

## Překlad

Potřeba (Windows):
1. GNU make: `winget install ezwinports.make`
2. Překladač ARM GCC 13.3: `make arm_sdk_install` (stáhne se do `tools/`)
3. Git Bash (je součástí Gitu pro Windows)

```
make CONFIG=HORNET_KM_F405
```

Výsledek: `obj/betaflight_2027.6.0_STM32F405_HORNET_KM_F405.hex`

## Nahrání do FC

- **USB DFU:** zapájet JP1 (BOOT0 → 3V3), připojit USB, v Betaflight konfigurátoru
  *Firmware Flasher → Load Firmware [Local]* → vybrat `.hex`. Pak JP1 rozpájet.
  Další aktualizace už jdou bez propojky (konfigurátor FC sám přepne do DFU).
- **SWD:** ST-Link na J3 (STM32CubeProgrammer).

## Co je zapnuté (podle desky)

| Část | Nastavení |
|---|---|
| IMU ICM-42688-P | SPI1 (PA4 CS, PA5–7), INT PC1, `GYRO_1_ALIGN CW180_DEG` (FWD doleva) |
| Barometr BMP280 | I2C1 (PB6/PB7), adresa 0x76 |
| Kompas QMC5883L (+ záloha HMC5883L) | I2C1, na GPS desce |
| Flash W25Q128JV (blackbox) | SPI3 (PC10–12), CS PA15, ovladač `m25p16` |
| Rádio SX1280 | SPI2 (PB12 CS), BUSY PC2, DIO1 PC3, RESET PC4 – zatím jako přijímač ExpressLRS |
| GPS | USART1 (PA9/PA10) |
| Záložní UART | USART2 (PA2/PA3) – pájecí body TX2/RX2 |
| Telemetrie ESC (AM32) | USART3 RX (PB11) |
| Motory DShot | PC6–PC9 (TIM8 CH1–4) |
| Napětí / proud | PC0 (`vbat_scale 66`), PA0 (`ibata_scale 200`) |
| LED / bzučák | PB5, PB8 / PC13 (vše aktivní v 1) |

## Co je potřeba ověřit na hotovém dronu

1. **Natočení IMU** (`align_gyro`): v konfigurátoru na záložce *Setup* naklonit dron
   a zkontrolovat 3D model. `CW180_DEG` je odvozené pro směr letu FWD doleva (podle ESC), ověřit na HW.
2. **Pořadí motorů:** Betaflight Quad X = 1 vzadu vpravo (`PC6` / ESC2), 2 vpředu vpravo (`PC7` / ESC1), 3 vzadu vlevo (`PC9` / ESC4),
   4 vpředu vlevo (`PC8` / ESC3). Ověřit na záložce *Motors* (bez vrtulí!), případně přeřadit `resource`.
   Směr otáčení se nastaví v AM32.
3. **Napětí a proud:** porovnat s multimetrem, doladit `vbat_scale`, `ibata_scale` a `ibata_offset`
   (200 platí pro bočník `R4` 0,20 mΩ + `R5` 100k na ESC = 20 mV/A).
4. **DMA:** v CLI `dma show` a `timer show` – zkontrolovat, že DShot, SPI a ADC nekolidují.
5. **Rádio:** protokol zatím není rozhodnutý (GitHub issue #5). Teď je zapnutý ExpressLRS 2,4 GHz.
6. **Kompas:** kalibrace a natočení (`align_mag`) podle toho, jak bude GPS deska na stožáru.

## Co jsem smazal

- **Jiné procesory:** platformy APM32, AT32, CH32, ESP32, GD32, PICO, X32, UM32, simulátor (SITL)
  a všechny STM32 kromě F405 (C5, F411, F446, F7, G4, H5, H7, N6), jejich knihovny a submoduly.
- **Konfigurace cizích desek:** submodul `src/config` (148 výrobců) – zůstala jen naše deska.
- **Senzory, které nemáme:** všechny ostatní gyroskopy (MPU6000/6500, BMI160/270/423, ICM20xxx,
  ICM456xx, LSM6xx…), barometry (MS5611, BMP388, DPS310, LPS…), kompasy (AK89xx, IST8310, LIS…),
  flash čipy (W25N, W25M, MT29F, FM25V02A, QSPI W25Q128FV).
- **Jiná rádia a protokoly:** SPI přijímače CC2500, A7105, CYRF6936, NRF24, SX127x;
  sériové protokoly Spektrum, SRXL2, SUMD, SUMH, XBUS, JetiExBus, FPort, GHST;
  telemetrie FrSky, SmartPort, HoTT, LTM, JetiExBus, GHST, SRXL.
- **Hardware, který na desce není:** OSD čip MAX7456 a FrSky OSD, vysílače videa (RTC6705,
  SmartAudio, Tramp), SD karta, IR transpondér, ovládání kamery, OLED/LCD displej.
- **Upstream věci:** unit testy (`src/test`, `lib/test`) a GitHub CI (`.github/workflows`).

## Co jsem nechal, i když to teď nepoužíváme

Může se hodit později:
- **Přijímače na UART** CRSF (ExpressLRS), SBUS, iBUS – pro záložní USART2.
- **MAVLink** (submodul `lib/modules/mavlink`) – telemetrie, např. pro Android aplikaci.
- **ESC passthrough (4way)** – nastavování AM32 přes FC.
- **Dálkoměry a optical flow** – přes volný UART (např. TF-Luna) pro držení výšky.
- **LED pásek, PINIO, serva, gimbal, PID audio** – malé, část je navázaná na nastavení.
- **OSD/CMS přes MSP** – pro případné digitální video.

## Další úpravy mimo mazání

- `Makefile`: krok `validate-deps` zapisuje seznamy souborů přes `$(file)`, protože
  `make` na Windows má limit délky příkazové řádky 32 kB (jinak build na Windows padal).
- `src/main/target/common_pre.h` a `common_post.h`: vypnuté výchozí funkce, jejichž
  kód je smazaný; zjednodušená logika výběru flash ovladače.
- `src/main/pg/rx.h`: rozsah `spektrum_sat_bind` zůstal kvůli kompatibilitě CLI/MSP.
