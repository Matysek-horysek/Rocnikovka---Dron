# Předvýrobní hardwarový audit HORNET-KM v2 (4 desky + mezidesková rozhraní)

**Datum auditu:** 26. 12. 2026  
**Rozsah:** Kompletní nezávislý read-only v2 audit celého systému HORNET-KM — **`Dron_ESC`** (6L 4-in-1 ESC), **`Dron`** (4L Flight Controller), **`Dron_Controler`** (4L RC ovladač), **`Dron_GPS`** (4L GNSS + kompas) a jejich mezideskových rozhraní (`FC J1 ↔ ESC J1`, `FC J2 ↔ GPS J1`), včetně srovnání proti v1 auditu ([audit_hornet_km_v1.md](file:///C:/Users/matya/.gemini/antigravity/brain/24d4fd92-f7e5-4e6d-b79f-b56f68948506/audit_hornet_km_v1.md)) a živých výpočtů v **Saturn PCB Toolkit V8.48.0**.  
**Strukturované tabulky auditu (UTF-8):**
- [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/FINDINGS.csv) (`54` deduplikovaných nálezů P0–P3)
- [CHECKLIST.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/CHECKLIST.csv) (`29` kontrolních oblastí × `4` desky = `116` hodnocených položek)
- [CALCULATIONS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/CALCULATIONS.csv) (`41` ověřených výpočtů — `29` živých běhů Saturn V8.48 + analytické modely)

---

## 1. Verdikt, platnost a blokátory

> ### SYSTÉMOVÝ VERDIKT HORNET-KM v2: **NEVYRÁBĚT (NO-GO)**
> **Důvod:** Otevřeny **4× P0** a **9× P1** blokující nálezy — především nové chyby po úpravách PCB `Dron_ESC` (`3` nezapojené pady včetně `INA139` gain rezistoru `R5.1`, `6×` DRC clearance až `0,100 mm`, nedodělané silové prokovy/zóny, `222` tenkých `0,15 mm` stop proti `2 oz` limitu, chybějící `+/-` silkscreen a `production/`), dále neaktuální export + neshoda `C4/C5` na `Dron_Controler` (`CTRL-01`) a prohozené `/DSH1↔/DSH2` na `FC J1 ↔ ESC J1` (`XBD-01`).
>
> **Bezpečnostní upozornění:** Systém používá **4S LiPo (`16,8 V` max, `100–120 A` špičkově)** a **1S LiPo (`4,2 V`)** — jde o vysokoenergetické lithiové systémy. AI hardwarové review nenahrazuje odborné schválení člověkem ani laboratorní testy (osciloskop, termokamera, měření EMC) a nevydává bezpodmínečné GO.

### 1.1 Verdikt podle jednotlivých desek

| Deska / Rozhraní | Stav podkladů | Verdikt v2 | P0 | P1 | P2 | P3 | Hlavní blokátory / podmínky |
|---|---|---|---:|---:|---:|---:|---|
| **`Dron_ESC` (6L 4-in-1 ESC)** | `SCH + PCB` *(chybí `production/`)* | **NEVYRÁBĚT (NO-GO)** | **4** | **7** | 7 | 3 | `ESC-01..04` (P0: odpojené `R5.1`, `R1.1`, `R19.2`, `6×` clearance až `0,100 mm`); `ESC-05..11` (P1: `222× 0,15 mm` stopy vs `2 oz`, `8–10` fázových via & `0` Drain via, vstupní GND/TVS/`R4` via, `TP1↔R22`/`R94`, chybějící `+/-` & `M1–M4`, chybějící `production/` + DNP + `R4` MPN, chybí `+BATT` na `In2/In3`). |
| **`Dron_Controler` (4L RC ovladač)** | `COMPLETE` *(export neaktuální)* | **NEVYRÁBĚT (NO-GO)** | 0 | **1** | 5 | 6 | **Blokátor `CTRL-01` (P1):** schéma (`05/12 16:25`) je novější než PCB (`16:17`) i ZIP (`16:21`), a `C4/C5` jsou ve SCH/PCB `47nF 2kV` vs `2.2nF 2kV` v BOM. Po vyřešení přechází na **PODMÍNĚNĚ PŘIPRAVENO**. |
| **`Dron` (4L Flight Controller)** | `COMPLETE` | **PODMÍNĚNĚ PŘIPRAVENO** *(samostatně)* | 0 | 0 | 7 | 5 | Samostatně bez P0/P1. **Podmínky:** vyřešit `XBD-01` (`/DSH1↔/DSH2` na `ESC J1` nebo v Betaflightu), pro `90 Ω` USB zvolit při objednávce stackup **`JLC04161H-3313`** (`FC-06`), použít sloupky ≥ `12–15 mm` (`FC-07`), externí anténu `U7` s range checkem (`FC-02`) a slídit `PB2/BOOT1` při DFU (`FC-01`). |
| **`Dron_GPS` (4L GNSS + Kompas)** | `COMPLETE` | **PODMÍNĚNĚ PŘIPRAVENO** | 0 | 0 | 3 | 4 | Bez P0/P1. **Podmínky:** objednat jako jednotlivé frézované kusy kvůli 6 SMD `< 1 mm` od okraje (`GPS-03`), suché skladování a reflow pro `MSL 3` `QMC5883L` + `mag_align` kalibrace (`GPS-02`), ověřit nákup pravého `QMC5883L` ne `QMC5883P` (`GPS-07`), akceptovat `30×30 mm` ground plane a absenci montážních děr (`GPS-01`). |
| **Mezidesková rozhraní (`FC↔ESC`, `FC↔GPS`)** | `COMPLETE` | **NEVYRÁBĚT / PODMÍNĚNĚ** | 0 | **1** | 1 | 0 | **Blokátor `XBD-01` (P1):** prohozené `/DSH1↔/DSH2` na `FC J1` vs `ESC J1` (Pin 3/4). `FC J2 ↔ GPS J1` je **100 % PASS**. Povinně přímý kabel `1→1` (`XBD-02`). |
| **HORNET-KM CELKEM (deduplikováno)** | — | **NEVYRÁBĚT (NO-GO)** | **4** | **9** | **23** | **18** | **Celkem `54` nálezů** (`13` blokátorů P0+P1). |

### 1.2 Delta porovnání v1 → v2 (pokrok a regrese od [audit_hornet_km_v1.md](file:///C:/Users/matya/.gemini/antigravity/brain/24d4fd92-f7e5-4e6d-b79f-b56f68948506/audit_hornet_km_v1.md))

> **Upozornění na přeanotování referencí v `Dron_ESC` (v1 → v2):** Po přidání `R1` (`4,7 kΩ` TLM pull-up), `12×` bootstrap diod a `24×` `10 kΩ` pull-downů se na `Dron_ESC` posunuly některé reference oproti v1: bočník `R3` → **`R4`**, `INA139` gain rezistor `R4` → **`R5`**, TVS `SMCJ18A` `D5` → **`D6`**, `3V3` LED `D6` → **`D5`**, a `24× 10 kΩ` pull-downy (`AUDIT_TODO` `R83–R106`) → `R14..R95`. V celém tomto reportu se používají aktuální **v2 reference**.

| Oblast / Položka z v1 & `AUDIT_TODO.md` | Deska | Stav v1 → v2 | Ověřený stav v v2 |
|---|---|---|---|
| **12× bootstrap diod (`D_BS`) u `FD6288Q`** | `Dron_ESC` | v1 P0 → **SCH PASS / PCB FAIL** | `D7–D18` (`BAT46W`, `SOD-323`) zapojeny se 100 % správnou polaritou (`A=+10V_DRV`, `K=VB1..3`), ale na PCB vznikly **5× DRC clearance chyby** u `D15`/`D18` (`0,100–0,196 mm`, `ESC-04`) a `D13`/`D14` mají suboptimální routing (`ESC-13`). |
| **`12× C_BS` (`220 → 470 nF`) & `4× C_VCC` (`4,7 → 10 µF`)** | `Dron_ESC` | v1 P2 → **PASS** *(chybí V-rating v BOM)* | Všech `12× C_BS = 470 nF` (rezerva `+4,22 V` nad UVLO i při `-50 %` DC bias) a `4× C_VCC = 10 µF`. Nutno doplnit napěťovou třídu `≥ 25–50 V X7R` do BOM (`ESC-10`). |
| **`24× 10 kΩ` G–S pull-downy (`Q1–Q24`)** | `Dron_ESC` | v1 P2 → **SCH PASS / PCB FAIL (P0)** | Schéma 100 % PASS, ale na PCB zůstal **`R19.2` odpojen od `GND`** (`ESC-03`), `R67.2` clearance `0,198 mm` (`ESC-04`), `R22` kolize s `TP1` a `R94` těsně u `MW4`/`H4` (`ESC-08`). |
| **Pull-up `/ESC_TLM_ALL` (`R1 = 4k7`)** | `Dron_ESC` | v1 P2 → **FAIL (P0 regrese)** | Zjednodušeno na `1× R1 = 4k7`, ale **`R1.1` (`+3V3_ESC`) není připojen** (`dangling via` `1,11 mm` vedle, `ESC-02`). |
| **`R5.1` (`INA139` `100 kΩ` gain) na `GND`** | `Dron_ESC` | v1 OK → **FAIL (P0 nová regrese!)** | Při úpravách v2 se odpojil `R5.1` od `GND` → `/CURR_SENSE` saturuje a nefunguje (`ESC-01`). |
| **`D3` (`SMF5V0A`) označit DNP + motor pady `MU1..MW4`** | `Dron_ESC` | v1 P2 → **ČÁSTEČNĚ / PASS** | Motor pady sjednoceny na `MU1..MW4` (**PASS**). `D3` má `DNP=True`, ale `ExcludeFromBOM=False` (`ESC-10`). |
| **Fázové prokovy, Drain via, vstupní GND via, `+BATT` na `In2/In3`, `.kicad_dru`, silkscreen, `production/`** | `Dron_ESC` | v1 P1/P2 → **STÁLE OTEVŘENO (P1)** | `In2.Cu`/`In3.Cu` dostaly `GND` zóny, ale stále chybí `+BATT` na `In2/In3` (`ESC-11`), fázových via je jen `8–10` (`ESC-06`), `0` GND via do `15 mm` od `J2.2` a `3 mm` od `D6.2` (`ESC-07`), `.kicad_dru` stále `4L-1oz` (`ESC-05`), chybí `+/-` & `M1–M4` + `154` silk kolizí (`ESC-09`), `production/` chybí (`ESC-10`). |
| **Kompenzace `TPS54331D` 5 V FC & 10 V ESC & `TPS63021` 3,3 V** | `Dron`, `Dron_ESC`, `Controler` | v1 TODO → **UZAVŘENO (PASS)** | Ověřeno stabilní v TISpice (`21–22/12/2026`): `4,96 V @ 2,25 A` (FC), `10,0 V` (ESC), `3,3 V @ 1,65 A` (Ovladač). |
| **Prohozené `/DSH1 ↔ /DSH2` na `FC J1 ↔ ESC J1`** | `Dron` ↔ `Dron_ESC` | v1 P1 → **STÁLE OTEVŘENO (P1)** | Nepřehozeno (`XBD-01`). |
| **`C4/C5` neshoda (`47nF` vs `2.2nF`) & zastaralý ZIP** | `Dron_Controler` | v1 P1 → **STÁLE OTEVŘENO (P1)** | Žádné změny na `Dron_Controler` od v1 (`CTRL-01`). |
| **Korekce z v2 hluboké kontroly (opravy nepřesností `AUDIT_TODO.md`)** | `Dron`, `Controler`, `ESC` | **NOVÉ ZJIŠTĚNÍ v2** | 1) Na `Dron` je `C28` **`1,65 mm`** od `U3.8` (ne `8,5 mm`), problém je GND via `4,91 mm` (`FC-05`). 2) Na `Dron_Controler` pasta pod `U1` EP **nechybí** (`74,4 %`, 4 okna), ale leží přes `4` otevřené via (`CTRL-03`). 3) Na `Dron_ESC` není `0,25 mΩ` standardní katalogová hodnota řady `BVR 4026` (`ESC-10`). 4) `Dron` USB na `JLC04161H-3313` vyhovuje (`95,8 Ω`), ale na výchozím `7628` selhává (`123 Ω`, `FC-06`). |

