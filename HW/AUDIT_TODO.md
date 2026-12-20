# HORNET-KM v1.0 — Akční seznam oprav před objednáním (4S LiPo)

Sloučený výstup dvou nezávislých HW auditů (Helium + Claude Opus) z 20. 12. 2026 — obsahuje **pouze položky, které budeme opravovat, vylepšovat nebo ověřovat před výrobou** (provozní napájení projektu je **4S LiPo, max. 16,8 V**, montážní rozteč stacku **56 × 42 mm**).

---

## 1. `Dron_ESC` (6-vrstvá 4-in-1 ESC)

### Kritické (nutné pro funkčnost)
- [ ] **Doplnit `12×` bootstrap diodu (`D_BS`) k budičům `FD6288Q` (`U5`, `U7`, `U10`, `U12`):**
  - `FD6288Q` nemá interní bootstrap diody (ověřeno v `FD6288Q_Datasheet.pdf`, str. 4–5).
  - Zapojení (3× na každý `ESC` list v `ESC.kicad_sch`): anoda → **`+10V_DRV`**, katoda → **`VB1` (pin 20)**, **`VB2` (pin 17)**, **`VB3` (pin 14)**, co nejblíže driveru.
  - Typ: rychlá / Schottky dioda ≥ `40–60 V` v malém pouzdře `SOD-323` (např. `BAT46W`, `RB160M-60`, `1N4148WS`).

### Vylepšení pro spolehlivost a zátěžové testy (30–35 A / větev)
- [ ] **Pull-up na sdílené telemetrii `/ESC_TLM_ALL`:** přidat `1×` rezistor **`4,7 kΩ`** z `/ESC_TLM_ALL` na **`+3V3_ESC`** (všechny 4 `STM32G071` mají `PB6` jako open-drain, při 115 200 Bd interní pull-up nestačí).
- [ ] **Gate–Source pull-down rezistory (`24×`):** doplnit **`10 kΩ – 47 kΩ`** mezi `Gate` a `Source` u všech 24 MOSFETů `BSC028N06LS3` (dle datasheetu `FD6288Q` jako `R2` — zabrání pootevření FETů při připojení baterie před naběhnutím `+10V_DRV`).
- [ ] **Zvětšit bootstrap kondenzátory `C_BS` (`12×`, v BOMu):** změnit z `220 nF` na **`470 nF – 1 µF` (`25–50 V X7R`, `0603`)** kvůli velkému `Q_g = 132 nC` u `BSC028N06LS3` (stejný footprint, bez zásahu do layoutu).
- [ ] **Zvětšit blokovací kondenzátory `VCC` u driverů (`C26, C44, C62, C80`):** z `4,7 µF` na **`10 µF / 25 V` (`0805`)** dle datasheetu `FD6288Q`.
- [ ] **Ochrana `/CURR_SENSE` (`D3` = `SMF5V0A`):** označit **`D3` jako DNP** (neosazovat) — na `100 kΩ` výstupu `INA139` způsobuje svod TVS chybu měření proudu; ochranu ADC na FC zajišťuje `R18 = 1 kΩ` + `D7 = BAT54S`.
- [ ] **Posílit proudovou cestu fází a napájení (pro testy na 30–35 A):**
  - Přidat prokovy (`≥ 25–30` na fázový uzel) mezi `B.Cu` (LS MOSFET Drain) a `F.Cu` (motorové pady) a do blízkosti Drain/Source padů MOSFETů.
  - Doplnit silové `+BATT` a `GND` zóny do volných ploch na `In2.Cu` a `In3.Cu`.
  - Vygenerovat/aktualizovat `.kicad_dru` pro **6 vrstev** (a zvolenou tloušťku mědi; u JLCPCB objednat vnitřní vrstvy minimálně **`1 oz`**, příp. `2 oz` vnější s odpovídajícím DRC).
  - Ověřit výkonovou zatížitelnost a MPN bočníku `R3` (`0,25 mΩ` BVR4026) + tepelný odvod jeho plošek.
- [ ] **Silkscreen & reference:**
  - Doplnit **`+` / `-`** u napájecích padů `J2` a označení **`M1–M4`** (`U/V/W`) u motorových padů.
  - Sjednotit matoucí reference motorových padů `ESC2` (`U8/V1/W1` → např. `MU2/MV2/MW2`).
- [ ] **Finální export `production/`:** po všech opravách vygenerovat 6-vrstvé JLCPCB Gerbery, Excellon vrtačky, `Dron_ESC_JLCPCB.zip`, `Dron_ESC_BOM.csv`/`.xlsx`, 3D modely (`.glb`, `.stl`) a rendery.

---

## 2. `Dron` (Flight Controller)

