# HORNET-KM v1.0 — Akční seznam oprav před objednáním (4S LiPo)

Sloučený výstup dvou nezávislých HW auditů (Helium + Claude Opus) — obsahuje **pouze položky, které opravujeme/vylepšujeme před výrobou** (provozní napájení projektu je **4S LiPo, max. 16,8 V**, montážní rozteč stacku **56 × 42 mm**, přepólování `XT60` řešeno mechanicky konektorem + výrazným `+`/`-` na silkscreenu).

---

## 1. `Dron_ESC` (6-vrstvá 4-in-1 ESC)

### Schéma (stav: HOTOVO ✅)
- [x] **Doplnit `12×` bootstrap diodu (`D_BS`) k budičům `FD6288Q` (`U5`, `U7`, `U10`, `U12`):** `D7–D18` (`BAT46W`, `SOD-323`) zapojeny v `ESC.kicad_sch` (`A → +10V_DRV`, `K → VB1/VB2/VB3`).
- [x] **Doplnit `24×` `G–S` pull-down rezistor (`10k`, `0603`) k MOSFETům:** zapojeny v `ESC.kicad_sch` (`HS` mezi `G` a `MOTOR_U/V/W`, `LS` mezi `G` a `GND`).
- [x] **Pull-up na sdílené telemetrii `/ESC_TLM_ALL`:** zjednodušeno na `1× 4.7k` (`R1`, `0603`) v `Dron_ESC.kicad_sch`.
- [x] **Zvětšit bootstrap kondenzátory `C_BS` (`12×`):** přepsáno z `220nF` na **`470nF`** (`0603`, `50 V X7R`).
- [x] **Zvětšit blokovací kondenzátory `VCC` u driverů (`C26, C44, C62, C80`):** přepsáno z `4.7uF` na **`10uF`** (`0805`, `25 V`).
- [x] **Opravit hromadně přepsané footprinty ve schématech:** 100 % srovnáno s `Dron_ESC.kicad_pcb`, `ERC = 0`.
- [x] **Označit `D3` (`SMF5V0A` na `/CURR_SENSE` v `ESC_Power.kicad_sch`) jako DNP** + potlačena pasta u všech 17 DNP SMD dílů.
- [x] Sjednotit matoucí reference motorových padů `ESC2` (`U8/V1/W1` → `MU2/MV2/MW2`).
- [x] Doplnit `C14` hodnotu **`1000uF 35V Low-ESR`** a sjednotit MOSFETy `Q1–Q24` na **`BSC028N06NS`** (`C148250`, nižší `Qg = 49 nC`).

### PCB (stav: HOTOVO ✅, `ERC = 0 / DRC = 0 / Unconnected = 0`)
- [x] **Umístit a doroutovat nové součástky z `F8`:** `12×` bootstrap diody (`D7–D18`), `24×` `G–S` pull-downy (`10k`), `R1` (`4.7k`) TLM pull-up.
- [x] **Posílit proudovou cestu a zemění (915 prokovů celkem):**
  - `60×` GND prokovů za vstupem (`J2`/`C14`/`D6`) + `1.5 mm` lokální thermal spokes + `Solid` na `In1–In4`.
  - `21×` POFV prokovů (`0.60/0.30 mm`) na každém ze 12 motorových padů (`MU1–MW4`), `6×` drain prokovů na `Q3/Q7/Q9/Q15/Q21` + `4×` na `Q19`.
  - `+BATT` zóna na `In3.Cu` (`733,7 mm²`), bočník `R4` Bourns **`CSS2H-3920R-L200FE`** (`0,20 mΩ`, `12 W`, `C4126121`) + `14`/`17` prokovů kolem `R4.1`/`R4.4`, `4×` GND prokov u `U3.2`.
  - `.kicad_dru` aktualizováno pro **6 vrstev / 1 oz** (u JLCPCB objednat vnitřní vrstvy **`1 oz`** + **Epoxy Filled & Capped** + zelenou masku).
- [x] **Silkscreen & finální kontrola:** `+`/`-` z obou stran u `J2`, `M1–M4` (`U/V/W`), `1` u `J1`, `v2.0`, `6×` asymetrické fiducialy `FID1–FID6`.
- [x] **Export `production/` & BOM (audit v4):** 6-vrstvé JLCPCB Gerbery, split `PTH/NPTH`, `Dron_ESC_JLCPCB.zip`, `Dron_ESC_CPL.csv` (`230` dílů), opravený `Dron_ESC_BOM.csv` (`38/39` skladem; zbývá zajistit **`STM32G071KBU6N` `C529351`** + v JLCPCB náhledu zkontrolovat rotace podle `HW/audit_v4/C_rotace_checklist.csv`).

---

## 2. `Dron` (Flight Controller)

