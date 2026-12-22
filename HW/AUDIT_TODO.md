# HORNET-KM v1.0 — Akční seznam oprav před objednáním (4S LiPo)

Sloučený výstup dvou nezávislých HW auditů (Helium + Claude Opus) — obsahuje **pouze položky, které opravujeme/vylepšujeme před výrobou** (provozní napájení projektu je **4S LiPo, max. 16,8 V**, montážní rozteč stacku **56 × 42 mm**, přepólování `XT60` řešeno mechanicky konektorem + výrazným `+`/`-` na silkscreenu).

---

## 1. `Dron_ESC` (6-vrstvá 4-in-1 ESC)

### Schéma (stav: téměř hotovo)
- [x] **Doplnit `12×` bootstrap diodu (`D_BS`) k budičům `FD6288Q` (`U5`, `U7`, `U10`, `U12`):** `D7–D18` (`BAT46W`, `SOD-323`) zapojeny v `ESC.kicad_sch` (`A → +10V_DRV`, `K → VB1/VB2/VB3`).
- [x] **Doplnit `24×` `G–S` pull-down rezistor (`10k`, `0603`) k MOSFETům:** `R83–R106` zapojeny v `ESC.kicad_sch` (`HS` mezi `G` a `MOTOR_U/V/W`, `LS` mezi `G` a `GND`).
- [x] **Pull-up na sdílené telemetrii `/ESC_TLM_ALL`:** zapojeno v `ESC.kicad_sch` jako `4× 18k` (`R107–R110`, paralelně `4,5 kΩ`, `0603`) — *případně lze zítra zjednodušit na `1× 4.7k` v `Dron_ESC.kicad_sch`*.
- [x] **Zvětšit bootstrap kondenzátory `C_BS` (`12×`):** přepsáno z `220nF` na **`470nF`** (`0603`, `25–50 V X7R` do BOMu).
- [x] **Zvětšit blokovací kondenzátory `VCC` u driverů (`C26, C44, C62, C80`):** přepsáno z `4.7uF` na **`10uF`** (`0805`, `25 V` do BOMu).
- [x] **Opravit hromadně přepsané footprinty ve schématech:** 100 % srovnáno s `Dron_ESC.kicad_pcb`, `ERC = 0`.
- [ ] **Označit `D3` (`SMF5V0A` na `/CURR_SENSE` v `ESC_Power.kicad_sch`) jako DNP** (neosazovat, aby svod nekazil `100 kΩ` výstup `INA139`; FC má vlastní `1 kΩ + BAT54S`).
- [ ] *(Volitelně)* Sjednotit matoucí reference motorových padů `ESC2` (`U8/V1/W1` → `MU2/MV2/MW2`).

### PCB (zítra ráno po `F8` Update PCB from Schematic)
- [ ] **Umístit a doroutovat nové součástky z `F8`:**
  - `12×` bootstrap dioda (`D7–D18`, `SOD-323`) — co nejblíž `FD6288Q` / `C_BS` (`VB1/2/3` ↔ `+10V_DRV`).
  - `24×` `G–S` pull-down (`R83–R106`, `10k 0603`) — u gate rezistorů / MOSFETů (`Q1–Q24`).
  - TLM pull-up (`R107–R110` `18k`, nebo `1× 4.7k`) — u `/ESC_TLM_ALL` + `+3V3_ESC`.
- [ ] **Posílit proudovou cestu a zemění (pro zátěžový test `30–35 A` / větev):**
  - Přidat **silové `GND` prokovy hned za vstupem** (`J2` / `C14` / `R3`).
  - Přidat **fázové prokovy (`≥ 25–30` na fázi)** mezi `B.Cu` (LS MOSFET Drain) a `F.Cu` (motorové pady) a k Drain/Source padům MOSFETů.
  - Doplnit **`+BATT` a `GND` měděné zóny** do volných ploch na **`In2.Cu`** a **`In3.Cu`**.
  - Aktualizovat `.kicad_dru` pro **6 vrstev** (u JLCPCB objednat vnitřní vrstvy minimálně **`1 oz`**).
  - Ověřit výkonovou zatížitelnost a MPN bočníku `R3` (`0,25 mΩ` BVR4026) + tepelný odvod jeho plošek.
- [ ] **Silkscreen & finální kontrola:**
  - Doplnit výrazné **`+` / `-`** z obou stran u `J2` (`XT60`) a označení **`M1–M4`** (`U/V/W`) u motorových padů.
  - Finální optimalizace popisků + `ERC / DRC / Parity = 0`.
  - Vygenerovat `production/` (6-vrstvé JLCPCB Gerbery, Excellon vrtačky, `Dron_ESC_JLCPCB.zip`, `Dron_ESC_BOM.csv`/`.xlsx`, 3D `.glb`/`.stl` a rendery).
- [ ] **Simulace / přetížení na `30–35 A`:** otestovat proudovou hustotu po doplnění prokovů a zón.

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
- [ ] **Betaflight firmware (`Dron`):**
  - `/DSH1` ↔ `/DSH2` na konektoru `J1` jsou prohozené → nastavit `resource MOTOR 1 C07`, `resource MOTOR 2 C06` (nebo přehodit na `ESC J1`).
  - Nastavit `ibata_scale = 250` (kalibrovat `ibata_offset`), `vbat_scale = 66` (4S dělič `56k/10k`), `BEEPER_INVERTED`, a `mag_align` pro `QMC5883L` na `B.Cu`.
- [ ] **První zapnutí:**
  - Kabely `FC J1 ↔ ESC J1` a `FC J2 ↔ GPS J1` **musí být přímé 1:1 (`Pin 1 → Pin 1`)** — před zapnutím propípat multimetrem a zapínat přes **smoke stopper**.
  - U `Dron_Controler` (`J3` JST-SH) před připojením LiPo ověřit polaritu baterie multimetrem.
  - Oba RF moduly `E28-2G4M12SX` mají jen IPEX konektor → **nikdy nezapínat bez připojené 2,4 GHz antény**.