---

## 2. Vstupy, chybějící podklady, verze a Power Tree

### 2.1 Inventura vstupů, verzí a revizí (vše read-only; žádné originály neměněny)

- **EDA verze:** **KiCad `10.0.1`** (`kicad-cli 10.0.1`, Python `3.11.5` s `pcbnew`).
- **Potvrzené projektové parametry:** napájení **4S LiPo (`12,0–16,8 V`, nom. `14,8 V`)**, montážní stack **`56,0 × 42,0 mm` (M3)**, přepólování `XT60` řešeno mechanicky konektorem + výrazným silkscreenem `+/-`, testovací cíl ESC **`30–35 A` / motor** (`100–120 A` špičkově celá sběrnice), výrobce **JLCPCB**.

| Deska | Vrstvy & rozměr | `.kicad_sch` mtime | `.kicad_pcb` mtime | `production/` (Gerbery/ZIP) | `BOM.csv` mtime | Chybějící podklady / stav |
|---|---|---|---|---|---|---|
| **`Dron_ESC`** | 6L, `103,05×50,05 mm` (`4300,9 mm²`) | `23. 12. 2026 15:57` | `26. 12. 2026 20:52` | **CHYBÍ** | **CHYBÍ** (`0/288` MPN) | Chybí `production/` (Gerbery, vrtačky, BOM, CPL), MPN & V-rating kondenzátorů, ověření MPN `R4` (`0,25 mΩ`), `6L-2oz` `.kicad_dru`. |
| **`Dron` (FC)** | 4L, `65,05×50,05 mm` | `16. 12. 2026 15:50` | `16. 12. 2026 15:52` | `16. 12. 2026 16:01` (**OK**) | `13. 12. 2026 17:36` *(obsah 100 % OK)* | Kompletní (`SCH+PCB+EXPORT`). Starší mtime BOMu (`FC-09`), MPN jen v CSV (ne v SCH). |
| **`Dron_Controler`** | 4L, `131,05×66,05 mm` | **`05. 12. 2026 16:25`** | `05. 12. 2026 16:17` | `05. 12. 2026 16:21` (**ZASTARALÉ!**) | `05. 12. 2026 16:21` *(neshoda `C4/C5`)* | Nutné sjednocení `C4/C5`, `F8` a přegenerování `production/` (`CTRL-01`). |
| **`Dron_GPS`** | 4L, `30,05×30,05 mm` | `09. 12. 2026 19:09` | `09. 12. 2026 20:12` | `09. 12. 2026 20:12` (**OK**) | `09. 12. 2026 20:13` (**OK**) | Kompletní (`SCH+PCB+EXPORT`). Ověřit při nákupu pravý `QMC5883L` (`GPS-07`). |

### 2.2 Systémový Power Tree (4S LiPo + 1S LiPo + USB)

| Deska | Větev | Zdroj / regulátor | `V_in` (min/nom/max) | `V_out` | Proud (klid / trvalý / špička) | Ochrany, sekvence a rezerva |
|---|---|---|---:|---:|---|---|
| `Dron_ESC` | `+BATT_IN` → `+BATT` | `J2` (XT60) → bočník `R4` (`0,25 mΩ`) | `12,0 / 14,8 / 16,8 V` | `V_in − 30 mV @ 120 A` | `50 mA / 60–100 A / 120–140 A` | `D6` `SMCJ18A` (`V_RWM=18 V`, `V_C=29,2 V`, bez blízké GND via `ESC-07`), `C14` `1000 µF`, `24× 10 µF/50 V`, `D1` `SMF18A`. Mechanická RPP (chybí `+/-` silk `ESC-09`). |
| `Dron_ESC` | `+10V_DRV` | `U2` `TPS54331D` (buck 570 kHz) | `12,0–16,8 V` (UVLO `7,01/6,02 V`) | `10,000 V` (`115k/10k`) | `15 mA / 80 mA / 0,5 A` | `I_max = 3 A` (`> 5×`), `V_max = 28 V` (`30 V` abs). TISpice stabilní. |
| `Dron_ESC` | `+3V3_ESC` | `U3` `NCP718xSN330` (TSOT-23-5 LDO) | `10,0 V` (`V_max=24 V`) | `3,30 V ± 2 %` | `25 mA / 35–45 mA / 80 mA` | **Tepelně těsné:** `P_D = 0,24–0,30 W` (`0,35 W` wc), `T_J ≈ 115–131 °C @ T_A=60 °C` (`ESC-15`). |
| `Dron_ESC` | `VB1..3` (`12×`) | Bootstrap `D7–D18` (`BAT46W`) + `470 nF` | `+10V_DRV − 0,45 V` | `VS + ~9,3 V` (až `26,1 V`) | `Q_g = 132/175 nC @ 24–48 kHz` | `V_BS_min_wc = 8,72 V` → rezerva **`+4,22 V`** nad UVLO (`4,5 V` max) (**PASS**). |
| `Dron` (FC) | `+5V` / `+5V_SYS` | `U1` `TPS54331D` (buck) OR `J4` USB (`D2/D3` `B340A`) | `12,0–16,8 V` nebo `5,0 V` USB | `4,963 V` (`+5V`) / `~4,65 V` (`+5V_SYS`) | `~150 mA / 350 mA / 0,8 A` | `D4` `SMF18A`, UVLO `7,01/6,02 V`, TISpice stabilní `4,96 V @ 2,25 A`. `TP9` jen z `+5V`. |
| `Dron` (FC) | `+3V3` | `IC1` `RT9080-33GJ5` (`600 mA` LDO) | `~4,65 V` (`+5V_SYS`) | `3,30 V` | `~100 mA / 150 mA / 260 mA` | `P_D ≈ 0,35 W` špičkově (`T_J ≈ 76 °C`, rezerva `49 °C` — **PASS**). |
| `Dron_GPS` | `+3V3_GPS` | `IC1` `RT9080-33GJ5` z `J1.1` (`+5V_SYS`) | `~4,65–5,0 V` (`D1` `SMF5V0A`) | `3,30 V` | `~20 mA / 30 mA / 40 mA` | `P_D ≈ 0,05 W` (**PASS**). |
| `Dron_Controler` | `OUT` → `V_BAT` → `+3V3`/`+3V3A` | `J2` USB-C (`D2` `SMF5V0A`) → `U1` `BQ24072RGT` ↔ `J3` 1S LiPo → `U3` (`0,3 A`) → `U4` `TPS63021DSJR` | `3,0–4,2 V` (LiPo) / `5,0 V` USB | `3,30 V` | `~40 mA / 90 mA / 180 mA` | `I_IN_MAX ≈ 470 mA`, `I_CHG ≈ 330 mA`. `U4` TISpice stabilní `3,3 V @ 1,65 A`. `U3` (`0,3 A`) s menší rezervou (`CTRL-05`), `J3` bez RPP (`CTRL-04`). |

