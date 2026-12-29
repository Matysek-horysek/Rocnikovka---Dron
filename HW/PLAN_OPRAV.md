# Plán oprav: FC, GPS, ovladač

**Datum:** 29. 12. 2026. Vychází z auditů v1 (`Dron`, `Dron_GPS`, `Dron_Controler`). Zatím se nic neopravilo.

## Zásady, které šetří čas

1. **Nejdřív díly, pak desky.** Na dodání se čeká nejdéle a joystick musí být v ruce dřív, než se objedná ovladač.
2. **Každá deska se otevře jen jednou.** Všechny její opravy najednou, pak jeden DRC a jeden export.
3. **Opravuje se jen to, co po výrobě nejde snadno napravit.** Zbytek se řeší nákupem, postupem nebo firmwarem.
4. **Firmware počká na dobu, kdy se desky vyrábějí.**

## Krok 1: rozhodnutí a nákup (ty, jde z mobilu)

| Co | Doporučení | Co na tom čeká |
|---|---|---|
| Joystick | 2× **COM-09032**, deska se kvůli němu nemění | objednávka ovladače |
| Velikost GPS | **40 × 40 mm s otvory v rozích**, pokud se na dron vejde | úprava GPS |
| Kompas | modul GY-271 s čipem QMC5883L (zkontrolovat označení čipu) | osazení GPS |
| LDO pro GPS | RT9080-33GJ5, žádná náhrada | osazení GPS |
| Barometr FC | zatím neosazovat, dron létá i bez něj | nic |
| Krystal FC | 12 pF, C2450805 nebo C555577 | osazení FC |
| Procesor FC | STM32F405RGT6 (C15742), ne APM32 | osazení FC |
| Diody FC D1–D3 | B340A-13-F, nebo SS34 v pouzdru SMA | osazení FC |

## Krok 2: úpravy desek (Claude, KiCad musí být zavřený)

Pořadí je od nejrychlejší po nejdelší.

### 2a. Ovladač, jen potisk
- [ ] posunout popisky J4 o 2,54 mm dolů, „3V3“ k pinu 1 (OV-02)
- [ ] doplnit `+` a `-` k baterii J3 (OV-03)

### 2b. FC
- [ ] odsunout +5V od šroubu H3, zákaz mědi o průměru 6,5 mm kolem H1–H4 (FC-01)
- [ ] otočit šipku FWD doleva (FC-05)
- [ ] spojit PB2/BOOT1 s GND, ve schématu i na desce (FD-02)
- [ ] zmenšit otvory masky u IMU na velikost padů (FC-03)
- [ ] přidat GND prokovy k C29, C33, U7.2, U7.7 a U2.12 (FA-04, FA-05)

### 2c. GPS, jen při volbě 40 × 40 mm
- [ ] zvětšit obrys a zemní plochy, součástky nechat na místě (GD-02)
- [ ] přidat 4 montážní otvory (GC-02)

Bez zvětšení se deska GPS neupravuje, jen je potřeba navrhnout plastový rámeček.

### 2d. Společně pro upravené desky
- [ ] ERC, DRC a shoda schématu s deskou: 0 chyb
- [ ] porovnat starou a novou desku, že se nezměnilo nic navíc
- [ ] nový export `production\` a kontrola proti desce
- [ ] commit každé desky zvlášť

## Krok 3: objednávky (ty)

| Objednávka | Kdy | Šablona |
|---|---|---|
| **1. FC + GPS** | hned po kroku 2 | FC horní strana, GPS obě strany |
| **2. Ovladač** | až joystick sedne na výtisk desky 1:1 | strana B |

Když joystick dorazí dřív, než objednáš první dvě desky, dej všechny tři do jedné objednávky.

Všechny desky: 4 vrstvy, 1,6 mm, ENIG, zelená maska, elektrický test.

## Krok 4: firmware, zatímco se desky vyrábějí (Claude)

- [ ] FC: opravit názvy `RX_EXPRESSLRS_SPI_BUSY_PIN` a `RX_EXPRESSLRS_SPI_RESET_PIN` (FD-01)
- [ ] FC: I2C1 na 400 kHz (FD-04)
- [ ] FC: zapnout GPS a nastavit `align_mag` podle montáže (GD-03, GD-01)
- [ ] ESC: vlastní AM32 target s PB1, hotový `AORC_PD_G071` se nesmí nahrát
- [ ] Ovladač: nový firmware, plyn od nuly, výkon rádia pod 10 dBm EIRP (OV-07 až OV-09)
- [ ] krabička ovladače a držák baterie (OV-06)

## Krok 5: osazení a oživení (ty)

1. **FC** první, z USB a bez rádia. Bez něj nejde vyzkoušet nic dalšího.
2. **GPS**, připojit k hotovému FC vždy bez napájení.
3. **Ovladač**, nejdřív změřit polaritu baterie. Pak spojení s FC, **bez vrtulí**.

Postupy s hodnotami a podmínkami STOP jsou v auditech.

## Co se teď schválně neopravuje

| Nález | Proč | Co místo toho |
|---|---|---|
| FC-02, mezery 0,09 mm | na limitu výroby, ale v něm; znamenalo by nové vedení cest | elektrický test |
| FA-03, FD-06, měnič pod rádiem | nové rozmístění desky | porovnat signál na USB a na baterii |
| OV-04, pin EN2 nabíječky | s 5 V se nic nestane | nabíjet jen z běžného 5V USB |
| GD-01, šipka na GPS | stačí nastavení | `align_mag` |
| FA-01, FA-02, FD-03 | stačí postup | napětí nepřivádět na J3.1, pojistka v kabelu J1, před DFU odpojit GPS |