- [ ] **Pull-down na `PB2 / BOOT1`:** doplnit **`10 kΩ`** z `PB2` na `GND` pro spolehlivý hardwarový DFU přes `JP1` (`BOOT0 = 1`, `BOOT1 = 0`).
- [ ] **Kompenzace `TPS54331D` (`U1`, 5 V výstup):** přepočítat v TI WEBENCH hodnoty `R3 / C6 / C7` pro 5 V výstup (datasheet pro 5 V uvádí `49,9 kΩ / 4,7 nF / 39 pF`) — jen úprava hodnot v BOMu/schématu.
- [ ] **Lokální blokování `W25Q128` (`U3`):** zvážit přidání `100 nF` blíže k pinům (aktuálně ~`8,5 mm`).
- [ ] **Aktualizovat `production/`:** znovu vyexportovat Gerbery, ZIP a `Dron_BOM.csv`.

---

## 3. `Dron_Controler` (RC Ovladač)

- [ ] **Sjednotit `C4 / C5`:** sladit hodnotu ve schématu a PCB na **`2,2 nF / 2 kV`** (dle BOMu).
- [ ] **Pájecí pasta na EP padu `U1` (`BQ24072RGT`):** doplnit okénko pasty (`50–70 %` plochy) do footprintu.
- [ ] **Blokovací `100 nF` u `U2` (`USBLC6-2SC6`, pin 5 `VBUS_DATA`):** zvážit doplnění dle datasheetu Fig. 17.
- [ ] **Silkscreen & úklid:** doplnit popisky `+`/`-` u `J3`, `DATA`/`CHG` u `J1`/`J2`, `ON`/`OFF` u `U3`; smazat starý lockfile `~Dron_Controler.kicad_pro.lck`; opravit `lib_symbol_mismatch` u `U4` (`TPS63021DSJR`).
- [ ] **Aktualizovat `production/`:** znovu vyexportovat Gerbery, BOM a `Dron_Controler_JLCPCB.zip`.

---

## 4. `Dron_GPS` (GNSS + Kompas)

- [ ] **Silkscreen:** doplnit značku pinu `1` / `+5V` u konektoru `J1`.
- [ ] **Volitelně:** `100 nF` blíže k `SAM-M10Q` a záložní kondenzátor/dioda na `V_BCKP` pro rychlejší warm-start fix.
- [ ] **Nákup součástek:** ověřit, že kupovaný kompas je skutečně **`QMC5883L`** (ne novější `QMC5883P`).

---

## 5. Společné & Firmware poznámky (pro `SW/` a první oživení)

- [ ] **ERC/DRC pravidla v `.kicad_pro`:** před finálním exportem dočasně zapnout ignorované kontroly (`pin_to_pin`, `multiple_net_names`, `unconnected_wire_endpoint`) a ověřit čisté `0` chyb.
- [ ] **AM32 firmware (`Dron_ESC`):**
  - Pinout `STM32G071KBU6N` odpovídá **`HARDWARE_GROUP_G0_G`** (nikoliv `G0_L` — stejně jako `IFLIGHT_BLITZ_N_G071`).
  - Nastavit `TARGET_VOLTAGE_DIVIDER 110`, vypnout `USE_LED_STRIP`, vypnout proudové ADC na ESC (`PA4` volný), vypnout „30ms Telemetry“ (polling z FC), konzervativní dead-time pro `BSC028N06LS3` (`Q_g = 132 nC`) a ověřit osciloskopem před zátěží.
- [x] **Betaflight firmware (`Dron`):**
  - Nastaveno v `SW/Betaflight/src/config/configs/HORNET_KM_F405/config.h` pro směr letu **FWD doleva (podle ESC)**: `M1 = PC6 (ESC2)`, `M2 = PC7 (ESC1)`, `M3 = PC9 (ESC4)`, `M4 = PC8 (ESC3)` a `GYRO_1_ALIGN CW180_DEG`.
  - Nastaveno `ibata_scale = 200` (bočník `R4` `0,20 mΩ` + `R5` `100k` = `20 mV/A`; po oživení zkalibrovat `ibata_offset`), `vbat_scale = 66` (4S dělič `56k/10k`), `BEEPER_INVERTED`.
- [ ] **První zapnutí:**
  - Kabely `FC J1 ↔ ESC J1` a `FC J2 ↔ GPS J1` **musí být přímé 1:1 (`Pin 1 → Pin 1`)** — před zapnutím propípat multimetrem a zapínat přes **smoke stopper**.
  - U `Dron_Controler` (`J3` JST-SH) před připojením LiPo ověřit polaritu baterie multimetrem.
  - Oba RF moduly `E28-2G4M12SX` mají jen IPEX konektor → **nikdy nezapínat bez připojené 2,4 GHz antény**.