---

## 3. Počty nálezů (P0–P3) a stavů kontrol (PASS / FAIL / NEOVĚŘENO)

*(Žádné vymyšlené procentuální skóre — pouze přesné ověřené počty shodné s [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/FINDINGS.csv) a [CHECKLIST.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/CHECKLIST.csv).)*

### 3.1 Počty nálezů podle závažnosti

| Deska / Oblast | P0 (kritická) | P1 (vysoká) | P2 (střední) | P3 (nízká) | Celkem nálezů |
|---|---:|---:|---:|---:|---:|
| **`Dron_ESC`** | **4** | **7** | 7 | 3 | **21** |
| **`Dron` (FC)** | 0 | 0 | 7 | 5 | **12** |
| **`Dron_Controler`** | 0 | **1** | 5 | 6 | **12** |
| **`Dron_GPS`** | 0 | 0 | 3 | 4 | **7** |
| **Mezidesková (`XBD`)** | 0 | **1** | 1 | 0 | **2** |
| **CELKEM (deduplikováno)** | **4** | **9** | **23** | **18** | **54** |

### 3.2 Počty stavů kontrolního seznamu (`CHECKLIST.csv`, 29 oblastí × 4 desky)

| Deska | PASS | FAIL | NEOVĚŘENO | NERELEVANTNÍ | Celkem |
|---|---:|---:|---:|---:|---:|
| **`Dron_ESC`** | 6 | **17** | 4 | 2 | 29 |
| **`Dron` (FC)** | 17 | 9 | 2 | 1 | 29 |
| **`Dron_Controler`** | 10 | **15** | 2 | 2 | 29 |
| **`Dron_GPS`** | 18 | 6 | 2 | 3 | 29 |
| **CELKEM** | **51** | **47** | **10** | **8** | **116** |

### 3.3 Přehled surových výstupů ERC / DRC / EMC (ověřeno přímo v JSON souborech)

| Kontrola | `Dron_ESC` | `Dron` (FC) | `Dron_Controler` | `Dron_GPS` |
|---|---|---|---|---|
| **ERC standard** | `0` *(9 pravidel ignore)* | `0` *(9 pravidel ignore)* | **`2`** (`U4 lib_symbol_mismatch` + 1 excl.) | `0` *(9 pravidel ignore)* |
| **ERC strict (vše zapnuto)** | `0` err / `30` warn | `0` err / `18` warn | `0` err / `3` warn | `0` err / `8` warn |
| **DRC standard + parity** | **`7` err + `3` uncon + `165` warn + `1` parity** | `0` | `0` | `0` |
| **DRC strict + parity** | viz výše | `0` err / `22` warn + `2` parity | `0` err / `3` warn + `1` parity | `0` err / `8` warn + `1` parity |
| **`kicad-happy` EMC (před filtrací FP)** | `2` err / `40` warn / `24` info | `8` err / `29` warn / `11` info | `10` err / `29` warn / `10` info | `0` err / `6` warn / `4` info |
| **`kicad-happy` Gerbers** | **NEOVĚŘENO (`production/` chybí)** | **COMPLETE & ALIGNED** (`GR-004` = FP) | **ALIGNED, ale ZASTARALÉ (`CTRL-01`)** | **COMPLETE & ALIGNED** (`GR-004` = FP) |

---

## 4. Kompletní tabulka nálezů (P0–P3)

*Plné texty všech 10 polí dle `pcb-expert` §6 jsou strojově uloženy v [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/FINDINGS.csv). Níže je přehledná verze všech `54` deduplikovaných nálezů.*

### 4.1 Blokující nálezy — P0 (`4×`) a P1 (`9×`)