- [ ] **Pull-down na `PB2 / BOOT1`:** doplnit **`10 kΩ`** z `PB2` na `GND` pro spolehlivý hardwarový vstup do DFU přes `JP1` (`BOOT0 = 1`, `BOOT1 = 0`).
- [ ] **Kompenzace `TPS54331D` (`U1`, 5 V výstup):** přepočítat v TI WEBENCH hodnoty `R3 / C6 / C7` pro 5 V výstup (stávající `29,4 kΩ / 1 nF / 47 pF` pochází z 3,3 V příkladu v datasheetu; datasheet pro 5 V uvádí `49,9 kΩ / 4,7 nF / 39 pF`) — jen úprava hodnot v BOMu/schématu.
- [ ] **Lokální blokování `W25Q128` (`U3`):** zvážit přidání `100 nF` blíže k pinům (aktuálně ~`8,5 mm`).
- [ ] **Aktualizovat `production/`:** znovu vyexportovat Gerbery, ZIP a `Dron_BOM.csv` (aktuální BOM je z 11. 12., PCB z 16. 12.).

---

## 3. `Dron_Controler` (RC Ovladač)

- [ ] **Sjednotit `C4 / C5`:** sladit hodnotu ve schématu a PCB na **`2,2 nF / 2 kV`** (dle BOMu; `47 nF / 2 kV` v `1206` fyzicky neexistuje).
- [ ] **Pájecí pasta na EP padu `U1` (`BQ24072RGT`):** doplnit okénko pasty (`50–70 %` plochy) do footprintu, aby se EP spolehlivě připájel při reflow.
- [ ] **Blokovací `100 nF` u `U2` (`USBLC6-2SC6`, pin 5 `VBUS_DATA`):** zvážit doplnění dle datasheetu Fig. 17.
- [ ] **Silkscreen & úklid:** doplnit popisky `+`/`-` u `J3`, `DATA`/`CHG` u `J1`/`J2`, `ON`/`OFF` u `U3`; smazat starý lockfile `~Dron_Controler.kicad_pro.lck`; opravit `lib_symbol_mismatch` u `U4` (`TPS63021DSJR`).
- [ ] **Aktualizovat `production/`:** znovu vyexportovat Gerbery, BOM a `Dron_Controler_JLCPCB.zip`.

---

## 4. `Dron_GPS` (GNSS + Kompas)

- [ ] **Silkscreen:** doplnit značku pinu `1` / `+5V` u konektoru `J1`.
- [ ] **Volitelně:** `100 nF` blíže k `SAM-M10Q` a záložní kondenzátor/dioda na `V_BCKP` pro rychlejší warm-start fix.
- [ ] **Nákup součástek:** ověřit, že kupovaný kompas je skutečně **`QMC5883L`** (ne novější `QMC5883P` s jinou mapou registrů).

---

## 5. Společné & Firmware poznámky (pro `SW/` a první oživení)

- [ ] **ERC/DRC pravidla v `.kicad_pro`:** před finálním exportem dočasně zapnout ignorované kontroly (`pin_to_pin`, `multiple_net_names`, `unconnected_wire_endpoint`) a ověřit čisté `0` chyb.
- [ ] **AM32 firmware (`Dron_ESC`):**
  - Zapojení pinů `STM32G071KBU6N` odpovídá **`HARDWARE_GROUP_G0_G`** (nikoliv `G0_L` — stejně jako `IFLIGHT_BLITZ_N_G071`).
  - Nastavit `TARGET_VOLTAGE_DIVIDER 110`, vypnout `USE_LED_STRIP`, vypnout proudové ADC na ESC (`PA4` je volný), vypnout „30ms Telemetry“ (používat polling z FC), nastavit konzervativní dead-time pro `BSC028N06LS3` (`Q_g = 132 nC`) a ověřit osciloskopem před zátěží.
- [ ] **Betaflight firmware (`Dron`):**
  - `/DSH1` a `/DSH2` jsou na konektoru `J1` záměrně prohozené → prohodit v Betaflightu (`resource MOTOR 1 C07`, `resource MOTOR 2 C06`), nebo opravit na `ESC J1`.
  - Nastavit `ibata_scale = 250` (kalibrovat `ibata_offset`), `vbat_scale = 66` (pro `56k/10k` dělič na 4S), `BEEPER_INVERTED`, a `mag_align` pro `QMC5883L` na `B.Cu`.
- [ ] **První zapnutí:**
  - Kabel `FC J1 ↔ ESC J1` a `FC J2 ↔ GPS J1` **musí být přímý 1:1 (`Pin 1 → Pin 1`)** — před zapnutím povinně propípat multimetrem a zapínat přes **smoke stopper**.
  - U `Dron_Controler` (`J3` JST-SH) před připojením LiPo ověřit polaritu konektoru baterie multimetrem.
  - Oba RF moduly `E28-2G4M12SX` mají jen IPEX konektor (nemají PCB anténu) → **nikdy nezapínat vysílač bez připojené 2,4 GHz antény**.
