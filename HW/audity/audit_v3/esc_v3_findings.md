# Hloubkový audit `Dron_ESC` v3 — schéma, PCB, ERC, DRC, EMC a delta proti v2

**Datum auditu:** 28. 12. 2026  
**Rozsah:** Nezávislý read-only **v3** audit schématu, PCB, ERC (standardní + přísný), DRC (včetně `--schematic-parity --refill-zones --all-track-errors`), `kicad-happy` (`schematic`, `pcb --full`, `emc`, `thermal`, `cross_analysis`) a geometrické verifikace v KiCad `10.0.1` Python (`pcbnew`) na dočasné kopii `Dron_ESC`, porovnaný s v2 baseline ([REPORT.md](file:///C:/Users/matya/Desktop/Rocnikovka---Dron/HW/audit_v2/REPORT.md) a [esc_v2_findings.md](file:///C:/Users/matya/Desktop/Rocnikovka---Dron/HW/audit_v2/esc_v2_findings.md)).  
*Pozn.: Hloubkový audit Gerberů, vrtání a JLCPCB BOM/CPL (`production/`) zpracovává samostatně `gerber-bom-v3`, živé výpočty Saturn PCB Toolkit V8.48 zpracovává `saturn-v3`.*

---

## 1. Verdikt, platnost a blokátory

> ### DÍLČÍ VERDIKT `Dron_ESC` v3 (SCH + PCB + ERC + DRC + EMC): **NEVYRÁBĚT (NO-GO) — 1 zbývající P1 blokátor (chybějící `+`/`-` silkscreen u `J2` a neaktuální export)**
>
> **Klíčový závěr:** Z hlediska **elektrické integrity, konektivity, DRC a silových cest** udělala revize v3 obrovský skok vpřed — **všech `4× P0` a `6× P1` z v2 je 100 % uzavřeno**, `DRC errors = 0`, `unconnected = 0`, `isolated_copper = 0`, `courtyards_overlap = 0`, `cross_analysis = 0`. Zůstává však **1× P1 blokátor (`ESC-V3-01`)**: v aktuálním souboru [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) (`28. 12. 2026 18:48:51`) i v exportovaných Gerberech (`18:45:28`) **stále zcela chybí výrazné označení polarity `+` / `-` u napájecího konektoru `J2` (`XT60`) na obou stranách (`F.SilkS` i `B.SilkS`)** (spolu s `M1–M4`, `1` u `J1` a verzí `v2.0` — na `F.SilkS` je stále `4-IN-1 ESC v1.0`). Protože deska nemá elektronickou RPP a spoléhá výhradně na mechanickou ochranu XT60 + silkscreen při ručním pájení pigtailu, jde o blokující nález **P1**. Současně je `.kicad_pcb` o `3 min 20 s` novější než složka `production/` (`18:45:30`).
>
> **Přechod na PODMÍNĚNĚ PŘIPRAVENO:** Ihned po doplnění `+`/`-` na `F.SilkS`+`B.SilkS` u `J2` (a `M1–M4`/`1`/`v2.0`), synchronizaci `Exclude from BOM` (nebo vědomé akceptaci `ESC-V3-03`) a přegenerování `production/` klesnou nálezy v tomto dílčím auditu na **`0× P0, 0× P1`** (celkové GO závisí ještě na výsledcích `gerber-bom-v3` a `saturn-v3`).
>
> **Bezpečnostní upozornění:** 4S LiPo (`16,8 V` max, `100–120 A` špičkově) je vysokoenergetický lithiový systém. AI review není certifikace, nenahrazuje schválení kvalifikovaným člověkem ani laboratorní testy a nevydává bezpodmínečné GO.

### Aktivní blokátor v3 (0× P0, 1× P1)
1. **[P1 — ESC-V3-01]** Na [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) (`18:48:51`) i v `production/gerbers/*.gto/*.gbo` (`18:45:28`) **chybí `+` / `-` u `J2` (`XT60`) na `F.SilkS` i `B.SilkS`** (`B.SilkS` má `0` textů na celé desce; max X libovolného tahu v `B_Silkscreen.gbo` je `203,21 mm`, zatímco `J2` je na `x = 224,80 mm`), chybí `M1–M4`/`U,V,W` (navíc refdes `MV1–MV4` jsou skryté), chybí `1` u `J1` Pin 1 a na `F.SilkS` je stále `4-IN-1 ESC v1.0`. Navíc `Dron_ESC.kicad_pcb` je novější než `production/`.

---

## 2. Vstupy, chybějící podklady, verze, v2 → v3 delta a Power Tree

### 2.1 Inventura podkladů, verzí a čerstvosti (přísně read-only)
- **EDA & nástroje:** KiCad `10.0.1` (`kicad-cli 10.0.1`, Python `3.11.5` + `pcbnew`), `kicad-happy` (`analyze_schematic.py`, `analyze_pcb.py --full`, `analyze_emc.py`, `analyze_thermal.py`, `cross_analysis.py`). Všechny CLI/Python kontroly běžely výhradně na dočasné kopii `tmp_esc_v3`; žádný originální soubor nebyl změněn.
- **Potvrzené projektové parametry v3:** 4S LiPo (`16,8 V` max), montážní stack `56,0 × 42,0 mm` M3, mechanická XT60 RPP + výrazný `+/-` silkscreen, **Varianta B: JLCPCB 6L `1 oz` vnější / `1 oz` vnitřní měď** (limit `0,09 mm` → `0,15 mm` stopy na `F.Cu`/`B.Cu` jsou **PASS**!), JLCPCB Standard PCBA (oboustranně, **POFV v ceně**) + ruční pájení THT `J2`/`C14` doma, bočník `R4` změněn na Bourns **`CSS2H-3920R-L200FE`** (`0,20 mΩ`, `12 W`, custom footprint `HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`), prohození `/DSH1↔/DSH2` na `J1` akceptováno jako záměrný SW/kabelový remap (`resource MOTOR 1 C07`, `resource MOTOR 2 C06`).
- **Zdrojové soubory** (`C:/Users/matya/Desktop/Dron_ESC/`):
  - [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) — `28. 12. 2026 18:48:51` (`4,74 MB`, 6L, bbox `103,050 × 50,048 mm`, skutečná plocha `Edge.Cuts = 4300,86 mm²`, `295` footprintů, `892` prokovů: `832× 0,60/0,30 mm` + `60× 0,80/0,40 mm`).
  - [Dron_ESC.kicad_sch](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_sch), [ESC.kicad_sch](file:///C:/Users/matya/Desktop/Dron_ESC/ESC.kicad_sch), [ESC_Power.kicad_sch](file:///C:/Users/matya/Desktop/Dron_ESC/ESC_Power.kicad_sch) — `28. 12. 2026 18:38:46–47`.
  - [Dron_ESC.kicad_pro](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pro) & [Dron_ESC.kicad_dru](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_dru) — `28. 12. 2026 18:44:21` (aktualizováno na `6L-1oz` a zpřísněná ERC pravidla + `exclude_dnp: true`).
  - [R_Shunt_Bourns_CSS2H-3920_Kelvin.kicad_mod](file:///C:/Users/matya/Desktop/Dron_ESC/HORNET_KM.pretty/R_Shunt_Bourns_CSS2H-3920_Kelvin.kicad_mod) — `28. 12. 2026 18:35:10`.
  - Složka `production/` (`Dron_ESC_JLCPCB.zip`, `gerbers/`, `Dron_ESC_BOM.csv`, `Dron_ESC_CPL.csv`) — `28. 12. 2026 18:45:07–18:45:31` (**o `3 min 20 s` starší než `.kicad_pcb`!**).
  - Přítomné lockfiles `~Dron_ESC.{kicad_pcb,kicad_pro,kicad_sch}.lck` (`18:39–18:48`).
- **Vygenerované JSON výstupy v3** (`C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/`):
  - [erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json), [erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json), [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json), [sch.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/sch.json), [pcb.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/pcb.json), [emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json), [thermal.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/thermal.json), [cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json).
- **Stav podkladů:** `COMPLETE (SCH + PCB + EXPORT)`, přičemž finální export `production/` musí být přegenerován po opravě silkscreenu (`ESC-V3-01`).

### 2.2 Delta přehled v2 → v3 (ověřeno přímo na datech)

| v2 ID / Položka | Závažnost v2 | Stav v3 | Ověřený důkaz v3 |
|---|---|---|---|
| **`ESC-01`** `R5.1` (`GND`) odpojen | **P0** | **UZAVŘENO (PASS)** | `drc.json`: `unconnected = 0`; `cross_analysis.json`: `0` nálezů (`PS-002` zmizel). |
| **`ESC-02`** `R1.1` (`+3V3_ESC`) odpojen | **P0** | **UZAVŘENO (PASS)** | `drc.json`: `unconnected = 0`, `via_dangling = 0`. |
| **`ESC-03`** `R19.2` (`GND`) odpojen | **P0** | **UZAVŘENO (PASS)** | `drc.json`: `unconnected = 0`. |
| **`ESC-04`** `6×` B.Cu `clearance` (`0,100–0,198 mm`) | **P0** | **UZAVŘENO (PASS)** | `drc.json`: **`0` chyb** (`clearance = 0`). |
| **`ESC-05`** `0,15 mm` stopy, `.kicad_dru`, stackup | **P1** | **UZAVŘENO (PASS)** | Varianta B `1 oz/1 oz` (`0,09 mm` limit → `100` F.Cu + `120` B.Cu stop `0,15 mm` = **PASS**); [Dron_ESC.kicad_dru](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_dru) aktualizován na **`6L-1oz`** (`28/12 18:44`); stackup v `.kicad_pcb` = `0,035 mm` (`1 oz`) na všech 6 vrstvách. |
| **`ESC-06`** Fázové via (`8–10`) & MOSFET Drain/Source via | **P1** | **UZAVŘENO (PASS, podmínka POFV)** | Fáze: **`23–25` (`0,60/0,30 mm`) via/fázi** napříč `ESC1–4` (`ESC1: 24/25/24`, `ESC2: 24/23/25`, `ESC3: 24/25/24`, `ESC4: 24/25/23`). **`Q3/Q9/Q15/Q21`**: `6×` Drain (`+BATT`) via-in-pad na každém (`min B.Cu clearance = 0,325 mm` k `Q4.5/Q10.5/Q16.5/Q22.1` — **PASS**, nutné POFV). `Q4/Q10/Q16/Q22/Q24` Source GND via: `3–8× ≤ 3 mm`, `15–18× ≤ 5 mm` (`Q24` nově `min_d = 0,85 mm`, `7× ≤ 3 mm`). |
| **`ESC-07`** Vstupní `J2`/`C14`/`D6` GND via, spokes, `R4` via | **P1** | **UZAVŘENO (PASS)** | `60×` `0,80/0,40 mm` GND via u vstupu: `J2.2` `34× ≤ 10 mm` (`4,20 mm`), `C14.2` `14× ≤ 5 mm` (`2,87 mm`), **`D6.2` TVS `4× ≤ 3 mm` / `27× ≤ 5 mm` (`2,52 mm`)**! Lokální zóna `GND_NOTR` na `F.Cu`/`B.Cu` má **`1,50 mm` spokes** (vs `0,50 mm` hlavní `GND_F`/`GND_B`), `In1–In4` mají **`Solid` (`conn=2`)**. U `R4.1` (`+BATT_IN`): `28× ≤ 5 mm` / `36× ≤ 10 mm` (`90` celkem); u `R4.4` (`+BATT`): `38× ≤ 5 mm` / `60× ≤ 10 mm` (`173` celkem). |
| **`ESC-08`** `TP1↔R22` kolize & `R94` u `MW4`/`H4` | **P1** | **UZAVŘENO (PASS)** | `TP1` přesunut na `(169,05, 38,05)` (`3,30 mm` od `R22`, `courtyards_overlap = 0`). `R94` přesunut na **`(200,85, 72,56)`** (`5,48 mm` střed–střed od `H4`, `2,75 mm` okraj–okraj od `MW4`). |
| **`ESC-09`** Silkscreen (`+/-` u `J2`, `M1–M4`, `1` u `J1`, `v2.0`, `154` kolizí) | **P1** | **ČÁSTEČNĚ → STÁLE P1 (`ESC-V3-01`)** | DRC silk kolize sníženy ze **`154` → `6`** (`4× silk_over_copper`, `2× silk_overlap`). **ALE `+`/`-` u `J2` (obě strany), `M1–M4`, `1` u `J1` i `v2.0` stále chybí v `.kicad_pcb` i v Gerberech!** |
| **`ESC-10`** `production/`, DNP, `R4` MPN (`BVR 4026` → Bourns `CSS2H-3920`) | **P1** | **ČÁSTEČNĚ UZAVŘENO (R4 + `exclude_dnp` PASS; viz `gerber-bom-v3`)** | `R4` aktualizován na dostupný Bourns `CSS2H-3920R-L200FE` (`0,20 mΩ`, `12 W`, `0` via pod odporovým páskem, `0,40 mm` mask dam, Kelvin OK; pasta `62,41 %` viz `ESC-V3-11`). `exclude_dnp: true` v `.kicad_pro`, `ExclBOM/ExclPos` nastaveno na PCB (ale ne ve schématu → `54×` parity `ESC-V3-03`). Složka `production/` existuje, ale je starší než `.kicad_pcb` (hloubkový audit BOM/MPN/V-ratingů viz `gerber-bom-v3`). |
| **`ESC-11`** `+BATT` na vnitřních vrstvách & `isolated_copper` | **P1** | **UZAVŘENO (PASS)** | Přidána zóna **`+BATT_IN3` na `In3.Cu` (`733,66 mm²`, `17,1 %`, `Solid`)** + `+BATT_IN` rozlit na **4 vrstvy** (`F.Cu + In2 + In3 + B.Cu`, celkem `1128,5 mm²`) + `In4.Cu` `+BATT_IN2` (`3532,70 mm²`, `82,1 %`, `1` polygon). **`isolated_copper = 0`**. |
| **Nové v3: Fiducialy `FID1–FID6`** | — | **P2 (`ESC-V3-02`)** | `FID1–FID6` přidány (`1,0 mm` Cu, `2,0 mm` mask, `BoardOnly/ExclBOM/ExclPos = True`), `FID2` je `5,51 mm` od loga `G***` (**PASS**). ALE `FID1/3/4/5/6` mají zónu `0,60 mm` od okraje tečky (`1,10 mm` od středu < `1,5 mm`) a `FID2` je `3,69 mm` od okraje (`< 3,8 mm`). |
| **`ESC-18` (v2)** `9` ignorovaných ERC pravidel | **P2** | **UZAVŘENO (PASS)** | `pin_to_pin`, `unconnected_wire_endpoint` → `error`; `multiple_net_names`, `lib_symbol_mismatch` → `warning`. Zbývá `5` nekritických `ignore` pravidel. |
| **`XBD-01` / `ESC-17` (v2)** `/DSH1↔/DSH2` na `J1` | **P1/P2** | **AKCEPTOVÁNO (SW remap)** | Potvrzeno jako záměrné SW/kabelové mapování (`resource MOTOR 1 C07`, `resource MOTOR 2 C06`). |
| **Zbývající P2/P3 (`ESC-12..16, 19..21`)** | **P2/P3** | **OTEVŘENO (P2/P3)** | `GP-001`/`RP-001` (`ESC-V3-04`), `Zone 'L1'` `56,60 mm²` (`ESC-V3-05`), `U3` teplo & EP via (`ESC-V3-06`), `6` SMD `< 1 mm` obrysem (`ESC-V3-07`), `D13`/`D14` (`ESC-V3-08`), `BSC028N06LS3` dead-time (`ESC-V3-09`), `STM32G071` FW + `ibata_scale=200` (`ESC-V3-10`), `34× track_not_centered_on_via` (`ESC-V3-12`), `U2` symbol mismatch (`ESC-V3-13`). |

### 2.3 Power Tree (`Dron_ESC` v3, 4S LiPo, `R4 = 0,20 mΩ`)

| Větev | Zdroj / regulátor | `V_in` (min/nom/max) | `V_out` | Proud (klid / trvalý / špička) | Změna v3, ochrany a rezerva |
|---|---|---|---|---|---|
| `+BATT_IN` | `J2` (`XT60` pigtail, ruční THT) | `12,0 / 14,8 / 16,8 V` | `= V_in` | `~50 mA / 60–100 A / 120–140 A` | Rozlit na **4 vrstvy** (`1128,5 mm²`, `90` via). `D6` `SMCJ18A` nově s **`4×` `0,8/0,4` GND via `≤ 3 mm`**. Chybí `+/-` silkscreen (`ESC-V3-01`)! |
| `+BATT` | Za bočníkem `R4` (`0,20 mΩ`, Bourns `CSS2H-3920R-L200FE`, `12 W`) | `12,0 / 14,8 / 16,8 V` | `V_in − 24 mV @ 120 A` | `4× (30–35 A)` fázově + `J1.1` → FC | **`P(120 A) = 2,88 W`** (vs `12 W @ 70 °C` / `5 W @ 130 °C` — **PASS**). `In4.Cu` (`3532,7 mm²`) + **`In3.Cu` (`733,7 mm²`)** + `F/B.Cu` (`641,1 mm²`), `173` via (`60` `≤ 10 mm` od `R4.4`), `24× 10 µF/50 V`. |
| `+10V_DRV` | `U2` `TPS54331D` (buck `570 kHz`) | `12,0–16,8 V` (`UVLO 7,01/6,02 V`) | `10,000 V` (`115k/10k`) | `~15 mA / ~60–100 mA / ~0,5 A` | `I_max = 3 A` (`> 5×`), TISpice stabilní. `Zone 'L1'` stále `56,60 mm²` (`ESC-V3-05`). |
| `+3V3_ESC` | `U3` `NCP718xSN330` (`TSOT-23-5` LDO) | `10,0 V` (`V_max=24 V`) | `3,30 V ± 2 %` | `~25 mA / ~35–45 mA / ~80 mA` | Tepelně těsné: `P_D = 0,235–0,302 W`, `T_J ≈ 115–131 °C @ T_A=60 °C` JEDEC (`~110 °C` na 6L, `ESC-V3-06`). |
| `VB1..3` (`12×`) | `D7–D18` (`BAT46W`) + `12× 470 nF` | `+10V_DRV − 0,45 V` | `VS + ~9,3 V` (až `~26,1 V`) | Impulzní `Q_g = 132/175 nC` @ `24–48 kHz` | `V_BS_min_wc = 8,72 V` → rezerva **`+4,22 V`** nad UVLO (`4,5 V` max) (**PASS**). |

---

## 3. Počty nálezů (P0–P3) a stavů kontrol (PASS / FAIL / NEOVĚŘENO)

### 3.1 Počty nálezů podle závažnosti (dílčí audit `Dron_ESC` v3)
- **P0 (kritická):** **`0`** *(pokles ze `4` ve v2)*
- **P1 (vysoká):** **`1`** (`ESC-V3-01` — pokles ze `7` ve v2)
- **P2 (střední):** **`9`** (`ESC-V3-02` až `ESC-V3-10`)
- **P3 (nízká):** **`4`** (`ESC-V3-11` až `ESC-V3-14`)
- **Celkem:** **`14` nálezů** (`9` potvrzených, `5` rizik).

### 3.2 Surové výsledky ERC / DRC / `kicad-happy` (v2 vs v3)

| Kontrola | v2 (`26. 12.`) | v3 (`28. 12.`) | Stav v3 |
|---|---:|---:|---|
| **Standardní ERC** ([erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json)) | `0` *(9 ignore)* | **`0` err / `1` warn** *(5 ignore)* | **PASS** (`1× lib_symbol_mismatch` `U2`, protože pravidlo bylo nově zapnuto) |
| **Přísný ERC** ([erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json)) | `0` err / `30` warn | **`0` err / `30` warn** | **PASS** (`28× four_way_junction`, `1× U2`, `1× J1` filter) |
| **DRC + Parity + Refill** ([drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json)) | `7` err / `3` uncon / `165` warn / `1` parity | **`0` err / `0` uncon / `40` warn / `55` parity** | **PASS (elektr.) / P2 parity** (`34× track_not_centered_on_via`, `4× silk_over_copper`, `2× silk_overlap`; `54× ExclBOM` parity + `1× J1`) |
| **`cross_analysis.py`** ([cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json)) | `1` (`PS-002` GND split) | **`0`** | **PASS** |
| **`analyze_emc.py`** ([emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json)) | `2` err / `40` warn / `24` info (`66`) | **`2` err / `39` warn / `24` info (`65`)** | **P2 po filtraci FP** (`In1.Cu` `GP-004`, `MOTOR_*` a `SW-003` vyřazeny jako FP) |
| **`analyze_thermal.py`** ([thermal.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/thermal.json)) | `0` (SKIPPED) | **`0` (SKIPPED)** | **NEOVĚŘENO nástrojem** (chybí MPN/výkonová pole ve SCH; ověřeno analyticky) |

### 3.3 Souhrn stavů oblastí (`11` hodnocených oblastí: `6` PASS, `3` FAIL/P1-P2, `2` NEOVĚŘENO / delegováno)

| Oblast | Stav | Zdůvodnění |
|---|---|---|
| Schéma & přísný ERC (`260/260` pinů IC + `R4` `0,2m`) | **PASS** | `0` chyb v přísném ERC, `R4` aktualizován na `0,2m` Bourns `CSS2H-3920`, ERC pravidla v `.kicad_pro` zpřísněna. |
| Elektrické DRC & konektivita | **PASS** | `0` DRC chyb, `0` nezapojených, `0` `via_dangling`, `0` `isolated_copper`, `0` `courtyards_overlap`, `0` `cross_analysis`. |
| Výkonové prokovy, zóny & Varianta B `1 oz/1 oz` | **PASS** *(s podmínkou POFV)* | `23–25` via/fázi, `6×` Drain via-in-pad na `Q3/Q9/Q15/Q21` (`0,325 mm` B.Cu), `60× 0,8/0,4` vstupní GND via (`D6.2`: `4× ≤ 3 mm`), `1,50 mm` spokes + `Solid` `In1–In4`, `+BATT_IN3` (`733,7 mm²`), `.kicad_dru` `6L-1oz`. |
| Nový footprint & layout bočníku `R4` | **PASS** *(P3 pozn. pasta)* | 4 pady, `0,40 mm` mask dam, `0` via pod páskem, čistý Kelvin routing, rozměry odpovídají Bourns `CSS2H-3920`. Pasta je `62,41 %` (`-0,105`), ne `80,1 %`. |
| Mechanika (`R94`, `TP1/R22`, `H1–H4`) | **PASS** | `R94` `(200,85, 72,56)` `5,48 mm` od `H4` / `2,75 mm` od `MW4`; `TP1` čistý od `R22`. |
| Fiducialy `FID1–FID6` | **FAIL (P2)** | `FID2` mimo logo (`5,51 mm`), ale `FID1/3/4/5/6` mají zónu `0,60 mm` od okraje tečky (`1,10 mm` od středu < `1,5 mm`) a `FID2` je `3,69 mm` od okraje (`< 3,8 mm`). |
| Silkscreen & shoda času s `production/` | **FAIL (P1)** | Chybí `+`/`-` na obou stranách `J2` (`XT60`), chybí `M1–M4` (`MV1–4` skryté), chybí `1` u `J1`, stále `v1.0`; `.kicad_pcb` novější než `production/`. |
| Schéma↔PCB parita atributů | **FAIL (P2)** | `54× footprint_symbol_mismatch` (`Exclude from BOM` nastaveno jen na PCB, ne ve SCH). |
| Layout EMC, `U2` SW uzel, `U3` teplo, `D13/D14`, hrana PCB | **FAIL (P2)** | Přetrvávají nekritická P2 rizika (`GP-001` na `GATE_VL/WL`, `Zone 'L1' = 56,6 mm²`, `U3` teplo & EP via, `6` SMD `< 1 mm` obrysem, `D13/D14`). |
| Výrobní exporty (`production/`: Gerbery, BOM, CPL) | **NEOVĚŘENO zde** | Zpracovává `gerber-bom-v3` (zde zaznamenán jen starší timestamp `18:45:30` vs `.kicad_pcb` `18:48:51` a absence `+`/`-` v `.gto`/`.gbo`). |
| Živé výpočty Saturn PCB Toolkit V8.48 | **NEOVĚŘENO zde** | Zpracovává `saturn-v3` (zde uvedeny analytické výpočty pro `R4 = 0,20 mΩ` a kontrola rezervy). |

---

## 4. Tabulka nálezů v3 (dle `pcb-expert` §6)

| ID | Záv. | Typ | Refdes / Pin / Net / Vrstva / List / Pozice (mm) | Problém | Důkaz a zdroj | Mechanismus a dopad | Konkrétní oprava | Ověření po opravě | Stav |
|---|---|---|---|---|---|---|---|---|---|
| **ESC-V3-01** | **P1** | Potvrzeno | `J2` `(224,80, 50,30 / 62,30)`, `J1` `(175,60, 34,90)`, `MU1..MW4`, `F.SilkS` (`133,80, 55,80`), `B.SilkS` | V [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) (`18:48:51`) i v `production/gerbers/*.gto/*.gbo` (`18:45:28`) **chybí `+` a `-` u `J2` (`XT60`) na obou stranách** (`B.SilkS` má `0` textů, max X tahu v `.gbo` je `203,21 mm`), chybí `M1–M4`/`U,V,W` (navíc `MV1–MV4` mají `vis=False`), chybí `1` u `J1` Pin 1 a text na `F.SilkS` je stále `4-IN-1 ESC v1.0`. Navíc `.kicad_pcb` je o `3 min 20 s` novější než `production/`. | Přímá inspekce `gr_text` a `pcbnew.GetDrawings()` na `tmp_esc_v3/Dron_ESC.kicad_pcb` (`7` textů na `F.SilkS`, `0` na `B.SilkS`); souřadnicový scan `Dron_ESC-F_Silkscreen.gto` a `B_Silkscreen.gbo`. | Deska nemá elektronickou RPP — přepólování při ručním pájení XT60 pigtailu na neoznačené pady `J2` okamžitě zničí `D6`, `C14`, `U2`, MOSFETy i FC. Neaktuální `production/` porušuje pravidlo shody exportu se zdrojem. | Doplnit výrazné **`+`** (u `J2.1` `y≈50,3`) a **`-`** (u `J2.2` `y≈62,3`) na **`F.SilkS` i `B.SilkS`** (výška `≥ 2,0 mm`, tloušťka `≥ 0,25 mm`), doplnit `M1–M4`/`U,V,W` (zviditelnit `MV1–MV4`), doplnit `1` u `J1` Pin 1, přepsat `v1.0` → `v2.0`, uložit a **znovu vyexportovat kompletní `production/`**. | Kontrola `gr_text` na `F.SilkS`+`B.SilkS`, vizuální kontrola Gerberů `.gto`/`.gbo`, `DRC silk_over_copper = 0`, `mtime(production) > mtime(.kicad_pcb)`. | Otevřeno |
| **ESC-V3-02** | **P2** | Potvrzeno | `FID1` `(133,0, 48,5)`, `FID2` `(145,0, 70,5)`, `FID3` `(196,0, 53,0)` (`F.Cu`); `FID4` `(136,0, 43,5)`, `FID5` `(151,5, 76,5)`, `FID6` `(210,5, 50,5)` (`B.Cu`) | `FID1, FID3, FID4, FID5, FID6` (`Fiducial_1mm_Mask2mm`, `local_clr = 0,60 mm`) mají měděné zóny (`GND_F`/`GND_B`/`+BATT_IN`) jen **`0,60 mm`** od okraje `1,0 mm` měděného bodu (`1,10 mm` od středu, tj. `0,10 mm` za `2,0 mm` maskou — pod cílem `≥ 1,5 mm` keepout). `FID2` je **`3,69 mm`** od `Edge.Cuts` (`0,11 mm` pod cílem `3,80 mm`; od loga `G***` je ale bezpečně `5,51 mm`). | `pcbnew` audit (`esc_v3_part2.py`): `d_zone = 0,60 mm` (`1,10 mm` střed), `d_edge(FID2) = 3,69 mm`, `d_logo(FID2) = 5,51 mm`, `d_cu(tracks/pads/vias) = 1,80–2,76 mm`. | Měděná zóna těsně za okrajem `2,0 mm` masky snižuje optický kontrast kamery PnP stroje (zejména při toleranci registrace masky `±0,05–0,10 mm`). `FID2` `3,69 mm` od okraje je těsně na limitu `3,8 mm` pro upínací lištu (bez panelového rámu). | Zvětšit lokální clearance padu `FID1–FID6` z `0,60 mm` na **`1,00 mm`** (střed→zóna `1,50 mm`, prstenec `3,0 mm` bez mědi) a posunout `FID2` o `~0,3–0,5 mm` dovnitř od hrany (`≥ 3,8 mm`, např. `y = 70,0 mm`), případně přelít zóny. *(Alternativně u JLCPCB Standard PCBA přidává panelové okraje JLCPCB automaticky, nicméně `1,0 mm` zone clearance je doporučené.)* | `pcbnew` audit: `d_zone(střed) ≥ 1,50 mm`, `d_edge ≥ 3,80 mm`, kontrola `F/B.Cu` + `F/B.Mask` Gerberů. | Otevřeno |
| **ESC-V3-03** | **P2** | Potvrzeno | `54` dílů: `D3`, `16× 1 nF` (`C23..C85`), `J2`, `C14`, `12× MU1..MW4`, `23× TP1..TP23` (`.kicad_sch` vs `.kicad_pcb`) | **`54×` DRC `schematic_parity` varování `footprint_symbol_mismatch`**: `Exclude from BOM` (a `Exclude from Position Files`) je nastaveno na PCB footprintech, ale ve schématu `.kicad_sch` je stále `False`. | [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json) (`schematic_parity`: `54× footprint_symbol_mismatch`) + [sch.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/sch.json). | Při příštím spuštění `Update PCB from Schematic (F8)` s aktualizací atributů KiCad tichým přepsáním zruší vyloučení z BOM/CPL (riziko nežádoucího osazení `D3` či `16× 1 nF` v budoucí revizi). | Ve schématu označit `Exclude from BOM` (příp. přenést z PCB `Tools → Update Schematic from PCB` jen pro atributy) u `D3`, `16× 1 nF`, `J2`, `C14`, `MU1..MW4` a `TP1..TP23`. | `kicad-cli pcb drc --schematic-parity` → `0× footprint_symbol_mismatch`. | Otevřeno |
| **ESC-V3-04** | **P2** | Riziko | `/ESC3/GATE_VL` (`B.Cu/In2`, `15,40 mm`), `/ESC1/GATE_WL` (`F/In3/B`, `14,20 mm`), plus `9` signálních/gate sítí (`RP-001`) | Potvrzený EMC **`GP-001` [error]** na `/ESC3/GATE_VL` (`48,5 %` sousední GND, `80,3 %` GND+`+BATT`) a `/ESC1/GATE_WL` (`26,4 %` sousední GND, `83,0 %` GND+`+BATT`) + **`9× RP-001`** bez GND stitching via `≤ 1,0 mm` (`/ESC4/GATE_UL`, `/ESC_TLM_ALL`, `/ESC2/GATE_UL`, `/ESC4/BEMF_V`, `/CURR_SENSE`, `/DSH2`, `/ESC1/BEMF_V`, `/ESC1/GATE_UH`, `/ESC1/GATE_UL`). | [emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json) (`GP-001` ×2 error, `RP-001`); fyzické samplování sousedních zón v `pcbnew`. | LS gate stopy běží částečně po `B.Cu`/`In3.Cu` vedle `+BATT` (`In4.Cu`) a nad děravou `In2/In3` bez blízké GND via → vyšší indukčnost gate smyčky, zákmity (ringing) a EMI. | Přidat GND stitching via (`≤ 1,0–1,5 mm`) k přechodům gate, `/DSH2`, `/CURR_SENSE` a `/ESC_TLM_ALL`; `/ESC1/GATE_WL` a `/ESC3/GATE_VL` v budoucí revizi vést po `In2.Cu`/`F.Cu` nad spojitou `In1.Cu` GND. | Znovu spustit `analyze_emc.py` → `0` `GP-001` error; osciloskop na `V_GS` při oživení. | Otevřeno |
| **ESC-V3-05** | **P2** | Riziko | `U2` (`TPS54331D`, `B.Cu`), `Zone 'L1'` (`Net-(D2-K)`, `B.Cu`), `C1`, `C2`, `C3` | Plocha spínaného uzlu `PH` (`Zone 'L1'`) zůstává **`56,60 mm²`** (`> 25 mm²` práh EMC). Vstupní kondenzátory `C1` (`7,77 mm` od `U2.2`, `12,63 mm` od `U2.7`) a `C2` (`5,18 / 9,96 mm`) jsou vzdálené od `U2` (blízko `VIN` je jen `C3 = 10 nF` `2,78 mm`, ale `7,58 mm` od `U2.7`). | `pcbnew` zóny & vzdálenosti; [emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json) (`SW-001`); `pcb-expert` §4. | Velká plocha `PH` s rychlým `dv/dt` působí jako kapacitní zářič směrem k nadřazené desce `Dron` (`2,4 GHz` RX); delší horká smyčka zvyšuje zvlnění a ringing. | Zmenšit `Zone 'L1'` pod `25 mm²` a přisunout `C2`/`C3` k `U2.2`/`U2.7` v příští revizi; u tohoto prototypu **změřit `PH` ringing a ripple osciloskopem** při oživení. | Plocha `Zone 'L1' < 25 mm²`; osciloskopická kontrola `PH < 26 V`. | Otevřeno |
| **ESC-V3-06** | **P2** | Potvrzeno | `U3` (`NCP718xSN330`, `B.Cu`, `129,18, 61,26`), `U5/U7/U10/U12` EP (`Pad 25`), `U4/U6/U9/U11` EP (`Pad 33`) | `U3` (`TSOT-23-5`, `P_D = 0,24–0,30 W`, `R_θJA = 235 °C/W` JEDEC → `T_J ≈ 115–131 °C @ T_A=60 °C`, na 6L odhad `~110 °C`) nemá `Pin 4 (NC)` na `GND` a nejbližší GND via k `U3.2` je `3,03 mm`. Počet EP via u IC zůstal nízký: `U10` (`1`), `U5/U7` (`2`), `U12` (`3`); `U4/U9` (`1`), `U11` (`2`), `U6` (`6`). | `pcbnew` audit (`esc_v3_part2.py`); `NCP718/D Rev.11` Table 1 & Table 3. | Vyšší `T_J` LDO `U3` a budiče `U10` při uzavřeném krytu dronu. | Pro tento prototyp ověřit termokamerou (`T_case(U3) < 95 °C`); pro příští revizi spojit `U3.4 (NC)` s `GND` + `2–3` GND via `≤ 2 mm` a doplnit `4` EP via u `U5/7/10/12` a `U4/9/11`. | Termokamera při trvalé zátěži (`T_case < 95 °C`). | Otevřeno |
| **ESC-V3-07** | **P2** | Potvrzeno | `U3` (`0,68 mm`), `C85` (`0,74 mm`, DNP), `R105` (`0,74 mm`), `C1` (`0,75 mm`), `C9` (`0,86 mm`), `C7` (`0,89 mm`) — vše `B.Cu` u `Edge.Cuts` | `6` SMD součástek má obrys/courtyard `< 1,0 mm` od `Edge.Cuts` (`0,68–0,89 mm`; měděné pady jsou ale `≥ 1,01 mm` od hrany). | `pcbnew` bbox & pad-to-edge audit (`esc_v3_part2.py`); `pcb-expert` §3.9 (`SMD ≥ 1 mm`). | Riziko mechanického poškození/prasknutí MLCC (`C1, C7, C9`) při nešetrné depanelizaci (V-score by zde bylo nepřípustné). | Objednat s **frézovaným okrajem (routing)** — žádné V-score podél levé/spodní hrany; při osazení/manipulaci vizuálně zkontrolovat `C1, C7, C9, U3`. V příští revizi posunout `≥ 1,0 mm` obrysem. | Kontrola objednávky (frézování, ne V-score) a vizuální kontrola MLCC. | Otevřeno |
| **ESC-V3-08** | **P2** | Riziko | `D13` (`F.Cu`, `162,92, 57,86`), `D14` (`B.Cu`, `169,45, 64,05`) | Bootstrap dioda `D13` je na opačné straně (`F.Cu`) oproti `U10`/`C63` (`B.Cu`, `4,27 mm`, `1` via); `D14` vede `12,65 mm` přes `2` via v `In3.Cu` (`D7–D12, D15–D18` jsou čisté `3,1–6,2 mm`, `0` via). | `pcbnew` audit `D7–D18` (`esc_v3_part2.py`). | Mírně vyšší indukčnost nabíjecí cesty `C65` (`ESC3` fáze V) → možné zákmity na `VB2`. | Změřit `VB2` u `U10.17` osciloskopem při oživení; v příští revizi přesunout `D13` na `B.Cu` a přiblížit `D14` k `C65`. | Osciloskop `VB2` (`V_BS ≈ 8,5–9,5 V` bez špiček `> 28 V`). | Otevřeno |
| **ESC-V3-09** | **P2** | Riziko | `Q1–Q24` (`BSC028N06LS3`), `U5/U7/U10/U12` (`FD6288Q`), `24× R_G = 10 Ω` | `BSC028N06LS3` (`Q_g = 132/175 nC`) s `R_G = 10 Ω` vypíná `~350–660 ns`, zatímco HW dead-time `FD6288Q` je jen `100–200 ns`. | `BSC028N06LS3_Datasheet.pdf` p. 3; `FD6288Q_Datasheet.pdf` p. 11–12. | Riziko částečného shoot-through při příliš agresivním dead-time v AM32. | V AM32 nastavit konzervativní SW dead-time (**`≥ 500 ns` / `≥ 40–60`**) a **povinně ověřit `V_GS(HS)` vs `V_GS(LS)` osciloskopem bez zátěže**. | Osciloskop: `0` překryv hran, reálný dead-time `> 300 ns`. | Otevřeno (SW/test) |
| **ESC-V3-10** | **P2** | Riziko | `U4/U6/U9/U11` (`STM32G071KBU6N` piny `17, 18, 22, 23`); `R4` (`0,20 mΩ`) + `U1` (`INA139`) + `R5` (`100 kΩ`) | 1) `STM32G071KBU6N` vyžaduje v AM32 (`HARDWARE_GROUP_G0_G` + `N_VARIANT`) aktivaci `PA11_RMP`/`PA12_RMP` (piny 22/23) a `UCPD1_STROBE` (`PA8`/`PB15`). 2) Změna `R4` na **`0,20 mΩ`** snižuje přenos `INA139` na **`20,0 mV/A`** (`165 A` @ `3,30 V`) → v Betaflightu je nutné nastavit **`ibata_scale = 200`** (ne `250`) a `V_OS` (`0,2 / 1,5 mV`) dává nulovou chybu `±1,0 A` typ / `±7,5 A` max. | `STM32G071KBU6N` `DS12232 Rev.5` p. 46–48; `INA139` `SBOS181F`; výpočet v §6. | Bez `PA11/12_RMP` nebudou budit fáze V/W HS; se starým `ibata_scale = 250` bude telemetrie proudu podměřovat o `20 %`. | Ověřit AM32 target (`PA11/12_RMP` + `UCPD1_STROBE`), v Betaflightu nastavit **`ibata_scale = 200`**, `resource MOTOR 1 C07` / `resource MOTOR 2 C06` (akceptovaný remap `/DSH1↔/DSH2`) a zkalibrovat offset proudu. | Kontrola 6 PWM výstupů osciloskopem + kalibrace proudu proti klešťovému ampérmetru. | Otevřeno (FW) |
| **ESC-V3-11** | **P3** | Potvrzeno | `R4` (`HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`, `B.Cu`, `195,15, 54,75`), [Dron_ESC-B_Paste.gbp](file:///C:/Users/matya/Desktop/Dron_ESC/production/gerbers/Dron_ESC-B_Paste.gbp) | Popis footprintu uvádí „`80% solder paste`“, ale `solder_paste_margin_ratio = -0,105` v KiCadu zmenšuje **každou stranu o `10,5 %`** (`×0,79` v ose X i Y) → skutečná plocha pasty v `B_Paste.gbp` (`ADD35`: `2,133×3,318 mm`, `ADD36`: `2,133×0,790 mm`) je **`62,41 %`** (pro `80,1 %` by bylo třeba `-0,0525`). | Přímé měření apertur `ADD35`/`ADD36` v `Dron_ESC-B_Paste.gbp` vs pady `2,70×4,20` a `2,70×1,00 mm`. | Pro velký 3920 12W bočník je `62,4 %` pasty stále v běžném přijatelném okně `60–80 %` (omezuje solder voids a nadzvedávání; area ratio `ADD36` pro `0,12 mm` šablonu je `~2,40 >> 0,66`), jde tedy jen o nesoulad se zamýšleným popisem. | Ponechat `62,4 %` pro prototyp (nebo změnit na `-0,0525` pro `80,1 %` při příští úpravě footprintu) a aktualizovat text popisu footprintu. | Kontrola `B_Paste.gbp` apertur a rentgen/vizuální kontrola pájeného spoje `R4`. | Otevřeno |
| **ESC-V3-12** | **P3** | Potvrzeno | `34×` stopy (`30× GND`, `2× /ESC1/MOTOR_U`, `1× +BATT`, `1× /ESC4/MOTOR_W`); `U4/U6/U9/U11` silk vs `C17/C34/C52/C70` | `34×` DRC `track_not_centered_on_via` (nárůst z `9` ve v2 po přidání nových GND/fázových prokovů) + `6×` zbývajících silkscreen varování (`4× silk_over_copper` `0,000–0,043 mm` a `2× silk_overlap` na rohu obrysu MCU `U4/U6/U9/U11` u blokovacích kondenzátorů). | [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json) (`34× track_not_centered_on_via`, `4× silk_over_copper`, `2× silk_overlap`). | Elektricky neškodné (`JLCPCB` automaticky ořízne silkscreen nad maskou `U4/U6/U9/U11`); čistě kosmetická záležitost. | Volitelně při opravě `ESC-V3-01` zarovnat dotčené segmenty na středy via a zkrátit rohy silkscreenu u `U4/U6/U9/U11`. | DRC `warnings = 0`. | Otevřeno |
| **ESC-V3-13** | **P3** | Potvrzeno | `U2` (`TPS54331D`), `J1` (`Conn_01x08`), `28× four_way_junction`, [Dron_ESC.kicad_pro](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pro) | `1×` standardní ERC `lib_symbol_mismatch` (`U2`), `1×` DRC parity / strict ERC `footprint_filters_mismatch` (`J1`), `28× four_way_junction` (strict ERC) a `5` nekritických ignorovaných ERC pravidel. | [erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json), [erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json), [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json). | Elektricky neškodné; pouze čistota ERC/DRC reportů. | Volitelně aktualizovat symbol `U2` z knihovny (po kontrole pinoutu). | Standardní ERC = `0` varování. | Otevřeno |
| **ESC-V3-14** | **P3** | Potvrzeno | `~Dron_ESC.*.lck`; `Net-(U1-+)`/`Net-(U1--)`; `.kicad_pcb` stackup metadata | Přítomné lockfiles otevřeného KiCadu; lehká asymetrie Kelvin páru `R4` (`7,13 mm / 0 via` vs `8,69 mm / 2 via`, min clearance `0,237 mm` k `R5.1`); v `.kicad_pcb` stackupu je `copper_finish "None"`, `filling no`, `capping no` (musí se zadat ve formuláři JLCPCB). | Inventura složky; `esc_v3_details.py`. | Pro `f_c ≈ 8 Hz` je `1,56 mm` rozdíl délek Kelvin páru bez vlivu. Zapomenutí volby **ENIG + POFV + 1 oz inner** ve formuláři JLCPCB by však způsobilo vadu pájení `Q3/Q9/Q15/Q21` (otevřené via-in-pad) nebo `0,5 oz` vnitřní měď! | Zavřít KiCad před archivací; při objednávce na JLCPCB explicitně zkontrolovat **6L, 1,6 mm, 1 oz outer / 1 oz inner, ENIG, POFV (epoxy filled & capped)**. | Kontrola souhrnu objednávky JLCPCB před platbou. | Otevřeno |

---

## 5. Podrobná kontrola po blocích

### 5.1 Schéma, ERC a změna `R4` (`0,20 mΩ` Bourns `CSS2H-3920R-L200FE`)
- **Standardní ERC** ([erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json)): **`0` chyb, `1` varování** (`U2` `lib_symbol_mismatch` — nově viditelné po zpřísnění pravidel v `.kicad_pro`, kde klesl počet ignorovaných pravidel z `9` na `5`).
- **Přísný ERC** ([erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json)): **`0` chyb, `30` varování** (`28× four_way_junction`, `1× U2`, `1× J1` filter) — beze změny oproti v2, bez jediné elektrické chyby.
- **Pin-by-pin integrita:** Beze změny proti ověřené v2 baseline (`260/260` pinů klíčových IC `U1–U12`, `D7–D18`, `J1`, `J2` PASS); nově ověřen **`R4`** (`Value = 0.2m`, `FP = HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`): `Pad 1 = +BATT_IN`, `Pad 2 = Net-(U1-+) → U1.3 (VIN+)`, `Pad 3 = Net-(U1--) → U1.4 (VIN-)`, `Pad 4 = +BATT` — 100 % správná polarita Kelvin sense.
- **Akceptovaný remap `/DSH1↔/DSH2` na `J1`:** `J1.3 = /DSH2`, `J1.4 = /DSH1` — potvrzeno jako záměrné SW/kabelové řešení (`resource MOTOR 1 C07`, `resource MOTOR 2 C06`).

### 5.2 Footprint a layout nového bočníku `R4` (`HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`)
- **Geometrie vs datasheet Bourns `CSS2H-3920`:** Tělo `10,04 ± 0,30 × 5,20 (+0,30/−0,20) mm`, doporučený vnější rozpon padů `11,00 mm`, šířka padu `2,70 mm`. Custom footprint má vnější rozpon **`11,00 mm`** (`-5,50` až `+5,50`), šířku padů **`2,70 mm`**, vnitřní mezeru **`5,60 mm`** (`-2,80` až `+2,80`), celkovou výšku `5,60 mm` (`4,20 + 0,40 + 1,00 mm`, tj. `+0,20 mm` fillet na každou stranu) → **PASS**.
- **Mask dam a prokovy pod páskem:** Mezi `Pad 1↔2` a `Pad 4↔3` je přesná měděná mezera **`0,400 mm`** (**PASS** pro zelený solder mask dam JLCPCB). Pod odporovým páskem (`|along| < 2,80 mm`, `|perp| < 2,80 mm`) je přesně **`0` prokovů** (**PASS**).
- **Kelvin sense & pasta:** `Net-(U1-+)` (`7,13 mm`, `0` via, `B.Cu`, `w=0,20 mm`, min pad clearance `0,550 mm`), `Net-(U1--)` (`8,69 mm`, `2` via přes `F.Cu`, `w=0,20 mm`, min pad clearance `0,237 mm` k `R5.1`) — oba čistě připojené na Kelvin pady `2`/`3`. Skutečná pasta v `Dron_ESC-B_Paste.gbp` je **`62,41 %`** (`solder_paste_margin_ratio = -0,105` → `0,79²`), nikoli `80,1 %` (`ESC-V3-11`, P3).

### 5.3 Silové cesty, prokovy, zóny a Varianta B (`1 oz` / `1 oz`)
- **Konektivita & DRC:** `0` chyb, `0` nezapojených (`R5.1`, `R1.1`, `R19.2` opraveny), `0` `clearance` (všech `6×` B.Cu z v2 opraveno), `0` `via_dangling`, `0` `isolated_copper`.
- **Šířky stop pro Variantu B (`1 oz` outer / `1 oz` inner):** `F.Cu` (`100× 0,15 mm`, `629× 0,20 mm`, `165× 0,75–0,762 mm`), `B.Cu` (`120× 0,15 mm`, `581× 0,20 mm`, `495× 0,75–1,0 mm`), `In2.Cu` (`297× 0,20 mm`, `14× 0,30 mm`), `In3.Cu` (`123× 0,20 mm`, `50× 0,30 mm`, `45× 0,50 mm`), `In1.Cu` a `In4.Cu` **`0` stop**. Pro JLCPCB 6L `1 oz` (`0,09 mm` limit) má `0,15 mm` rezervu **`+67 %` — PASS**.
- **Fázové prokovy (`ESC1–4`):**
  - `ESC1`: U `24`, V `25`, W `24` (`0,60/0,30 mm`)
  - `ESC2`: U `24`, V `23`, W `25` (`0,60/0,30 mm`)
  - `ESC3`: U `24`, V `25`, W `24` (`0,60/0,30 mm`)
  - `ESC4`: U `24`, V `25`, W `23` (`0,60/0,30 mm`)
  - Nárůst z `8–10` ve v2 na **`23–25` via/fázi** (**PASS**).
- **MOSFETy `Q1–Q24`:**
  - `Q3`, `Q9`, `Q15`, `Q21` (`F.Cu` střední HS): každý má **`6×` (`0,60/0,30 mm`) Drain (`+BATT`) via-in-pad**, ověřený minimální odstup na `B.Cu` = **`0,325 mm`** (k `Q4.5`, `Q10.5`, `Q16.5`, `Q22.1`) — **PASS** (vyžaduje POFV!).
  - `Q4/Q10/Q16/Q22/Q24` (`B.Cu` LS): Source (`GND`) via `≤ 3 mm` / `≤ 5 mm` = `Q4: 4/15`, `Q10: 8/15`, `Q16: 3/18`, `Q22: 8/18`, `Q24: 7/15` (`min_d = 0,85 mm`; všechny 12 LS FETy mají `2–6` GND via `≤ 2,5 mm`) — **PASS**.
- **Vstupní sekce (`J2`, `C14`, `D6`, `R4`):**
  - `60×` **`0,80/0,40 mm`** GND via v zóně `GND_NOTR`: `J2.2` `34× ≤ 10 mm` (`4,20 mm`), `C14.2` `14× ≤ 5 mm` (`2,87 mm`), **`D6.2` (`SMCJ18A`) `4× ≤ 3 mm` / `27× ≤ 5 mm` / `60× ≤ 10 mm` (`2,52 mm`)** — splňuje `pcb-expert` §4 (`≥ 2` GND via `≤ 3 mm` od TVS)!
  - Zóna `GND_NOTR` (`F.Cu` `247,11 mm²`, `B.Cu` `252,24 mm²`, `prio=41`, `conn=1`) má **`1,50 mm` thermal spokes** (oproti `0,50 mm` u `GND_F`/`GND_B`), zatímco vnitřní `In1.Cu` (`GND_IN`), `In2.Cu` (`GND_IN2`), `In3.Cu` (`GND_IN3`) a `In4.Cu` (`+BATT_IN2`) jsou **`Solid` (`conn=2`)**!
  - `R4.1` (`+BATT_IN`): `28× ≤ 5 mm` / `36× ≤ 10 mm` (`90` via celkem); `R4.4` (`+BATT`): `38× ≤ 5 mm` / `60× ≤ 10 mm` / `95× ≤ 15 mm` (`173` via celkem).
- **Přehled měděných zón napříč 6 vrstvami (vůči skutečné ploše `Edge.Cuts = 4300,86 mm²`):**
  - `F.Cu`: `GND = 1466,67 mm²` (`34,1 %`), `+BATT = 519,20 mm²` (`12,1 %`), `+BATT_IN = 278,10 mm²` (`6,5 %`)
  - **`In1.Cu`**: `GND_IN = 3639,45 mm²` (**`84,6 %`**, **`1` spojitý polygon, `0` stop**)
  - `In2.Cu`: `GND_IN2 = 2749,43 mm²` (`63,9 %`, `17` poly), `+BATT_IN = 284,78 mm²` (`6,6 %`)
  - **`In3.Cu`**: **`+BATT_IN3 = 733,66 mm²` (`17,1 %`, `5` poly, `Solid`)**, `GND_IN3 = 2073,17 mm²` (`48,2 %`, `30` poly), `+BATT_IN = 277,48 mm²` (`6,5 %`)
  - **`In4.Cu`**: `+BATT_IN2 = 3532,70 mm²` (**`82,1 %`**, **`1` spojitý polygon, `0` stop**)
  - `B.Cu`: `GND = 1397,66 mm²` (`32,5 %`), `+BATT = 121,93 mm²` (`2,8 %`), `+BATT_IN = 288,16 mm²` (`6,7 %`), `Zone 'L1'` (`Net-(D2-K)`) = `56,60 mm²`.

### 5.4 EMC analýza ([emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json)) — fyzická filtrace falešně pozitivních nálezů

| Pravidlo v `emc.json` | Počet | Fyzické ověření na PCB v3 | Klasifikace |
|---|---:|---|---|
| `GP-004` (`In1.Cu` `50 %`, `In2` `41 %`, `In3` `29 %`, `F/B` `18/17 %`) | `5` warn | Nástroj dělí plochou přesahující zóny; skutečné pokrytí vůči `Edge.Cuts` (`4300,86 mm²`) je **`In1.Cu = 84,6 %` (`1` polygon, `0` stop)** — vzorově čistá GND rovina! `In2.Cu = 63,9 %` (`> 60 %`), `In3.Cu = 48,2 %` GND + `17,1 %` `+BATT` + `6,5 %` `+BATT_IN` (`71,8 %` celkem). | **FALEŠNĚ POZITIVNÍ pro `In1.Cu` (vyřazeno)** |
| `GP-001` (`MOTOR_*`) & `RP-001` (`MOTOR_*`) | `4` + `12` | Vysokoproudé fázové plochy a `23–25×` silových fázových prokovů — nepotřebují signálovou GND stitching via `≤ 1 mm`. | **FALEŠNĚ POZITIVNÍ (vyřazeno)** |
| `SW-003` (`U2`, `L1`, `C3`) | `1` info | Kolineární trojúhelník `< 1 mm²` (artefakt heuristiky; reálnou plochu `PH` řeší `ESC-V3-05`). | **FALEŠNĚ POZITIVNÍ (vyřazeno)** |
| `GP-001` [error] (`/ESC3/GATE_VL`, `/ESC1/GATE_WL`) | `2` err | Fyzicky ověřeno: `/ESC3/GATE_VL` (`15,40 mm`): `48,5 %` adj GND / `80,3 %` GND+`+BATT`; `/ESC1/GATE_WL` (`14,20 mm`): `26,4 %` adj GND / `83,0 %` GND+`+BATT`. | **REÁLNÉ RIZIKO (P2 — `ESC-V3-04`)** |
| `GP-001` [warn] + `RP-001` (signály & gate) | `11` + `9` | `/ESC4/GATE_UL`, `/ESC_TLM_ALL`, `/ESC2/GATE_UL`, `/ESC4/BEMF_V`, `/CURR_SENSE`, `/DSH2`, `/ESC1/BEMF_V`, `/ESC1/GATE_UH`, `/ESC1/GATE_UL` bez GND stitching via `≤ 1 mm`. | **REÁLNÉ RIZIKO (P2 — `ESC-V3-04`)** |
| `SW-001` (`U2` harmonické `570 kHz`) | `1` warn + `2` info | Spolu s potvrzenou `Zone 'L1' = 56,60 mm²` (`> 25 mm²`) a vzdáleností `C1`/`C2`. | **REÁLNÉ RIZIKO (P2 — `ESC-V3-05`)** |
| `IO-001` / `IO-002` / `EE-001` / `EE-002` | `17` info | Motor pady bez ESD, `J1` 1 GND pin, rezonance dutiny — informativní. | **INFORMATIVNÍ** |

### 5.5 Mechanika, fiducialy `FID1–FID6`, silkscreen a pravidla
- **Mechanika (`R94`, `TP1`, `R22`):** `R94` nově na `(200,85, 72,56)` → `5,48 mm` od středu `H4` (mimo M3 podložku) a `2,75 mm` okraj–okraj od `MW4` (**PASS**). `TP1` na `(169,05, 38,05)` → `3,30 mm` od `R22`, `courtyards_overlap = 0` (**PASS**).
- **Fiducialy `FID1–FID6`:** Všech 6 má `Fiducial:Fiducial_1mm_Mask2mm` (`1,00 mm` Cu, `2,00 mm` mask, `BoardOnly=True`, `ExclBOM=True`, `ExclPos=True`):
  - `FID1` (`F.Cu`, `133,00, 48,50`): `d_edge = 6,40 mm`, `d_cu = 2,74 mm`, **`d_zone = 0,60 mm` (`1,10 mm` od středu)**
  - `FID2` (`F.Cu`, `145,00, 70,50`): **`d_edge = 3,69 mm`** (`< 3,8 mm`), `d_cu = 2,76 mm`, `d_zone = 2,49 mm`, **`d_logo = 5,51 mm` (čisté od `G***`)**
  - `FID3` (`F.Cu`, `196,00, 53,00`): `d_edge = 15,10 mm`, `d_cu = 2,73 mm`, **`d_zone = 0,60 mm`**
  - `FID4` (`B.Cu`, `136,00, 43,50`): `d_edge = 4,20 mm`, `d_cu = 2,61 mm`, **`d_zone = 0,60 mm`**
  - `FID5` (`B.Cu`, `151,50, 76,50`): `d_edge = 4,80 mm`, `d_cu = 1,80 mm (H3)`, **`d_zone = 0,60 mm`**
  - `FID6` (`B.Cu`, `210,50, 50,50`): `d_edge = 6,20 mm`, `d_cu = 2,59 mm`, **`d_zone = 0,60 mm`**
- **Silkscreen:** DRC kolize vyčištěny z `154` na **`6`** (`4× silk_over_copper`, `2× silk_overlap` na rozích `U4/U6/U9/U11`), **ale kritické popisky (`+`/`-` oboustranně u `J2`, `M1–M4`, `1` u `J1`, `v2.0`) chybí v `.kicad_pcb` i v Gerberech** (`ESC-V3-01`, P1).

---

## 6. Analytické výpočty a rezervy (doplněk k `saturn-v3`)

*Pozn.: Živé výpočty Saturn PCB Toolkit V8.48 pro Variant B `1 oz/1 oz` (`23–25` via, `0,8/0,4` via, `In3+In4` `+BATT`) jsou v `saturn_v3_calcs.md` / `CALCULATIONS_RAW.csv`. Níže jsou klíčové analytické výpočty specifické pro novou v3 revizi (`R4 = 0,20 mΩ` a mechanické/paste kontroly).*

| Výpočet | Vzorec a vstupy | Výsledek | Limit / cíl | Rezerva & stav |
|---|---|---|---|---|
| Bočník `R4` (`0,20 mΩ`, Bourns `CSS2H-3920R-L200FE`) ztráta | `P = I² · R_shunt` (`R = 0,20 mΩ ± 1 %`) | `60 A → 0,72 W`; `100 A → 2,00 W`; **`120 A → 2,88 W`**; `140 A → 3,92 W` | `12 W @ 70 °C` / `5 W @ 130 °C` | **`4,17×`** @ `70 °C` (`1,74×` @ `130 °C`) — **PASS** |
| Přenos `INA139` (`U1`) + `R5 = 100 kΩ` | `V_OUT = I · 0,20 mΩ · (100k / 1k)` | **`20,0 mV/A`** (`2,40 V @ 120 A`; **`3,30 V @ 165 A`**); **`ibata_scale = 200`** | ADC `0–3,30 V` (`165 A` FS) | **PASS** (nutno změnit `ibata_scale` z `250` na **`200`**) |
| Nulová chyba `INA139` z `V_OS` při `0,20 mΩ` | `I_err = V_OS / R_shunt` (`V_OS = 0,2 mV` typ / `1,5 mV` max, `INA139` DS) | **`±1,0 A` typ / `±7,5 A` max** | Přijatelná pro 4S ESC | **MARGINAL / P2** (nutná SW kalibrace offsetu) |
| Skutečná plocha pasty `R4` (`solder_paste_margin_ratio = -0,105`) | `A_p / A_cu = (1 + 2·(-0,105))²` (ověřeno v `B_Paste.gbp` `ADD35`/`ADD36`) | **`62,41 %`** (`2,133×3,318` vs `2,70×4,20`; `2,133×0,790` vs `2,70×1,00`), stencil AR `≈ 2,40` (`t=0,12 mm`) | `60–80 %` pro power shunt; `AR > 0,66` | **PASS** (P3 nesoulad s textem „80 %“) |
| `U3` (`NCP718xSN330`, `10 → 3,3 V`) teplo | `P_D = (10−3,3)·I`, `R_θJA = 235 °C/W` (JEDEC) / `~165 °C/W` (6L odhad) | `35–45 mA → 0,235–0,302 W`; `T_J@60 °C = 115–131 °C` (6L `~100–110 °C`) | `T_J ≤ 125 °C` op (`150 °C` abs) | **MARGINAL / P2** (`ESC-V3-06`) |
| `0,15 mm` stopy na `F.Cu`/`B.Cu` (Varianta B `1 oz`) | JLCPCB 6L `1 oz` min. `0,09 mm` | `0,15 mm` (`100` F.Cu + `120` B.Cu) | `≥ 0,09 mm` | **`+67 %` rezerva — PASS** |

---

## 7. Výrobní data a plán prvního oživení (DFT)

- **Výrobní parametry JLCPCB Standard PCBA (Varianta B):** **6 vrstev, `1,6 mm`, FR4 TG155+, `1 oz` vnější / `1 oz` vnitřní měď, ENIG, POFV (epoxy-filled & capped via-in-pad — povinné kvůli `24×` Drain via-in-pad na `Q3/Q9/Q15/Q21`!), frézovaný obrys (ne V-score kvůli 6 SMD `< 1 mm` obrysem)**, oboustranné osazení SMD mimo DNP (`D3`, `16× 1 nF`) a ruční THT (`J2`, `C14`). Po opravě `ESC-V3-01` je nutné znovu vyexportovat kompletní `production/`.
- **Plán prvního oživení *(fyzické testy NEBYLY provedeny)*:**
  1. **Vizuální & mikroskopická kontrola** po PCBA + ručním připájení `J2` (`XT60` pigtail — zkontrolovat polaritu proti `+`/`-`!) a `C14` (`1000 µF` polarita!). *STOP:* jakýkoli můstek, otočená dioda `D7–D18` či obrácený `C14`.
  2. **Ohmmetr proti `GND` bez napětí:** `+BATT_IN`, `+BATT`, `+10V_DRV`, `+3V3_ESC`, `12×` `MU1..MW4` proti `GND` i `+BATT`. *Očekáváno:* `> 1 kΩ` (fáze `> 10 kΩ`). *STOP:* `< 50 Ω`.
  3. **První zapnutí z lab. zdroje (`14,8 V`, limit `150 mA` / smoke stopper, bez motorů):** klidový odběr `25–60 mA`, `+10V_DRV = 10,0 V ± 2 %`, `+3V3_ESC = 3,30 V ± 2 %`, svit `D4`/`D5`, termokamera `< 65 °C`. *STOP:* proud v limitu nebo bod `> 75 °C`.
  4. **Flash AM32 (`HARDWARE_GROUP_G0_G` + `N_VARIANT`)** přes SWD na `U4/U6/U9/U11`: ověřit `PA11_RMP`/`PA12_RMP`, `UCPD1_STROBE`, `TARGET_VOLTAGE_DIVIDER = 110`, vypnout `30ms Telemetry`, nastavit SW dead-time `≥ 500 ns`.
  5. **Osciloskop (bez zátěže / 1 motor, limit `1 A`):** ověřit `V_GS(HS)` vs `V_GS(LS)` (`0` překryv, dead-time `> 300 ns`), `VBx` (`8,5–9,5 V` nad `VSx`, zvláště `U10.17` přes `D14`), `U2` `PH` (`< 26 V`). *STOP:* shoot-through nebo `V_BS < 6,5 V`.
  6. **Propojení `FC J1 ↔ ESC J1`:** propípat přímý kabel `1→1`, v Betaflightu nastavit **`ibata_scale = 200`**, `vbat_scale = 66`, **`resource MOTOR 1 C07`**, **`resource MOTOR 2 C06`**, otestovat motory bez vrtulí.
  7. **Postupná zátěž (`10 → 20 → 30–35 A`/fázi) + termokamera:** sledovat `R4`, `Q1–Q24`, fázové via, `J2`, `U3` (*STOP:* kterýkoli bod `> 100 °C` nebo `T_case(U3) > 95 °C`).

---

## 8. Prioritní seznam zbývajících oprav a postup opakované kontroly

1. **[P1 — POVINNÉ PŘED OBJEDNÁVKOU (`ESC-V3-01`)]** V [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) doplnit výrazné **`+` / `-`** u `J2` na **`F.SilkS` i `B.SilkS`** (`≥ 2,0 mm`, `th ≥ 0,25 mm`), doplnit `M1–M4`/`U,V,W` (zviditelnit `MV1–MV4`), doplnit `1` u `J1` Pin 1, přepsat `v1.0` → `v2.0` a vyčistit `6×` zbývajících silk kolizí u `U4/U6/U9/U11`.
2. **[P2 — DOPORUČENÉ PŘED EXPORTEM (`ESC-V3-02`, `ESC-V3-03`)]** Zvětšit lokální clearance `FID1–FID6` z `0,60` na `1,00 mm` + posunout `FID2` o `≥ 0,2 mm` od hrany (`≥ 3,8 mm`) a přelít zóny (`B`); synchronizovat atribut `Exclude from BOM` u `54` dílů do schématu.
3. **[EXPORT & RE-VERIFY]** Uložit, zavřít KiCad, přegenerovat kompletní `production/` (`Gerbery`, `ZIP`, `BOM`, `CPL`), a ověřit na dočasné kopii `DRC = 0 err / 0 uncon / 0 silk / 0 parity` + `analyze_gerbers.py` (přítomnost `+`/`-` na obou stranách `J2`).

---

## 9. Použité a nedostupné nástroje

- **Skutečně spuštěné nástroje (vše na dočasné kopii `tmp_esc_v3`):**
  - `KiCad 10.0.1 CLI` (`kicad-cli sch erc` → [erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json), [erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json); `kicad-cli pcb drc --severity-all --all-track-errors --schematic-parity --refill-zones` → [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json)).
  - `KiCad 10.0.1 Python (pcbnew)` — přímá verifikace stackupu, padů `R4`, `0` via pod odporovým páskem, `23–25` fázových via, `Q3/Q9/Q15/Q21` `0,325 mm` B.Cu clearance, `Q4/10/16/22/24` & `J2/C14/D6` GND via, zón `F.Cu–B.Cu`, `R94`/`TP1`/`FID1–FID6`, silkscreenu a fyzického pokrytí pro EMC.
  - `kicad-happy`: `analyze_schematic.py` ([sch.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/sch.json)), `analyze_pcb.py --full` ([pcb.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/pcb.json)), `analyze_emc.py` ([emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json)), `analyze_thermal.py` ([thermal.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/thermal.json) — SKIPPED), `cross_analysis.py` ([cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json)).
  - Webová verifikace rozměrů a specifikací Bourns `CSS2H-3920R-L200FE` (`12 W @ 70 °C`, `5 W @ 130 °C`, `10,04 × 5,20 mm`, doporučený land pattern `11,00 mm` outer / `2,70 mm` pad).
- **Nedostupné / delegované nástroje:**
  - `pcb-toolkit.exe` — není nainstalován na tomto PC.
  - `Saturn PCB Toolkit V8.48` a `analyze_gerbers.py` / BOM-CPL audit — delegováno v rámci v3 auditu na `saturn-v3` a `gerber-bom-v3`.

---

## 10. Předpoklady a omezení

- Cílová specifikace: 4S LiPo (`16,8 V` max), `56 × 42 mm` M3, Varianta B JLCPCB 6L **`1 oz` outer / `1 oz` inner**, Standard PCBA (oboustranně, **POFV**), ruční THT `J2`/`C14`, akceptovaný SW remap `/DSH1↔/DSH2`.
- Tento soubor pokrývá schéma, PCB, ERC, DRC a EMC (`esc-v3`); konečný celkový verdikt desky `Dron_ESC` v3 vydá `verifier-v3` po spojení se zjištěními `gerber-bom-v3` a `saturn-v3`.
- Tepelné výpočty (`T_J`) jsou analytické odhady bez 3D FEM simulace; EMC audit identifikuje rizika a nenahrazuje laboratorní měření.