| ID | Záv. | Deska | Typ | Místo (RefDes / Pin / Net / Vrstva / Pozice) | Problém a důkaz | Konkrétní oprava & ověření |
|---|---|---|---|---|---|---|
| **ESC-01** | **P0** | `Dron_ESC` | Potvrzeno | `R5.1` (`GND`), `B.Cu`, `ESC_Power`, `(191.50, 59.29)` | `100 kΩ` gain rezistor `INA139` (`U1`) je fyzicky odpojen od `GND` (`drc.json` `unconnected #2`, `PS-002`). `/CURR_SENSE` saturuje k `~8,8 V` → měření proudu nefunkční. | Doplnit `GND` via u `R5.1` a propojit `0,25 mm` stopou k `In1.Cu`. Ověřit `DRC unconnected = 0`. |
| **ESC-02** | **P0** | `Dron_ESC` | Potvrzeno | `R1.1` (`+3V3_ESC`), `F.Cu`, `(171.71, 43.80)` | Nový `4,7 kΩ` pull-up `/ESC_TLM_ALL` je odpojen od `+3V3_ESC` (`drc.json` `unconnected #3` + `via_dangling` na `171.60, 42.70`). | Propojit `R1.1` na `F.Cu` (`0,20–0,25 mm`) ke stávající via `1,11 mm` vedle. Ověřit `unconnected = 0`, `via_dangling = 0`. |
| **ESC-03** | **P0** | `Dron_ESC` | Potvrzeno | `R19.2` (`GND`), `B.Cu`, `ESC1`, `(149.93, 49.20)` | `10 kΩ` G–S pull-down pro `Q4` (LS fáze V) je fyzicky odpojen od `GND` (`drc.json` `unconnected #1`, `PS-002`). | Přidat `GND` via u `R19.2` a propojit na `B.Cu` do `In1.Cu`. Ověřit `DRC unconnected = 0`. |
| **ESC-04** | **P0** | `Dron_ESC` | Potvrzeno | `B.Cu`: `Net-(D15-K)`↔`U10.13` (`0,1000`/`0,1306 mm`), `Net-(D18-K)`↔`C83.2` (`2× 0,1700 mm`), `D15.2`↔`MOTOR_U` (`0,1960 mm`), `Net-(Q14-G)`↔`R67.2` (`0,1980 mm`) | `6×` DRC `clearance` chyba pod `0,200 mm` (`drc.json`). `0,100 mm` je pod limitem JLCPCB `2 oz` (`0,165 mm`) → riziko zkratu `VB3 (~26 V)` na `GATE_UH`. | Přetrasovat uvedené segmenty na `B.Cu` na mezeru `≥ 0,20–0,22 mm`. Ověřit DRC proti `6L-2oz` `.kicad_dru`. |
| **XBD-01** | **P1** | `FC ↔ ESC` | Potvrzeno | `Dron:J1` Pin 3/4 (`/DSH1`/`/DSH2`) ↔ `Dron_ESC:J1` Pin 3/4 (`/DSH2`/`/DSH1`) | Prohozené motory M1 a M2 mezi FC a ESC (`netlist.xml` vs `sch.json`). Bez opravy dron při vzletu okamžitě provede flip. | **Preferovaně:** prohodit Pin 3/4 na `Dron_ESC J1` (deska se stejně upravuje). **Alternativně:** závazný Betaflight remap `resource MOTOR 1 C07`, `resource MOTOR 2 C06`. |
| **CTRL-01** | **P1** | `Controler` | Potvrzeno | `C4` `(176.56, 93.40)`, `C5` `(132.84, 93.50)`; `production/` | Schéma (`05/12 16:25`) je novější než PCB (`16:17`) i ZIP (`16:21`); ve SCH/PCB je `C4/C5 = 47nF 2kV` (neexistující `1206 X7R`), v BOM `2.2nF 2kV` (`1206GC222KAT1A`). | Přepsat `C4/C5` ve SCH na `2.2nF 2kV`, spustit `F8`, ověřit `ERC/DRC/Parity = 0` a přegenerovat `production/` (Gerbery, ZIP, BOM). |
| **ESC-05** | **P1** | `Dron_ESC` | Potvrzeno | `F.Cu` (`100` seg.), `B.Cu` (`122` seg.); `.kicad_dru`; `.kicad_pcb` stackup | `222` stop šířky `0,15 mm` na vnějších vrstvách pod limitem JLCPCB `2 oz` (`0,165 mm` min / `0,20 mm` bezp.); `.kicad_dru` je stále `4L-1oz` a stackup `1 oz`. | Rozšířit na `≥ 0,20 mm` (nebo QFN fan-out převést do `In2/In3` `1 oz`), nasadit `6L-2oz` `.kicad_dru` a opravit stackup (`70/35 µm`). |
| **ESC-06** | **P1** | `Dron_ESC` | Potvrzeno | `12×` `/ESC1..4/MOTOR_U,V,W`; `24×` MOSFET `Q1–Q24` Drain/Source | Jen `8–10` fázových via (`0,60/0,30 mm`, Saturn V8.48: `11,3–14,1 A` derated vs `30–35 A` / `28,6 A` RMS cíl — **FAIL**) a `0` Drain via na všech `24` FETech (`Q24` Source bez GND via ≤ `2,5 mm`). | Doplnit `≥ 25–30×` (`0,60/0,30`) nebo `≥ 20–25×` (`0,80/0,40`) via na fázi + Drain/Source via u `Q1–Q24` (u 6L JLCPCB POFV via-in-pad). |
| **ESC-07** | **P1** | `Dron_ESC` | Potvrzeno | `J2.2` (`GND`), `C14.2`, `D6.2` (`SMCJ18A`); `+BATT_IN` u `R4.1` (`15` via), `+BATT` u `R4.4` (`33` via ≤ `10 mm`) | `0` GND via ≤ `15 mm` od `J2.2` (`24,98 mm`), `0` ≤ `5 mm` od `C14.2`, `0` ≤ `3 mm` od TVS `D6.2` (`18,00 mm`), `J2.2`/`C14.2` jen `4× 0,50 mm` thermal spokes (`~490 A/mm² @ 120 A`); úzká hrdla u `R4` (Saturn V8.48: `21,2 A` vs `50–60 A` a `46,6 A` vs `100–120 A`). | `J2.2`/`C14.2` na `Solid` na `In1–In3`, doplnit `15–25` GND via u vstupu + `≥ 4–6` GND via ≤ `2 mm` od `D6.2`; navýšit via pole u `R4.1` (`≥ 35–40`) a `R4.4` (`≥ 65–75`). |
| **ESC-08** | **P1** | `Dron_ESC` | Potvrzeno | `TP1` ↔ `R22` (`F.Cu`); `R94` ↔ `MW4` (`0,80 mm`) a `H4` (`4,57 mm`) | DRC `courtyards_overlap` (`TP1`↔`R22`); `R94` ohrožen M3 podložkou u `H4` a pájením motorového kabelu na `MW4`. | Odsunout `TP1` ≥ `1,0 mm` od `R22`; přesunout `R94` na ≥ `1,5–2,0 mm` od `MW4` a ≥ `5,5 mm` od středu `H4`. |
| **ESC-09** | **P1** | `Dron_ESC` | Potvrzeno | `F.SilkS` / `B.SilkS` (`J2`, `MU1..MW4`, `J1`, `154` DRC silk varování) | Chybí `+`/`-` u `J2` (`XT60`) z obou stran (kritické, protože RPP je mechanická!), chybí `M1–M4`/`U,V,W` a `Pin 1` u `J1`, starý text `v1.0`, `89× silk_over_copper` + `65× silk_overlap`. | Doplnit výrazné `+`/`-` z obou stran `J2` (`≥ 2 mm`), `M1–M4`, `Pin 1` u `J1`, `v2.0` a vyčistit všech `154` kolizí silkscreenu. |
| **ESC-10** | **P1** | `Dron_ESC` | Potvrzeno | `production/` (chybí); `288` dílů; `D3` + `16× 1 nF` DNP; `R4` (`0,25 mΩ` `BVR4026`) | Chybí `production/`, `0/288` MPN, `D3` a `16× 1 nF` mají `DNP=True` ale `ExcludeFromBOM=False` (`exclude_dnp: false`), a `0,25 mΩ` není katalogová hodnota `BVR 4026` (`0,20`/`0,30 mΩ`). | Doplnit MPN + V-rating kondenzátorů, nastavit `ExcludeFromBOM/Pos` + `exclude_dnp: true`, ověřit dostupné MPN `R4` (příp. přepočítat `R5`/`ibata_scale`), vyexportovat `production/`. |
| **ESC-11** | **P1** | `Dron_ESC` | Potvrzeno | `In4.Cu` (`+BATT_IN2`), `In2.Cu`/`In3.Cu` (jen `GND`), `F.Cu` `+BATT_ESC3` (`0,42 mm²`) | Chybí paralelní `+BATT` zóny na `In2/In3` — při JLCPCB `0,5 oz` vnitřní mědi ztratí `In4.Cu` `24,6–36,7 W @ 100–120 A` (Saturn V8.48 **FAIL**). Navíc `isolated_copper` ostrůvek `+BATT_ESC3`. | Objednat ≥ `2 oz` vnější / `1 oz` vnitřní měď, doplnit paralelní `+BATT` zóny na `In2/In3` a odstranit ostrůvek `+BATT_ESC3`. |

### 4.2 Střední rizika — P2 (`23×`) a nízké nálezy — P3 (`18×`)

| ID | Záv. | Deska | Stručný popis problému a doporučeného opatření *(detaily v [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/FINDINGS.csv))* |
|---|---|---|---|
| **XBD-02** | P2 | `FC↔ESC/GPS` | Riziko záměny přímého (`1→1`) vs zrcadleného (`1→8`) JST-GH kabelu (`+16,8 V` do `/ESC_TLM_ALL` → zničení 5 MCU). Povinně propípat kabel `1–1` + značka `Pin 1` + smoke stopper. |
| **ESC-12** | P2 | `Dron_ESC` | Potvrzený EMC `GP-001` [error] na `/ESC3/GATE_VL` (`52,2 %` GND) a `/ESC1/GATE_WL` (`27,6 %` GND) + `10×` signální `RP-001` bez GND stitching via ≤ `1 mm`. Doplnit via / přeroutovat nad `In1/In2`. |
| **ESC-13** | P2 | `Dron_ESC` | `D13` na opačné straně (`F.Cu` vs `U10/C63` na `B.Cu`); `D14` dlouhá `12,65 mm` přes `2` via v `In3.Cu`; delší `10 kΩ` odbočky (`R18/42/66/90`). Přesunout `D13` na `B.Cu`, přiblížit `D14`. |
| **ESC-14** | P2 | `Dron_ESC` | Plocha `PH` uzlu `U2` (`Zone 'L1'`) je `56,6 mm²` (`> 25 mm²`); `C1/C2` jsou `7,56 / 4,87 mm` od `U2.2`. Zmenšit `Zone 'L1'` `< 25 mm²`, přisunout `C2/C3` k `U2.2`/`U2.7`. |
| **ESC-15** | P2 | `Dron_ESC` | Málo EP via (`U10`/`U4`/`U9` jen `1` via); tepelně těsný `U3` (`NCP718`, `T_J ≈ 115–131 °C @ T_A=60 °C`, `Pin 4 NC` bez GND); `5` SMD `< 1 mm` od okraje (`U3, C85, R105, C9, C7`). |
| **ESC-16** | P2 | `Dron_ESC` | `BSC028N06LS3` (`Q_g = 132/175 nC`, `R_G = 10 Ω`, `t_dischg ≈ 350–660 ns`) pomalejší než HW dead-time `FD6288Q` (`100–200 ns`). Povinný AM32 SW dead-time ≥ `500 ns` + osciloskop před zátěží. |
| **ESC-17** | P2 | `Dron_ESC` | `STM32G071KBU6N` (`AM32 HARDWARE_GROUP_G0_G` + `N_VARIANT`): povinně ověřit `PA11_RMP`/`PA12_RMP` (piny 22/23) a `UCPD1_STROBE` (`PA8`/`PB15`) ve FW. |
| **ESC-18** | P2 | `Dron_ESC` | `9` ERC pravidel v `.kicad_pro` na `ignore`; navíc `INA139` má při `0,25 mΩ` chybu `V_OS` až `±6,0 A` max a ochranu FC `PA0` drží `R6+R18=2k + BAT54S` (`~3,65 V`, na hraně `3,6 V`). |
| **FC-01** | P2 | `Dron` | `PB2 / BOOT1` (`U2.28`) je plovoucí bez `10 kΩ` pull-downu — riziko při USB DFU přes `JP1` (běžný boot a SWD `J3` fungují). |
| **FC-02** | P2 | `Dron` | `U7` (`E28-2G4M12SX` `2,4 GHz`) leží nad vstupem bucku `TPS54331D` a `/DSH1..4` (`L1` `7,36 mm`, `PH` `3,44 mm`). Použít externí anténu mimo desku a range check za chodu motorů. |
| **FC-03** | P2 | `Dron` | `U4` (`USBLC6-2SC6`): jen `1` GND via `2,42 mm` od `U4.2` (`ES-002` error) a `C26` `8,06 mm` od `U4.5` (`DC-001`). V příští revizi doplnit 2 GND via `< 1 mm` a `100 nF` u `U4.5`. |
| **FC-04** | P2 | `Dron` | `C1/C2` `8,83 / 6,10 mm` od `U1.2 (VIN)` a `PH` zóna `53,25 mm²` (`> 25 mm²`). *(Kompenzace 5 V je již ověřena stabilní v TISpice na `4,96 V`!)* Změřit ripple/PH ringing osciloskopem. |
| **FC-05** | P2 | `Dron` | `C28` je `1,65 mm` od `U3.8` (korekce `AUDIT_TODO`), ale GND via je až `4,91 mm` (`U3.4` `5,19 mm`); plus `20+` sítí (`RP-001`, vč. `/SPI2_SCK`, `/FC_Core/SWCLK`) bez GND stitching via ≤ `1 mm`. |
| **FC-06** | P2 | `Dron` | USB `D+/D-` (`0,127 mm`, gap `0,173 mm`, skew `2,44 mm ≈ 15 ps`): **Saturn V8.48** ukázal **`95,78 Ω` (PASS)** na **`JLC04161H-3313`**, ale **`123,01 Ω` (FAIL)** na výchozím `JLC04161H-7628` → **objednat `3313`**! |
| **FC-07** | P2 | `Dron` | `BZ1` a `J3` na `B.Cu` směrem k ESC (sloupky ≥ `12–15 mm`), `U6` (`BMP280`) zakrýt akustickou pěnou, `D3` `0,97 mm` od okraje (`PM-002`). |
| **CTRL-02** | P2 | `Controler` | Chybí `100 nF` na `U2.5` (`USBLC6-2SC6` `VBUS_DATA`, `UC-001` TP) + jen `1` GND via ≤ `3 mm` u `U2.2` (`ES-002`). Doplnit `100 nF` + 2. GND via. |
| **CTRL-03** | P2 | `Controler` | Pájecí pasta EP `U1` (`74,4 %`, 4 okna — korekce `AUDIT_TODO`) i `U4` (`81 %`, 4 polygony) leží přes otevřené `0,3 mm` via + `U4` `footprint_type_mismatch`. Zvážit tenting z `Front` nebo POFV. |
| **CTRL-04** | P2 | `Controler` | Vysoké riziko přepólování 1S LiPo (`LaskaKit 902545`) na `J3` (JST-SH nemá jednotný standard, chybí RPP i `+/-`). Povinně měřit polaritu packu multimetrem před zapojením. |
| **CTRL-05** | P2 | `Controler` | Chybí RC filtry joysticků `PA0..PA3` proti `2,4 GHz` RF; `PF1` (`VBAT_SENSE`) = **`ADC2_IN10`**; `U3` (`0,3 A`) malá rezerva; KiCad stackup `0,48 mm` vs JLCPCB; `18× RP-001`; `R26` `0,89 mm` od okraje. |
| **CTRL-06** | P2 | `Controler` | Rozdělená `In2.Cu` (`+3V3` / `V_BUS`) pod `/SWCLK` (`91 %`), `OUT` a `U1` signály na `B.Cu` (`kh_emc` `GP-001`). Ověřit SWD a stabilitu `U1`, v příští revizi vést `/SWCLK` nad `In1.Cu` GND. |
| **GPS-01** | P2 | `Dron_GPS` | Malý ground plane `30×30 mm` pro `SAM-M10Q` (doporučeno `50×50 mm` → nižší `C/N0`, delší TTFF) + `0` montážních otvorů (nutný 3D držák / páska na stožárku). |
| **GPS-02** | P2 | `Dron_GPS` | Plné měděné roviny nad/pod `U2` (`QMC5883L`, `B.Cu`) na `3` vrstvách (`F.Cu/In1/In2`) + `MSL 3` pouzdro. Skladovat v suchu, nastavit `mag_align` a zkalibrovat kompas. |
| **GPS-03** | P2 | `Dron_GPS` | `6` SMD dílů (`C1, G1, D2, R1, C4, C5`, vč. 3 MLCC) je `0,75–0,99 mm` od okraje (`PM-002`). Objednat jednotlivě frézované kusy (ne V-score panel). |
| **ESC-19..21** | P3 | `Dron_ESC` | `9× track_not_centered_on_via` (`ESC-19`); přísný ERC `lib_symbol_mismatch` `U2`, `J1` filter, `28× 4-way` (`ESC-20`); `.lck` soubory a drobná asymetrie Kelvin páru `R4` (`ESC-21`). |
| **FC-08..12** | P3 | `Dron` | Potlačená ERC/DRC pravidla (`18`/`22+2` warn, `FC-08`); BOM mtime o 3 dny starší než SCH, ale obsah 100 % OK (`FC-09`); `0` fiducialů, `0,0998 mm` mezera (OK pro JLCPCB 4L `0,09 mm`), `TP9` jen `+5V`, `SX1281` (`FC-10`); chybí popisky `J1–J3` (`FC-11`); oboustranný LGA stencil/reflow (`FC-12`). |
| **CTRL-07..12** | P3 | `Controler` | `U4` `lib_symbol_mismatch` + excl. `#PWR077` (`CTRL-07`); starý `~Dron_Controler.kicad_pro.lck` (`CTRL-08`); chybí popisky `DATA/CHG/+/-/ON/OFF` (`CTRL-09`); chybí courtyards `U3/U6`, `KO-001` pod `L1`, `ignore` pravidla (`CTRL-10`); `0` fiducialů/TP, `H1..H4` PTH na `GND` (`CTRL-11`); oboustranné reflow (`Back` první, `CTRL-12`). |
| **GPS-04..07** | P3 | `Dron_GPS` | Chybí `Pin 1/+5V` u `J1` (`GPS-04`); potlačená ERC/DRC pravidla (`8`/`8+1` warn, `GPS-05`); `V_BCKP` na `+3V3_GPS` (vždy cold start), `C3` `10,9 mm` od `V_IO` (`GPS-06`); při nákupu ověřit pravý `QMC5883L` vs `QMC5883P` (`GPS-07`). |

---

## 5. Podrobná kontrola po blocích (včetně filtrace falešně pozitivních nálezů)

### 5.1 Schéma, součástky a pin-by-pin pokrytí
- **`Dron_ESC`:** Ověřeno **`260/260` pinů** klíčových IC a konektorů (`U1 INA139`, `U2 TPS54331D`, `U3 NCP718xSN330`, `4× STM32G071KBU6N`, `4× FD6288Q`, `12× BAT46W`, `J1`, `J2`) proti PDF datasheetům a `AM32 HARDWARE_GROUP_G0_G` (`N_VARIANT`). Všechny 4 kanály `ESC1..ESC4` jsou schématicky 100 % symetrické. Přísný ERC našel **`0` chyb** a `30` nekritických varování. Hlavní schématicko-BOMové nedostatky: chybějící MPN/V-ratingy, `ExcludeFromBOM=False` u `D3` a `16× 1 nF`, a neexistující katalogová hodnota `0,25 mΩ` v řadě `BVR 4026` (`ESC-10`).
- **`Dron` (FC):** Pinout `STM32F405RGT6` bez kolizí (`SPI1` `ICM-42688-P`, `SPI2` `E28-2G4M12SX`, `SPI3` `W25Q128JVS`, `I2C1` `2k2` pull-upy → `BMP280 0x76` + `J2`, `TIM8_CH1..4` DShot). Otevřeno plovoucí `PB2/BOOT1` (`FC-01`).
- **`Dron_Controler`:** Pin-by-pin ověřeno `U1` (`BQ24072RGT`), `U4` (`TPS63021DSJR` — zapojení `VINA/EN/PS_SYNC` a `2,2 µH + 4×22 µF` 100 % odpovídá TI `SLVS916I` Fig. 7 + Table 1!), `U5` (`STM32G431KBT6` crystal-less USB `HSI48+CRS`). Blokátorem je neshoda `C4/C5` (`47nF` vs `2.2nF`) a neaktuální PCB/ZIP (`CTRL-01`), dále chybějící `100 nF` na `U2.5` (`CTRL-02`).
- **`Dron_GPS`:** `SAM-M10Q` (UART) + `QMC5883L` (I2C, pull-upy na FC) + `RT9080-33GJ5` schématicky bez chyby.

### 5.2 Napájení, výkonová elektronika a TISpice verifikace
- **4S LiPo (`16,8 V` max) rezerva:** `SMF18A`/`SMCJ18A` (`V_RWM = 18 V`, `V_C = 29,2 V < 30 V` abs. max `TPS54331D`), `VBAT_SENSE` (`2,55 V`), `24× 10 µF/50 V` — **PASS**.
- **TISpice stabilita měničů (`21–22/12/2026`):** Ověřeny `TPS54331_5V_FC` (`4,96 V @ 2,25 A`), `TPS54331_10V_ESC` (`10,0 V`) i `TPS63021_3V3_Controler` (`3,3 V @ 1,65 A`) — **PASS** *(při oživení ověřit zvlnění osciloskopem, protože reálné MLCC mají nižší ESR než simulovaných `27 mΩ`)*.
- **Výkonová cesta `Dron_ESC` (30–35 A / fázi, 100–120 A špička):** Hlavní konstrukční deficit celého projektu — `In4.Cu` je jediná vnitřní `+BATT` vrstva (`0,5 oz` selhává s `24,6–36,7 W` ztrátou!), fázové prokovy (`8–10×`), lokální prokovy u `R4` (`15`/`33`), `0` Drain via u `24` MOSFETů a thermal spokes na `J2.2`/`C14.2` neprojdou zátěžovým testem (`ESC-06`, `ESC-07`, `ESC-11`).

### 5.3 Mezidesková rozhraní, MCU, RF a analog
- **`FC J1 ↔ ESC J1`:** `Pin 3/4` (`/DSH1↔/DSH2`) prohozeno (`XBD-01`, P1); povinný přímý kabel `1→1` (`XBD-02`).
- **`FC J2 ↔ GPS J1`:** Ověřeno **6/6 pinů 1:1 PASS**, včetně správného křížení UART (`PA9 TX → U1.14 RXD`, `PA10 RX ← U1.13 TXD`).
- **RF/GNSS:** `Dron` `U7` nad vstupem bucku (`FC-02`); `Dron_Controler` `U6` čistý layout (**PASS**); `Dron_GPS` `30×30 mm` ground plane (`GPS-01`) a `3` měděné vrstvy u `QMC5883L` (`GPS-02`). Oba RF moduly `E28-2G4M12SX` mají IPEX → **nikdy nezapínat bez 2,4 GHz antény**.

### 5.4 Layout, EMC, izolace, DFM/DFA a vyřazené falešně pozitivní nálezy
- **Izolace (Saturn V8.48, IPC-2221C `16–30 V`):** `B4 = 0,075 mm`, `B2 = 0,100 mm`, `B1 = 0,050 mm`, `A6 = 0,130 mm` — pravidlo `Default 0,20 mm` vyhovuje, ale `Dron_ESC` má `6×` DRC clearance porušení až na `0,1000 mm` (`ESC-04`, P0).
- **Vyřazené falešně pozitivní nálezy (ověřeno fyzicky, nezapočítány do chyb):**
  1. **Potvrzené specifikace projektu:** 4S LiPo (`16,8 V`), rozteč `56×42 mm` M3, kompenzace `TPS54331D` 5 V (TISpice OK), mechanická RPP přes XT60 (chybí jen `+/-` silkscreen na `ESC`).
  2. **`analyze_gerbers` `GR-004` (`6×` na FC/Controler/GPS):** KiCad 10 exportuje roundrect pady a paste okna jako polygony `G36/G37`; součet `D03 + G36` sedí **100 %** na SMD paste pady všech 3 desek (`Dron` 216/99, `Controler` 118/138, `GPS` 82/54).
  3. **`Dron_ESC` `GP-004` (`In1.Cu` 52 %) & `RP-001`/`GP-001` na `MOTOR_*` & `SW-003` (`C19`):** `emc.json` dělil plochou přesahující zóny (`7291 mm²`); reálné pokrytí `In1.Cu` vůči `Edge.Cuts` (`4300,9 mm²`) je **`87,7 %`** (`1` polygon, `0` stop) — vzorově čistá rovina! `SW-003` omylem zvolil `C19` (`28,5 mm` daleko).
  4. **`Dron` `PU-001` (`NRST`), `GP-001` nad `In2.Cu` keepoutem bucku, `CK-003` (`SWCLK` u `J3`):** `STM32F405` má interní `40 kΩ` pull-up na `NRST`; `In2.Cu` keepout nad `U1/L1` je záměrný; `J3` je SWD konektor.
  5. **`Dron_Controler` `PU-001` (`U4.EN`), `UC-002`/`IO-001` (`J2` TVS), `DC-002` (`U3`):** `U4` odpovídá TI `SLVS916I` Fig. 7; `D2` (`SMF5V0A`) JE osazena `8,76 mm` od `J2`; `U3` je mechanický vypínač (ne IC).
  6. **`Dron_GPS` `PU-001` (I2C pull-upy):** `R13/R14 = 2,2 kΩ` jsou osazeny na `Dron` (FC); `SAM-M10Q` používá UART.

---

## 6. Ověřené výpočty a rezervy (Saturn PCB Toolkit V8.48 + analytika)

*Kompletní `41` řádků s přesnými vstupy a předpoklady je v [CALCULATIONS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/CALCULATIONS.csv) a detailně v [saturn_calcs.md](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/saturn_calcs.md). Zdroj každého výpočtu je striktně rozlišen (`Saturn V8.48 (GUI live)` vs `Analytický výpočet`).*

| ID | Oblast / položka | Zdroj / metoda | Klíčové vstupy | Výsledek | Limit / cíl | Rezerva & stav |
|---|---|---|---|---|---|---|
| `CALC-VIA-01/03` | Prokov `0,60/0,30 mm` (`Dron_ESC`) | **Saturn V8.48 (live)** | `h=62,99 mil`, `t=0,80 / 0,71 mil`, `ΔT=20 °C`, `IPC-2152` | **`1,8816 A`** (`1,70 mΩ`, `1,2993 nH`) / **`1,7485 A`** @ `18 µm` | 1 via baseline (`~1,39 A` @ `ΔT=10 °C`) | `INFO` (analytika `R85=1,694 mΩ`, `L=1,299 nH` shoda `<0,4 %`) |
| `CALC-VIA-02/04` | Kandidát `0,80/0,40 mm` (`Dron_ESC`) | **Saturn V8.48 (live)** | `h=62,99 mil`, `t=0,80 / 0,71 mil`, `ΔT=20 °C` | **`2,2030 A`** (`1,29 mΩ`, `1,2071 nH`) / **`2,0492 A`** @ `18 µm` | Lepší než `0,60/0,30` | **`+17,1 %` I, `-24,1 %` R (PASS)** |
| `CALC-VIA-05` | Fázové via (`8–10×` `0,60/0,30 mm`) | **Saturn V8.48 + anal.** | `N=8/9/10`, `k_share=0,75`, `I_RMS = 28,6 A` (`35 A` motor) | **`11,29 / 12,70 / 14,11 A`** derated (`3,0–4,4 A/via`) | `30–35 A` (`28,6 A` RMS) | **`0,32–0,54×` — FAIL** (nutno `≥25–30×` `0,60/0,30` nebo `≥20–25×` `0,80/0,40`) |
| `CALC-VIA-06/07` | Via u bočníku `R4` (`+BATT_IN` `15`, `+BATT` `33`) | **Saturn V8.48 + anal.** | `N=15` před `R4`, `N=33` ≤ `10 mm` za `R4.4` (`121` celkem) | `+BATT_IN`: **`21,17 A`**; `R4.4`: **`46,57 A`** derated | `50–60 A` / `100–120 A` | **`0,35–0,62×` lokálně — FAIL** (`121` globálně PASS) |
| `CALC-SPC-01..04` | Izolační mezery `16–30 V` (4S LiPo) | **Saturn V8.48 (live)** | IPC-2221C pásmo `16 - 30V` (`B4`, `B2`, `B1`, `A6`) | `B4=0,075`, `B2=0,100`, `B1=0,050`, `A6=0,130 mm` | Netclass `0,20 mm` | `1,54–4,00×` **PASS** *(porušeno v DRC `ESC-04`!)* |
| `CALC-FUS-01..04` | Přetavovací proud `0,15 / 0,20 mm` (`1 s`) | **Saturn V8.48 (live)** | Onderdonk, `1 oz` / `0,5 oz`, `t=1 s` | `1 oz`: **`1,364 / 1,877 A`**; `0,5 oz`: **`0,728 / 0,984 A`** | Mez přetavení | `INFO` (nejištěné tenké `+BATT` odbočky se při zkratu ihned přepálí) |
| `CALC-CU-01..14` | `In4.Cu` `+BATT` (`W=20 mm` krček, `L=40 mm`, `ΔT=30 °C`) | **Saturn V8.48 (live) + Ohm** | `0,5 oz` vs `1,0 oz` vs `2,0 oz` (`100 / 120 A` špička) | `0,5 oz`: **`19,0 A`** (`36,7 W @ 120 A`); `1 oz`: **`28,7 A`** (`18,4 W`); `2 oz`: **`44,6 A`** (`9,2 W`) | `100–120 A` špička (`W=40 mm` tělo: `28,8/43,5/67,4 A`) | `0,5 oz` **FAIL**; `1 oz` minimum + `In2/In3` posílení; `2 oz` **PASS/MARGINAL** |
| `CALC-USB-04..06` | `Dron` USB `D+/D-` diff impedance | **Saturn V8.48 (live)** | `w=0,127 mm`, `s=0,173 mm`, `3313` (`h=0,10`) vs `7628` (`h=0,2104`) | **`3313`: `95,78 Ω` (`+6,4 %`)**; **`7628`: `123,01 Ω` (`+36,7 %`)** | `90 Ω ± 10 %` (`81–99 Ω`) | **`3313` PASS / `7628` FAIL** (objednat `JLC04161H-3313`!) |
| `CALC-LDO-01` | `Dron_ESC` `U3` (`NCP718xSN330`, `10→3,3 V`) | **Analytický (DS)** | `I=35–45 mA` (`50 mA` wc), `R_θJA = 235 °C/W` (6L ~`165`) | `P=0,235–0,302 W` (`0,348 W` wc); `T_J@60°C = 115–131 °C` (`6L ~110 °C`) | `T_J ≤ 125 °C` op (`150 °C` abs) | **MARGINAL** (`-5,9 °C` nad `125 °C` JEDEC @ `45 mA/60 °C`) |
| `CALC-SHU-01` | `R4` (`0,25 mΩ`) + `INA139` + `R5` (`100 kΩ`) | **Analytický (Ohm/DS)** | `I=100/120/132 A`, `V_OS=1,5 mV` max, `C_tot=200 nF` | `25 mV/A` (`3,3 V @ 132 A`), `P=2,5/3,6 W`, `Err=±6,0 A` max, `f_c=7,96 Hz` | `BVR4026 ≤ 5 W`, ADC `≤ 3,3 V` | **MARGINAL** *(a `R5.1` odpojen `ESC-01`, MPN `ESC-10`!)* |
| `CALC-FET-01` | Bootstrap `470 nF` + `BAT46W` (`BSC028N06LS3`) | **Analytický (náboj)** | `Q_g=132/175 nC`, `C_eff=282/211,5 nF` (`-40/-50 %` DC bias) | `ΔV = 0,468 V` typ / `0,827 V` wc → **`V_BS_min = 8,72 V`** | `> V_BSUV- max = 4,5 V` | **`+4,22 V` rezerva — PASS** |
| `CALC-FET-02` | Spínání `BSC028N06LS3` (`R_G=10 Ω`) vs `FD6288Q` DT | **Analytický (DS)** | `Q_g=132/175 nC`, `I_ol≈1,0 A`, HW DT `100/200 ns` | `t_dischg ≈ 350–660 ns` > HW DT `100–200 ns`; `P_cond@35A = 2,39 W/FET` | `t_off < dead-time` | **MARGINAL** (vyžaduje AM32 SW DT `≥ 500 ns` + osciloskop) |

---

## 7. Výrobní data a plán prvního oživení (DFT)

### 7.1 Specifikace výroby (JLCPCB) a stav výrobních dat
- **`Dron_ESC` (po opravách v3):** 6 vrstev, `1,6 mm`, FR4 TG155+, **`2 oz` vnější / min. `1 oz` vnitřní měď**, **ENIG** (kvůli `0,5 mm` QFN/UFQFPN), **POFV / via-in-pad** (u JLCPCB 6L standardně v ceně — ověřit), oboustranný stencil, vyloučit DNP (`D3` + `16× 1 nF`) z BOM/CPL, exportovat všechny vrstvy + PTH/NPTH vrtání + `CPL` s `--units mm`.
- **`Dron` (FC):** 4 vrstvy, `1,6 mm`, **zvolit stackup `JLC04161H-3313`** (pro `95,8 Ω` USB bez úprav PCB!), ENIG, oboustranný stencil. `Dron_JLCPCB.zip` je kompletní a zarovnaný (100 % pasta `D03+G36`).
- **`Dron_Controler` (po opravě `CTRL-01`):** 4 vrstvy, `1,6 mm`, ENIG, oboustranný stencil (při reflow osazovat **`Back` jako první**), zvážit tenting/POFV pod EP `U1`/`U4`. Znovu vyexportovat kompletní `production/`.
- **`Dron_GPS`:** 4 vrstvy, `1,6 mm`, **jednotlivě frézované kusy (ne V-score)** kvůli `6` SMD `< 1 mm` od okraje (`GPS-03`), ENIG, `MSL 3` suchá manipulace s `QMC5883L`. `Dron_GPS_JLCPCB.zip` je kompletní a zarovnaný.

### 7.2 Postup prvního oživení *(Upozornění: žádné fyzické testy NEBYLY provedeny!)*

| Krok | Deska / Měřicí bod | Postup | Očekávaný rozsah | Podmínka **STOP** |
|---|---|---|---|---|
| **1. Vizuální & mikroskop** | Všechny 4 desky | Kontrola polarity `D7–D18`, `D1–D6`, `C14`, `Pin 1` všech QFN/LGA/SOIC, absence cínových můstků. | 100 % čisté spoje, bez zkratů a posunutí. | Jakýkoli můstek, otočená dioda/IC nebo prasklý MLCC. |
| **2. Odpor proti `GND` (bez napětí)** | `+BATT_IN`, `+BATT`, `+10V_DRV`, `+5V`, `+5V_SYS`, `+3V3*`, `12×` fáze `MU1..MW4`, `V_BAT` | Měření multimetrem (ohmmetr) proti `GND` (u fází i proti `+BATT`). | Nabíjení kondenzátorů → `> 1 kΩ` (fáze `> 10 kΩ`). | Odpor `< 50 Ω` (tvrdý zkrat). |
| **3. Kontrola kabelů & polarity** | `FC J1 ↔ ESC J1` (8p), `FC J2 ↔ GPS J1` (6p), `Controler J3` (1S LiPo) | Propípat kabely `Pin 1→1` až `8→8` (resp. `6→6`); změřit polaritu 1S LiPo packu (`Pin 1 = +`, `Pin 2 = -`). **Připojit 2,4 GHz antény k oběma `E28-2G4M12SX`!** | 100 % přímé `1→1`, správná polarita packu, antény připojeny. | Zrcadlený kabel (`1↔8`), přepólovaná baterie nebo odpojená anténa. |
| **4. První zapnutí (každá deska zvlášť)** | Lab. zdroj s proudovým limitem / smoke stopper | `Dron_ESC`: `14,8 V`, limit `150 mA` (bez motorů). `Dron`: USB `5 V` (`200 mA`), pak `14,8 V` (`200 mA`). `GPS`: `5 V` (`100 mA`). `Controler`: `3,8 V` na `J3` (`200 mA`), pak USB `J2`. | `ESC`: `25–60 mA`, `10,0 V ±2 %`, `3,30 V ±2 %`. `FC`: `4,96 V`, `3,30 V`. `GPS`: `3,30 V`, `~25 mA`. `Ctrl`: `3,30 V`, `I_CHG ~330 mA`. Teplota `< 65 °C`. | Zdroj v proudovém limitu, napětí mimo ±5 %, horký bod `> 75 °C`. |
| **5. Flash & SW konfigurace** | `J3`/`J4` SWD, `Dron_ESC` SWD pady | `ESC`: AM32 `HARDWARE_GROUP_G0_G` + `N_VARIANT`, ověřit `PA11/12_RMP` + `UCPD1_STROBE`, `TARGET_VOLTAGE_DIVIDER 110`, vypnout `30ms Telemetry`, SW dead-time `≥ 500 ns`. `FC`: Betaflight (`ibata_scale=250`, `vbat_scale=66`, `BEEPER_INVERTED`, `mag_align`, příp. `resource MOTOR 1/2`). `Ctrl`: `VBAT_SENSE` z `ADC2_IN10`. | ST-Link čte ID všech MCU, USB enumerace PC, I2C scan vidí `BMP280 (0x76)` a `QMC5883L (0x0D)`. | Selhání SWD, chybějící I2C zařízení nebo špatná adresa (`0x2C` = `QMC5883P`). |
| **6. Osciloskop (bez zátěže)** | `Dron_ESC` `V_GS(HS)/V_GS(LS)`, `VBx`, `U2 PH`; `Dron` `U1 PH` & `+5V` | Zkontrolovat překryv gate hran (dead-time), bootstrap napětí a spínací zvlnění obou bucků. | Dead-time `> 300 ns`, `0` shoot-through, `V_BS ≈ 8,5–9,5 V`, `PH` špičky `< 26 V`, ripple `< 50 mVpp`. | Překryv `V_GS(HS)` a `V_GS(LS)`, `V_BS < 6,5 V`, oscilace bucku nebo špičky `> 28 V`. |
| **7. Postupná zátěž & RF/GNSS test** | `Dron_ESC` (`10 → 20 → 30–35 A`/fázi) + termokamera; venkovní range check & GNSS | Zátěžový test ESC s měřením `T_J`/`T_case` (`Q1–Q24`, `R4`, prokovy, `J2`, `U3`), kalibrace `INA139` & kompasu, range check ELRS při běžících motorech. | Všechny body `< 95 °C`, `T_case(U3) < 95 °C`, stabilní RSSI/LQ, GNSS `C/N0 ≥ 35 dBHz`. | Jakýkoli bod `> 100 °C`, výpadky ELRS při zátěži nebo reset MCU. |

---

## 8. Prioritní seznam oprav a postup opakované kontroly

1. **[P0 — `Dron_ESC`]** Připojit `3` nezapojené pady: `R5.1` (`GND`), `R1.1` (`+3V3_ESC` ke stávající via `171.6, 42.7`), `R19.2` (`GND`) (`ESC-01..03`).
2. **[P0 — `Dron_ESC`]** Opravit všech `6×` DRC `clearance` na `B.Cu` u `D15`, `U10.13`, `D18`/`C83.2`, `Q14`/`R67.2` na `≥ 0,20–0,22 mm` (`ESC-04`).
3. **[P1 — `FC ↔ ESC`]** Prohodit `/DSH1` ↔ `/DSH2` na `Dron_ESC J1` (Pin 3/4) tak, aby seděl 1:1 s `Dron J1` (`XBD-01`).
4. **[P1 — `Dron_ESC`]** DFM `2 oz` + silové cesty: nasadit `6L-2oz` `.kicad_dru` a opravit stackup (`70/35 µm`), rozšířit `222` stop `0,15 mm` na `F.Cu`/`B.Cu` na `≥ 0,20 mm` (nebo přes `In2/In3`) (`ESC-05`); doplnit `≥ 25–30×` fázových via (`0,60/0,30` nebo `≥ 20–25×` `0,80/0,40`), Drain/Source via u `Q1–Q24` (`ESC-06`); přepnout `J2.2`/`C14.2` na `Solid` na `In1–In3`, doplnit `15–25` GND via u vstupu + `≥ 4–6` GND via ≤ `2 mm` od `D6.2` + posílit via u `R4.1`/`R4.4` (`ESC-07`); doplnit paralelní `+BATT` zóny na `In2/In3` a smazat ostrůvek `+BATT_ESC3` (`ESC-11`).
5. **[P1 — `Dron_ESC`]** Mechanika, silkscreen a BOM: opravit kolizi `TP1`/`R22`, odsunout `R94` od `MW4`/`H4` (`ESC-08`); doplnit výrazné `+`/`-` z obou stran `J2`, `M1–M4`, `Pin 1` u `J1`, `v2.0` a vyčistit `154` silk kolizí (`ESC-09`); nastavit `ExcludeFromBOM/Pos` pro `D3` a `16× 1 nF` + `exclude_dnp: true`, doplnit MPN/V-ratingy, ověřit reálné MPN pro `R4` (`BVR 4026`), vyexportovat `production/` (`ESC-10`).
6. **[P1 — `Dron_Controler`]** Přepsat `C4/C5` ve schématu na `2.2nF 2kV`, spustit `F8`, vyčistit `U4` symbol (`CTRL-07`), smazat `~Dron_Controler.kicad_pro.lck` (`CTRL-08`), doplnit silkscreen `DATA/CHG/+/-/ON/OFF` (`CTRL-09`), ideálně doplnit `100 nF` k `U2.5` (`CTRL-02`), a kompletně přegenerovat `production/` (`CTRL-01`).
7. **[P2 — vylepšení `Dron_ESC` před exportem]** Zmenšit `Zone 'L1'` (`PH`) `< 25 mm²` a přiblížit `C1/C2` k `U2` (`ESC-14`); doplnit EP via (`U4..U12`) a `U3.4 → GND` + posunout 5 SMD `≥ 1 mm` od okraje (`ESC-15`); přesunout `D13` na `B.Cu`, přiblížit `D14` (`ESC-13`); přidat GND stitching via pro `GP-001`/`RP-001` (`ESC-12`); zapnout ignorovaná ERC pravidla v `.kicad_pro` (`ESC-18`).
8. **[Opakovaná kontrola v3]** Po opravách založit novou složku `pcb-review/v3-<čas>/` a na kopiích znovu spustit: přísný ERC (`0` chyb), DRC `--severity-all --all-track-errors --schematic-parity --refill-zones` (`0` chyb, `0` uncon, `0` silk/isolated), `kicad-happy` (`schematic`, `pcb`, `emc`, `cross_analysis`) a **`analyze_gerbers.py`** + kontrolu `BOM` vs `CPL` nad novým `production/` (`Dron_ESC` i `Dron_Controler`).

---

## 9. Použité a nedostupné nástroje

### 9.1 Skutečně spuštěné a ověřené nástroje
- **KiCad `10.0.1` CLI** (`C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`): standardní i přísný ERC, DRC (`--severity-all --all-track-errors --schematic-parity --refill-zones`), export netlistů — vše na dočasných kopiích mimo projekty.
- **KiCad `10.0.1` Python (`pcbnew`)**: geometrické, zónové, via, konektivitní, paste/mask a proximity analýzy na všech 4 deskách.
- **Saturn PCB Toolkit `V8.48.0` (živé GUI)** přes `saturn.py` (`Python 3.13.12`, `pywin32`, `pywinauto 0.6.9`, `Pillow 13.0.0`): **`29/29` živých výpočtů** (`via-properties`, `min-conductor-spacing`, `fusing-current`, `conductor-properties`, `conductor-impedance`, `differential-pairs`) po nedestruktivní opravě filtru hover tooltipů (`THintWindow`/`SysShadow`) v `saturn_cli/winutil.py`.
- **`kicad-happy` analyzátory** (`analyze_schematic.py`, `analyze_pcb.py --full`, `analyze_emc.py`, `analyze_gerbers.py`, `analyze_thermal.py`, `cross_analysis.py`): spuštěny na všech 4 deskách (kromě `analyze_gerbers.py` na `Dron_ESC`, kde `production/` neexistuje).
- **`pcba.py` (`kicad-summary`, `kicad-net`)**: spuštěny nativně (read-only).
- **Externí / referenční zdroje:** lokální PDF datasheety (`datasheets/*.pdf`), TISpice verifikace (`HW/simulations/tispice/`), veřejná dokumentace JLCPCB (`2 oz`, `JLC04161H-3313/7628`), Isabellenhütte `BVR 4026`, `BAT46WS`, AM32 `HARDWARE_GROUP_G0_G`.

### 9.2 Nedostupné / nespouštěné nástroje (označeno jako `NEOVĚŘENO` kde relevantní)
- **`pcb-toolkit.exe` (Rust CLI):** **Není na tomto PC nainstalován** (v `pcbtools/tk.py` a `saturn_cli/cli.py` je navíc hardcoded cesta původního autora `C:\Users\jpuks\...`) → subpříkazy `pcba.py solve` a `pcba.py corners` jsou **blokovány (`TOOL_MISSING`)** a byly plně nahrazeny živým **Saturn V8.48.0** a analytickými výpočty v Pythonu.
- **`pcba.py doctor` → `saturn`:** cesta v `pcbtools/route.py` míří do `~/.claude/skills/`, zatímco skilly leží v `Desktop\CLAUDE\CLAUDE\skills\`.
- **`pyautogui`:** volitelný fallback chybí (neblokuje — `saturn.py` používá Win32 zprávy).
- **`analyze_gerbers.py` na `Dron_ESC`:** nespouštěn, protože složka `production/` neexistuje (`ESC-10`).
- **`analyze_thermal.py` na `Dron_ESC` a `Dron_Controler`:** `0` hodnocených dílů kvůli chybějícím MPN ve schématu (nahrazeno přímými analytickými výpočty).

---

## 10. Předpoklady a omezení

1. **Potvrzené projektové vstupy:** 4S LiPo (`16,8 V` max, `14,8 V` nom), montážní rozteč `56 × 42 mm` (M3), mechanická RPP přes konektor XT60, testovací cíl `Dron_ESC` `30–35 A` / fázi (`100–120 A` krátkodobá letová špička).
2. **Výrobní předpoklady:** JLCPCB 6L (`1,6 mm`, `2 oz` vnější / `1 oz` vnitřní měď, min. pokovení via `18–20,3 µm`) a 4L (`1,6 mm`, `JLC04161H-3313` pro `Dron` USB). Aktuální limity a ceny je nutno ověřit přímo v objednávkovém formuláři JLCPCB.
3. **Omezení modelů:** Výpočty Saturn V8.48 (`IPC-2152` s `ΔT=20/30 °C`), Onderdonk, `R = ρ·l/A` a `T_J = T_A + P·R_θJA` jsou inženýrské modely a odhady, nikoli 3D elektro-tepelná FEM simulace. Heuristické prahy EMC z `kicad-happy` indikují rizika, ale nenahrazují laboratorní měření.
4. **Stav ověření:** Audit je čistě předvýrobní a read-only. Žádný fyzický vzorek nebyl osazen ani změřen; finální schválení před letem vyžaduje splnění všech oprav z kap. 8, nový audit `v3` nad exportovanými Gerbery a provedení kroků oživení z kap. 7.2.
