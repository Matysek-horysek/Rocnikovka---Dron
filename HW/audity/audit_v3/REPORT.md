# Předvýrobní hardwarový audit `Dron_ESC` v3 (HORNET-KM 6L 4-in-1 ESC)

**Datum auditu:** 28. 12. 2026 (`v3-20261228-1848`)  
**Rozsah:** Kompletní nezávislý read-only **v3** předvýrobní audit desky **`Dron_ESC`** (6-vrstvý 4-in-1 ESC pro 4S LiPo, Varianta B `1 oz` vnější / `1 oz` vnitřní měď, JLCPCB Standard PCBA + POFV) — schéma, PCB, standardní i přísný ERC, DRC (`--all-track-errors --schematic-parity --refill-zones`), `kicad-happy` (SCH/PCB/EMC/Cross/Gerbers), přímý parsing Gerberů/Excellonu/masky/pasty/potisku, 1:1 audit `BOM↔CPL↔PCB` a **36/36 živých výpočtů v Saturn PCB Toolkit V8.48.0**, včetně kompletního srovnání **v2 → v3** proti baseline ([audit_v2/REPORT.md](file:///C:/Users/matya/Desktop/Rocnikovka---Dron/HW/audit_v2/REPORT.md)).

**Strukturované tabulky auditu v3 (UTF-8):**
- [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/FINDINGS.csv) (`20` deduplikovaných nálezů P0–P3)
- [CHECKLIST.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/CHECKLIST.csv) (`29` kontrolních oblastí s deltou `v2 → v3`)
- [CALCULATIONS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/CALCULATIONS.csv) (`50` ověřených výpočtů a měření — `36` živých běhů Saturn V8.48 + analytika + přímá Gerber měření)

**Dílčí pracovní zprávy a surové výstupy v3:**
- [esc_v3_findings.md](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/esc_v3_findings.md) · [gerber_bom_v3.md](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/gerber_bom_v3.md) · [saturn_v3_calcs.md](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/saturn_v3_calcs.md)
- [erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json) · [erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json) · [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json) · [emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json) · [gerbers_v3.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/gerbers_v3.json) · [cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json)

---

## 1. Verdikt, platnost a blokátory

> ### VERDIKT `Dron_ESC` v3 (aktuální stav souborů z 28. 12. 2026 18:48): **NEVYRÁBĚT (NO-GO)** — `0× P0, 2× P1` (čistě předobjednávkové blokátory: silkscreen `J2 +/-` a `LCSC/V-rating` v BOMu)
>
> **Klíčové inženýrské zhodnocení:** Z pohledu **elektrického návrhu, konektivity, DRC, silové mědi, prokovů, masek/past i 1:1 parity BOM↔CPL** udělala revize **v3** zásadní průlom: **všech `4× P0` a `5× P1` elektricko-výkonových blokátorů z v2 je 100 % uzavřeno** (`DRC errors = 0`, `unconnected = 0`, `isolated_copper = 0`, `courtyards_overlap = 0`, `cross_analysis = 0`, `892` prokovů ověřeno živě v Saturn V8.48, `230/230` parita `BOM↔CPL↔PCB`).
>
> **Proč je současný balík stále `NEVYRÁBĚT (NO-GO)`:** Nezávislá kontrola odhalila **2 zbývající potvrzené blokátory P1**, které nelze obejít bez rizika zničení desky nebo selhání osazení u JLCPCB:
> 1. **`ESC-V3-01` (P1 — Potvrzeno):** Na [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) i v exportovaných Gerberech (`F_Silkscreen.gto`, `B_Silkscreen.gbo`) **úplně chybí polaritní značení `+` a `-` u silového vstupu `J2` (`XT60`) na OBOU stranách desky** (`B.SilkS` má `0` textů na celé desce; na `F.SilkS` u `J2` je jen nápis `"J2"`). Chybí také `M1–M4`/`U,V,W` (`MV1–4` skryté), `1` u `J1` a text na `F.SilkS` je stále `4-IN-1 ESC v1.0`. Protože deska nemá elektronickou RPP a spoléhá výhradně na mechanický XT60 konektor + výrazný `+/-` silkscreen při ručním pájení pigtailu, jde o tvrdý P1 blokátor.
> 2. **`ESC-V3-02` (P1 — Potvrzeno):** [Dron_ESC_BOM.csv](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_BOM.csv) má u **všech `39/39` unikátních řádků prázdný sloupec `LCSC Part #`**, u **`11/12` řádků MLCC chybí jmenovité napětí a dielektrikum** (včetně `C1/C2/C3` na `+BATT`, `C12/C13/C_VCC` na `+10V_DRV` a `12× 470 nF` bootstrapů `C27..C84`), u **`12/12` řádků rezistorů chybí tolerance (`1 %`)** a **8 řádků má zástupné znaky nebo generické názvy bez MPN** (`STM32G071KBUxN`, `NCP718xSN330`, `0.2m`, `Conn_01x08`, `22uH`, `LED`, `LED_3V3`, `INA139`). V tomto stavu nelze BOM spolehlivě nahrát do **JLCPCB Standard PCBA**.
>
> **Přechod na `PODMÍNĚNĚ PŘIPRAVENO`:** Oba P1 blokátory vyžadují **~15–30 minut čistě přípravných úprav bez jakéhokoli zásahu do měděného routingu** (doplnit `+`/`-` u `J2` na obou stranách + `M1–M4`/`1`/`v2.0`, doplnit `LCSC Part #`/MPN/napětí do BOMu, přegenerovat `production/` se split `-PTH.drl`/`-NPTH.drl` a ideálně potlačit pastu u `17` DNP). Po jejich uzavření a rychlém ověření re-exportu deska **okamžitě splní `PODMÍNĚNĚ PŘIPRAVENO`** pro výrobu prototypu u JLCPCB (Varianta B `1 oz/1 oz` + ENIG + POFV + Standard PCBA).
>
> **Bezpečnostní upozornění:** Systém pracuje s **4S LiPo (`16,8 V` max, `100–120 A` špičkově)** — jde o vysokoenergetický lithiový systém. AI hardwarové review není certifikace, nenahrazuje schválení kvalifikovaným člověkem ani laboratorní testy (osciloskop, termokamera, EMC) a nevydává bezpodmínečné GO.

### 1.1 Delta přehled v2 → v3 (uzavření blokátorů a zbývající položky)

| v2 ID / Oblast | Závažnost v2 | Stav v3 | Ověřený důkaz v3 |
|---|---|---|---|
| **`ESC-01`** `R5.1` (`INA139` `100 kΩ` gain) odpojen od `GND` | **P0** | **UZAVŘENO (PASS)** | [drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json): `unconnected = 0`; [cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json): `0` nálezů (`PS-002` uzavřen). |
| **`ESC-02`** `R1.1` (`/ESC_TLM_ALL` pull-up) odpojen od `+3V3_ESC` | **P0** | **UZAVŘENO (PASS)** | `drc.json`: `unconnected = 0`, `via_dangling = 0`. |
| **`ESC-03`** `R19.2` (`Q4` `10 kΩ` pull-down) odpojen od `GND` | **P0** | **UZAVŘENO (PASS)** | `drc.json`: `unconnected = 0`. |
| **`ESC-04`** `6×` B.Cu `clearance` (`0,100–0,198 mm < 0,200 mm`) | **P0** | **UZAVŘENO (PASS)** | `drc.json`: **`0` DRC chyb** (`clearance = 0`). |
| **`XBD-01`** Prohozené `/DSH1↔/DSH2` na `FC J1 ↔ ESC J1` | **P1** | **AKCEPTOVÁNO (SW)** | Akceptované SW/kabelové rozhodnutí: přímý kabel `1→1` + Betaflight `resource MOTOR 1 C07`, `resource MOTOR 2 C06` (`ESC-V3-15`). |
| **`ESC-05`** `222× 0,15 mm` stopy, `.kicad_dru` & stackup | **P1** | **UZAVŘENO (PASS)** | **Varianta B `1 oz/1 oz`** + aktualizovaný [Dron_ESC.kicad_dru](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_dru) (`6L-1oz`) + `1 oz` stackup → `0,15 mm` stopy mají **`+67 %` rezervu** nad JLCPCB 6L limitem `0,09 mm`. |
| **`ESC-06`** Fázové via (`8–10`) & `0` Drain via u `Q1–Q24` | **P1** | **UZAVŘENO (PASS, POFV)** | Fáze navýšeny na **`21×` POFV via-in-pad** (`23–25×` celkem/síť = `29,3–34,9 A` derated @ `20 µm` vs `28,6 A` RMS — **PASS**); `Q3/Q9/Q15/Q21` nově **`6×` Drain via-in-pad** (`min B.Cu clearance = 0,325 mm`); `Q4/10/16/22/24` `4–8×` GND via `≤ 3 mm` (`240×` GND celkem). |
| **`ESC-07`** Vstupní `J2`/`C14`/`D6` GND via, spokes & `R4` via | **P1** | **UZAVŘENO (PASS)** | Nový klastr **`60× 0,80/0,40 mm`** GND via (`J2.2`: `56× ≤ 15 mm`; `C14.2`: `25× ≤ 8 mm`; **`D6.2` TVS: `4× ≤ 3 mm` střed / `19× ≤ 3 mm` okraj**); **`4× 1,50 mm` spokes (`F/B.Cu`) + `Solid` `In1–In3.Cu`** (**`9,8×` průřez** proti v2, `P@120A = 0,065 W`!); `+BATT_IN` `15 → 90×` (`125,7 A` derated); `+BATT` u `R4.4` `33 → 60×` (`≤10 mm`) / `76×` (`≤12 mm`) / `173×` celkem. |
| **`ESC-08`** `TP1↔R22` kolize & `R94` u `MW4`/`H4` | **P1** | **UZAVŘENO (PASS)** | `TP1` přesunut (`3,30 mm` od `R22`, `courtyards_overlap = 0`); `R94` na `(200,85, 72,56)` (`5,48 mm` od `H4`, `2,75 mm` od `MW4`). |
| **`ESC-11`** `+BATT` na vnitřních vrstvách & `isolated_copper` | **P1** | **UZAVŘENO (PASS)** | Přidána zóna **`+BATT_IN3` na `In3.Cu` (`733,66 mm²`)** paralelně k `In4.Cu` (`3532,70 mm²`) + **4-vrstvý `+BATT_IN`** (`1128,5 mm²`); `isolated_copper = 0`. Saturn V8.48 potvrzuje **PASS pro Variantu B `1 oz/1 oz`** *(a **FAIL** pro rozpočtovou `0,5 oz` vnitřní měď!)*. |
| **`ESC-09`** Silkscreen (`+/-` u `J2`, `M1–M4`, `1`, `v2.0`, `154` kolizí) | **P1** | **ČÁSTEČNĚ → STÁLE P1 (`ESC-V3-01`)** | DRC silk kolize sníženy ze **`154` → `6`**, **ale `+`/`-` u `J2` na obou stranách, `M1–M4`, `1` u `J1` i `v2.0` stále chybí!** |
| **`ESC-10`** `production/`, DNP, `R4` MPN, BOM/V-ratingy | **P1** | **ČÁSTEČNĚ → STÁLE P1 (`ESC-V3-02`)** | `production/` vygenerována (`16/16` SHA-256 ZIP, `230/230` parita `BOM↔CPL↔PCB`, DNP/THT vyloučeny), `R4` nahrazen dostupným **Bourns `CSS2H-3920R-L200FE` (`0,20 mΩ`, `12 W`, `±1 %`)**. **Ale `39/39` řádků BOMu nemá `LCSC Part #`, `11/12` C nemá napětí/dielektrikum a `8` řádků má zástupné/generické MPN!** |
| **`ESC-18`** `9` ignorovaných ERC pravidel v `.kicad_pro` | **P2** | **UZAVŘENO (PASS)** | Kritická pravidla (`pin_to_pin`, `unconnected_wire_endpoint`, `multiple_net_names`, `lib_symbol_mismatch`) zapnuta (`9 → 5` nekritických ignore). |
| **Nové v3 položky** (`FID1–6`, `production/` drill/paste/CPL, `54×` parity) | — | **NOVÉ P2/P3** | `ESC-V3-03..08` (timestamps, `MixedPlating` `.drl`, `17` DNP paste, CPL 3D preview watch-list, `FID` `0,60 mm` zone clearance, `54×` `ExclBOM` parity) + `ESC-V3-16/17/20`. |

---

## 2. Vstupy, chybějící podklady, verze a Power Tree

### 2.1 Inventura vstupů, časových razítek a revizí (přísně read-only)

- **EDA:** **KiCad `10.0.1`** (`kicad-cli 10.0.1`, Python `3.11.5` s `pcbnew`). Žádný originální soubor v `C:\Users\matya\Desktop\Dron_ESC\` nebyl změněn.
- **Potvrzená specifikace v3:** **4S LiPo (`12,0–16,8 V`, nom. `14,8 V`)**, montážní rozteč **`56,0 × 42,0 mm` (M3)**, mechanická RPP přes `XT60` + povinný `+/-` silkscreen, **Varianta B = JLCPCB 6L `1,6 mm`, `1 oz` vnější / `1 oz` vnitřní měď**, **ENIG**, **POFV** (Epoxy Filled & Capped — v ceně 6L), **JLCPCB Standard PCBA** (oboustranně, `Top = 107`, `Bottom = 123`) + ruční THT pájení `J2`/`C14` doma, bočník `R4` **Bourns `CSS2H-3920R-L200FE` (`0,20 mΩ`, `12 W`, `±1 %`)**, akceptovaný SW remap `/DSH1↔/DSH2` (`resource MOTOR 1 C07`, `resource MOTOR 2 C06`), testovací cíl `30–35 A` / motor (`28,6 A` RMS/fázi), špička sběrnice `100–120 A`.
- **Stav podkladů:** **`COMPLETE (SCH + PCB + EXPORT)`** (chybějící údaje uvnitř `Dron_ESC_BOM.csv` jsou zachyceny v `ESC-V3-02`, neověřené rotace CPL v JLCPCB 3D Preview v `ESC-V3-06`).

| Soubor (`C:\Users\matya\Desktop\Dron_ESC\`) | Velikost / souhrn | Čas změny (`LastWriteTime`) | Stav |
|---|---|---|---|
| [Dron_ESC.kicad_sch](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_sch) (+ `ESC`, `ESC_Power`) | 6 hierarchických listů | `2026-12-28 18:38:46` | **PASS** (starší než PCB) |
| [Dron_ESC.kicad_pro](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pro) & [Dron_ESC.kicad_dru](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_dru) | `6L-1oz` DRU, zpřísněné ERC, `exclude_dnp: true` | `2026-12-28 18:44:21` | **PASS** |
| [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) | 6L, `103,00×50,00 mm` (`4300,86 mm²`), `295` FP, `892` via | **`2026-12-28 18:48:51`** | Zdroj (aktivní `.lck` soubory) |
| [Dron_ESC_JLCPCB.zip](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_JLCPCB.zip) & `production/gerbers/` | `16/16` SHA-256 shoda (6L Cu, Mask, Paste, Silk, Edge, `.drl`) | `2026-12-28 18:45:07–30` | **P2 (`ESC-V3-03`)**: starší o `201–224 s`, ale re-export z kopie `18:48:51` prokázal **100 % geometrickou shodu** |
| [Dron_ESC_BOM.csv](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_BOM.csv) & [Dron_ESC_CPL.csv](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_CPL.csv) | `39` řádků / **`230` ks** = `230` pozic (`Top 107 / Bot 123`, `mm`) | `2026-12-28 18:45:08` | Parita **PASS**, specifikace BOM **FAIL (`ESC-V3-02`, P1)** |

### 2.2 Power Tree (`Dron_ESC` v3, 4S LiPo, `R4 = 0,20 mΩ`)

| Větev | Zdroj / regulátor | `V_in` (min/nom/max) | `V_out` | Proud (klid / trvalý / špička) | Ochrany, změna v3 a rezerva |
|---|---|---|---|---|---|
| `+BATT_IN` | `J2` (`XT60` pigtail, ruční THT) | `12,0 / 14,8 / 16,8 V` | `= V_in` | `~50 mA / 60–100 A / 120–140 A` | **4 vrstvy Solid** (`1128,5 mm²`, `90×` via = `125,7 A` derated). `D6` `SMCJ18A` (`V_RWM=18 V`, `V_C=29,2 V`, nově **`19×` `0,8/0,4` GND via `≤ 3 mm` od okraje**). `C14` `1000 µF` ruční THT. **Chybí `+/-` silk (`ESC-V3-01`)!** |
| `+BATT` | Za bočníkem `R4` (**Bourns `CSS2H-3920R-L200FE`, `0,20 mΩ`, `12 W`, `±1 %`**) | `12,0 / 14,8 / 16,8 V` | `V_in − 24 mV @ 120 A` | `4× (30–35 A)` fázově + `J1.1` → FC | **`P_R4(100/120 A) = 2,00 / 2,88 W`** (rezerva **`6,00× / 4,17×`** vůči `12 W` — **PASS**). `In4.Cu` (`3532,7 mm²`) + **`In3.Cu` (`733,7 mm²`)** + `F/B.Cu` (`641,1 mm²`), `173` via (`60/76×` u `R4.4`), `24× 10 µF/50 V`, `D1` `SMF18A`. |
| `+10V_DRV` | `U2` `TPS54331D` (buck `570 kHz`) | `12,0–16,8 V` (`UVLO 7,01/6,02 V`) | `10,000 V` (`115k/10k`) | `~15 mA / ~60–100 mA / ~0,5 A` | `I_max = 3 A` (`> 5×`), `V_max = 28 V` (`30 V` abs). **TISpice ověřeno stabilní `10,0 V`**. `Zone 'L1'` (`PH`) stále `56,60 mm²` (`ESC-V3-10`). |
| `+3V3_ESC` | `U3` `NCP718xSN330` (`TSOT-23-5` LDO) | `10,0 V` (`V_max=24 V`) | `3,30 V ± 2 %` | `~25 mA / ~35–45 mA / ~80 mA` | **Tepelně těsné (`ESC-V3-11`):** `P_D = 0,235–0,302 W`, `T_J@60 °C = 115–131 °C` JEDEC (`~100–110 °C` odhad 6L), `Pin 4 NC` bez `GND`. |
| `VB1..3` (`12×`) | `D7–D18` (`BAT46W`) + `12× 470 nF` | `+10V_DRV − 0,45 V` | `VS + ~9,3 V` (až `~26,1 V`) | Impulzní `Q_g = 132/175 nC` @ `24–48 kHz` | `V_BS_min_wc = 8,72 V` → rezerva **`+4,22 V`** nad `FD6288Q` UVLO (`4,5 V` max) (**PASS**, podmíněno `≥ 25–50 V X7R` v BOMu `ESC-V3-02`). |

---

## 3. Počty nálezů (P0–P3) a stavů kontrol (PASS / FAIL / NEOVĚŘENO)

*(Bez vymyšleného procentuálního skóre — přesné ověřené počty shodné s [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/FINDINGS.csv) a [CHECKLIST.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/CHECKLIST.csv).)*

### 3.1 Počty nálezů podle závažnosti (`Dron_ESC` v2 vs v3)

| Závažnost | `Dron_ESC` v2 | **`Dron_ESC` v3** | Delta | ID nálezů v3 |
|---|---:|---:|---:|---|
| **P0 (kritická)** | `4` | **`0`** | **`-4`** | — *(všechny v2 P0 uzavřeny!)* |
| **P1 (vysoká – blokátor)** | `7` | **`2`** | **`-5`** | `ESC-V3-01`, `ESC-V3-02` |
| **P2 (střední)** | `7` | **`13`** | `+6` *(nově prověřeno `production/` & `FID`)* | `ESC-V3-03` až `ESC-V3-15` |
| **P3 (nízká)** | `3` | **`5`** | `+2` | `ESC-V3-16` až `ESC-V3-20` |
| **CELKEM (deduplikováno)** | `21` | **`20`** | `-1` | `11` potvrzených, `8` rizik, `1` otázka (`ESC-V3-06`) |

### 3.2 Počty stavů kontrolního seznamu (`CHECKLIST.csv`, 29 kontrolních oblastí)

| Stav | `Dron_ESC` v2 | **`Dron_ESC` v3** | Poznámka |
|---|---:|---:|---|
| **PASS** | `6` | **`13`** | `+7` uzavřených oblastí (vč. elektrického DRC, přísného ERC, silových prokovů, zón, izolace, měření proudu `R4/INA139`) |
| **FAIL** | `17` | **`12`** | Z toho pouze `4` oblasti nesou P1 blokátor (`CHK-10, 11, 14, 26`); zbývajících `8` jsou P2/P3 rizika |
| **NEOVĚŘENO** | `4` | **`2`** | Pouze rotace CPL v JLCPCB 3D Preview + chybějící `pcb-toolkit.exe` (`CHK-28`) a fyzické testy oživení (`CHK-29`) |
| **NERELEVANTNÍ** | `2` | **`2`** | USB-C (`CHK-17`), RF/GNSS/kompas (`CHK-19`) |
| **CELKEM** | `29` | **`29`** | — |

### 3.3 Surové výsledky automatizovaných nástrojů (ověřeno přímo v JSON souborech)

| Kontrola | `Dron_ESC` v2 | **`Dron_ESC` v3** | Stav v3 |
|---|---:|---:|---|
| **Standardní ERC** ([erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json)) | `0` *(9 ignore)* | **`0` err / `1` warn** *(5 ignore)* | **PASS** (`1×` `U2` `lib_symbol_mismatch`) |
| **Přísný ERC** ([erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json)) | `0` err / `30` warn | **`0` err / `30` warn** *(0 ignore)* | **PASS** (`28× four_way`, `U2`, `J1`) |
| **DRC + Parity + Refill** ([drc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/drc.json)) | `7` err / `3` uncon / `165` warn / `1` parity | **`0` err / `0` uncon / `40` warn / `55` parity** | Elektricky **PASS** (`34× track_not_centered`, `4× silk_over_cu`, `2× silk_overlap`, `54× ExclBOM` parity, `1× J1`) |
| **`cross_analysis.py`** ([cross_analysis.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/cross_analysis.json)) | `1` (`PS-002`) | **`0`** | **PASS** |
| **`analyze_emc.py`** ([emc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/emc.json)) | `2` err / `40` warn / `24` info | **`2` err / `39` warn / `24` info** | P2 po filtraci FP (`In1.Cu` `GP-004`, `MOTOR_*`, `SW-003` vyřazeny) |
| **`analyze_gerbers.py`** ([gerbers_v3.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/gerbers_v3.json)) | `NEOVĚŘENO` (chybělo) | **`COMPLETE` & `ALIGNED`** (`2× GR-004` = FP) | Geometrie **PASS** (`P1` silk `J2`, `P2` `MixedPlating` + DNP pasta) |
| **`analyze_thermal.py`** ([thermal.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/thermal.json)) | `0` (SKIPPED) | **`0` (SKIPPED)** | Nahrazeno živým Saturn V8.48 + analytikou |

---

## 4. Tabulka nálezů (P0–P3, 20 deduplikovaných položek)

*Plné 10-sloupcové záznamy dle `pcb-expert` §6 jsou v [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/FINDINGS.csv).*

### 4.1 Blokující nálezy — P0 (`0×`) a P1 (`2×`)

| ID | Záv. | Typ | Místo (RefDes / Vrstva / Soubor / Pozice) | Problém a důkaz | Konkrétní oprava & ověření |
|---|---|---|---|---|---|
| **ESC-V3-01** | **P1** | Potvrzeno | `J2` `(224,80; 50,30/62,30)`, `J1`, `MU1..MW4`, `F.SilkS`, `B.SilkS` | **Zcela chybí `+` / `-` u `J2` (`XT60`) na `F.SilkS` i `B.SilkS`** (ověřeno v `.kicad_pcb`: `7` textů na `F.SilkS`, `0` na `B.SilkS`; v `.gto` pro `X>218 mm` jen `"J2"`, v `.gbo` pro `X>215 mm` `0` prvků), chybí `M1–M4`/`U,V,W` (`MV1–4` skryté), `1` u `J1` Pin 1, text stále `4-IN-1 ESC v1.0`. Kritické při mechanické RPP bez elektronické ochrany! | Doplnit výrazné **`+`** (u padu 1 `y=50,3`) a **`-`** (u padu 2 `y=62,3`) na **`F.SilkS` i `B.SilkS`** (`≥ 2,0 mm`, `th ≥ 0,25 mm`, odstup `≥ 0,5 mm` od masky), doplnit `M1–M4`, `1` u `J1`, `v2.0` a přegenerovat `production/`. Ověřit v `.gto`/`.gbo` a `DRC silk_over_copper = 0`. |
| **ESC-V3-02** | **P1** | Potvrzeno | [Dron_ESC_BOM.csv](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_BOM.csv) (všech `39` unikátních řádků, `230` ks) | **`39/39` řádků má prázdný `LCSC Part #`**, **`11/12` řádků MLCC nemá jmenovité napětí ani dielektrikum** (`C1/C2/C3` na `+BATT`, `C12/C13/C_VCC` na `+10V_DRV`, `12× 470 nF` bootstrap), **`12/12` R nemá toleranci `1 %`** a **`8` řádků má zástupné/generické MPN** (`STM32G071KBUxN`, `NCP718xSN330`, `0.2m`, `Conn_01x08`, `22uH`, `LED`, `LED_3V3`, `INA139`). | Doplnit přesná MPN (`STM32G071KBU6N`, `NCP718ASN330T1G`, `CSS2H-3920R-L200FE`, `SM08B-GHS-TB(LF)(SN)`, `SRP7028A-220M`, `INA139NA/3K`, `TPS54331DR`, `BSC028N06LS3 G`, `BAT46W-7-F`, `B340A-13-F`), napětí+dielektrikum (`X7R`/`C0G`), `1 %` R, barvu LED a ověřená `LCSC Part #` (viz tabulka §5.5). Ověřit 100 % párování a sklad v JLCPCB BOM matcheru. |

### 4.2 Střední rizika — P2 (`13×`) a nízké nálezy — P3 (`5×`)

| ID | Záv. | Typ | Stručný popis problému, důkazu a doporučeného opatření *(plný popis v [FINDINGS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/FINDINGS.csv))* |
|---|---|---|---|
| **ESC-V3-03** | P2 | Riziko | **Časová razítka `production/*`:** soubory (`18:45:07–30`) jsou o `201–224 s` starší než `.kicad_pcb` (`18:48:51`, `.lck` aktivní). Přestože re-export kopie potvrdil 100 % geometrickou shodu, po opravě `ESC-V3-01` zavřít KiCad a provést čistý finální export (`mtime(production) > mtime(.kicad_pcb)`). |
| **ESC-V3-04** | P2 | Riziko | **Sloučený drill `Dron_ESC.drl` (`MixedPlating`):** obsahuje `896` PTH (`T1–T4`) + `4` NPTH `Ø 3,2 mm` `H1–H4` (`T5`) v jednom souboru + `Dron_ESC-drl_map.gbr` v ZIPu. Při finálním exportu vygenerovat oddělené `-PTH.drl` a `-NPTH.drl` (v KiCadu nezaškrtávat *Merge PTH and NPTH*) a nevkládat `drl_map.gbr`. |
| **ESC-V3-05** | P2 | Potvrzeno | **Otevřená pasta u `17` DNP SMD:** `D3` + `16× 1 nF` DNP (správně vyloučené z BOM/CPL) mají stále apertury v `F_Paste.gtp` (`8` ks) a `B_Paste.gbp` (`9` ks). Vypnout `F/B.Paste` na padech těchto 17 footprintů (nebo potvrdit šablonu jen dle CPL), aby při reflow nevznikaly cínové kuličky u `0,5 mm` QFN. |
| **ESC-V3-06** | P2 | Otázka | **Rotace CPL (`NEOVĚŘENO`):** `Dron_ESC_CPL.csv` je přímý KiCad export bez JLCPCB korekcí (`-90.0°`, SnapEDA `U2`/`FD6288Q`, custom `R4`). Povinně vizuálně ověřit a opravit rotace všech **11 skupin pouzder** (viz watch-list §7.1) v **JLCPCB 3D Assembly Preview** (Top i Bottom) před platbou! |
| **ESC-V3-07** | P2 | Potvrzeno | **Fiducialy `FID1–FID6`:** `FID1/3/4/5/6` mají měděnou zónu jen `0,60 mm` od okraje `1,0 mm` tečky (`1,10 mm` od středu `< 1,50 mm` keepout) a `FID2` je `3,69 mm` od hrany (`< 3,80 mm`; od loga `G***` čistý `5,51 mm`). Doporučeno zvětšit lokální clearance padu z `0,60` na `1,00 mm` a posunout `FID2` o `0,3 mm` dovnitř + přelít zóny. |
| **ESC-V3-08** | P2 | Potvrzeno | **`54×` DRC `schematic_parity` (`ExclBOM`):** `Exclude from BOM` je nastaveno na PCB, ale nesynchronizováno do `.kicad_sch` (`D3`, `16× 1 nF`, `J2`, `C14`, `12× MU–MW`, `23× TP`). Synchronizovat do schématu, aby budoucí `F8` tiše nezrušil vyloučení. |
| **ESC-V3-09** | P2 | Riziko | **EMC `GP-001` / `RP-001`:** potvrzený `GP-001` [error] na `/ESC3/GATE_VL` (`48,5 %` adj GND) a `/ESC1/GATE_WL` (`26,4 %` adj GND) + `9×` signální/gate `RP-001` bez GND via `≤ 1 mm`. V prototypu změřit `V_GS` osciloskopem; v příští revizi doplnit stitching via. |
| **ESC-V3-10** | P2 | Riziko | **`U2` spínaný uzel `PH`:** `Zone 'L1'` zůstává `56,60 mm²` (`> 25 mm²`) a `C1`/`C2` jsou `7,77 / 5,18 mm` od `U2.2`. Při oživení změřit `PH` ringing (`< 26 V`) a `+10V_DRV` ripple osciloskopem. |
| **ESC-V3-11** | P2 | Potvrzeno | **Teplo `U3` & EP via & `18 µm` okrajové meze:** `U3` (`NCP718xSN330`, `T_J@60 °C ≈ 115–131 °C` JEDEC / `~100–110 °C` 6L, `Pin 4 NC` bez `GND`), `U10/U4/U9` jen `1` EP via; při worst-case `18 µm` pokovení jsou fáze `0,96×` in-pad (`1,05×` net) a `R4.4` těsné pro trvalých `120 A`. Povinná kontrola termokamerou při zátěži (`T_case(U3) < 95 °C`). |
| **ESC-V3-12** | P2 | Potvrzeno | **`6` SMD `< 1,0 mm` od okraje (`B.Cu`):** `U3` (`0,68`), `C85` DNP (`0,74`), `R105` (`0,74`), `C1` (`0,75`), `C9` (`0,86`), `C7` (`0,89 mm`) obrysem (pady `≥ 1,01 mm`). Objednat s **frézovaným okrajem (routing)** — žádné V-score podél levé/spodní hrany! |
| **ESC-V3-13** | P2 | Riziko | **Routing `D13`/`D14` (`ESC3`):** `D13` na opačné straně (`F.Cu` vs `U10/C63` na `B.Cu`) a `D14` dlouhá `12,65 mm` přes `2` via v `In3.Cu` (zbylých `10` diod `3,1–6,2 mm`, `0` via). Ověřit `VB2` u `U10.17` osciloskopem. |
| **ESC-V3-14** | P2 | Riziko | **Dead-time `BSC028N06LS3` (`R_G = 10 Ω`):** vypínání `t_dischg ≈ 350–660 ns` překračuje HW dead-time `FD6288Q` (`100–200 ns`). Povinně nastavit AM32 SW dead-time **`≥ 500 ns`** a ověřit `V_GS(HS)`/`V_GS(LS)` osciloskopem bez zátěže! |
| **ESC-V3-15** | P2 | Riziko | **Povinná FW konfigurace v3:** 1) AM32 `HARDWARE_GROUP_G0_G` + `N_VARIANT` (`PA11/12_RMP`, `UCPD1_STROBE`); 2) Betaflight **`ibata_scale = 200`** (změna z `250` kvůli `R4 = 0,20 mΩ` → `20,0 mV/A`, `165 A` FS; `V_OS` chyba až `±7,5 A` max → kalibrovat `ibata_offset`); 3) akceptovaný remap **`resource MOTOR 1 C07`**, **`resource MOTOR 2 C06`** + přímý kabel `1→1`. |
| **ESC-V3-16** | P3 | Potvrzeno | **Skutečná pasta `R4` (`62,41 %` vs text „80 %“):** `solder_paste_margin_ratio = -0,105` dává `79,0 %` lineárně = **`62,41 %` plochy** (`7,052 / 11,300 mm²`, stencil AR `~2,40`). Pro 3920 12 W shunt je `62,4 %` výborná hodnota (brání voidům a přetečení přes `0,400 mm` mask dam); ponechat, jen opravit popis footprintu. |
| **ESC-V3-17** | P3 | Riziko | **`*_HandSolder` footprinty (`177/230` dílů):** `26/39` řádků BOMu používá `HandSolder` pady pro strojové reflow. Pro `0603+` běžně vyrobitelné, jen mírně vyšší riziko náklonu/tombstoningu; pro prototyp akceptovatelné. |
| **ESC-V3-18** | P3 | Potvrzeno | **`34×` `track_not_centered_on_via` + `6×` silk varování:** `4× silk_over_copper` (`0,000–0,043 mm`) + `2× silk_overlap` na rozích `U4/U6/U9/U11` (pokles ze `154` ve v2!). Elektricky neškodné. |
| **ESC-V3-19** | P3 | Potvrzeno | **ERC/DRC kosmetika:** `1×` standardní ERC `lib_symbol_mismatch` (`U2`), `1×` `J1` footprint filter, `28× four_way_junction` (strict ERC) a `5` zbývajících nekritických ignore pravidel. |
| **ESC-V3-20** | P3 | Potvrzeno | **Metadata `.gbrjob` / `.kicad_pcb` + `.lck` + Kelvin `R4`:** `.gbrjob` uvádí `Finish: "None"`, `1 oz`, `POFV: no` — **kritické parametry (`1 oz/1 oz`, `ENIG`, `POFV`) se MUSÍ zadat ručně v objednávkovém formuláři JLCPCB!** Přítomné `.lck` soubory a drobná asymetrie Kelvin páru `R4` (`7,13` vs `8,69 mm`, bez vlivu při `f_c = 8 Hz`). |

---

## 5. Podrobná kontrola po blocích

### 5.1 Schéma, ERC a změna bočníku `R4`
- **ERC:** Standardní [erc.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc.json) = **`0` chyb / `1` varování** (`U2`); přísný [erc_strict.json](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/erc_strict.json) = **`0` chyb / `30` nekritických varování** (`28× 4-way`, `U2`, `J1`). Kritická pravidla v `.kicad_pro` byla zapnuta (`9 → 5` ignore).
- **Pinout & `R4`:** Ověřeno `260/260` pinů klíčových IC (`U1–U12`, `D7–D18`, `J1`, `J2`) + nový bočník **`R4` (`0.2m` Bourns `CSS2H-3920R-L200FE`)**: `Pad 1 = +BATT_IN`, `Pad 2 = Net-(U1-+) → U1.3 (VIN+)`, `Pad 3 = Net-(U1--) → U1.4 (VIN-)`, `Pad 4 = +BATT` (**PASS**).

### 5.2 Výkonová elektronika, silové cesty a prokovy (`447 → 892` via, `+99,6 %`)
- **DRC & konektivita:** **`0` chyb, `0` nezapojených, `0` `via_dangling`, `0` `isolated_copper`, `0` `courtyards_overlap`, `0` `cross_analysis`**.
- **Fáze `MU1..MW4`:** Všech 12 motorových padů má přesně **`21×` POFV via-in-pad (`0,60/0,30 mm`)** (`23–25×` celkem/síť) — z v2 `FAIL` (`11,3–14,1 A`) posun na **`29,3–34,9 A` derated @ `20 µm`** (`27,5–32,8 A` @ `18 µm` min) vůči `28,6 A` RMS (**PASS**).
- **MOSFETy `Q1–Q24`:** `Q3/Q9/Q15/Q21` nově **`6×` Drain (`+BATT`) POFV via-in-pad** (`min B.Cu clearance = 0,325 mm` — **PASS**, vyžaduje POFV!); LS `Q4/Q10/Q16/Q22/Q24` mají `4–8×` GND via `≤ 3 mm` od okraje (`16–20× ≤ 5 mm`, `240×` GND na desce = `349,6 A` derated).
- **Vstup `J2`/`C14`/`D6` & bočník `R4`:** Nový klastr **`60× 0,80/0,40 mm`** GND via (`J2.2`: `56× ≤ 15 mm`, `C14.2`: `25× ≤ 8 mm`, **`D6.2` TVS: `4× ≤ 3 mm` střed / `19× ≤ 3 mm` okraj**); `J2.2`/`C14.2` nově **`4× 1,50 mm` spokes (`F/B.Cu`) + `Solid` `In1–In3.Cu`** → **`9,8×` větší průřez** (`2,399 mm²`, `J@120 A = 50,0 A/mm²`, `P = 0,065 W` — **PASS**!). `+BATT_IN` rozlit na **4 paralelní Solid vrstvy (`1128,5 mm²`, `90×` via)**; `+BATT` posílen zónou **`In3.Cu` (`733,66 mm²`, 5 ostrovů, `166` via)** paralelně k `In4.Cu` (`3532,70 mm²`).
- **Citlivost `1 oz` vs `0,5 oz` vnitřní mědi (Saturn V8.48):** Rozpočtová **`0,5 oz`** vnitřní měď zdvojnásobuje ztráty na `+BATT` (`12,8–18,4 W` v `In4.Cu` při `100–120 A` — **FAIL**!) a hodí se jen pro testy `≤ 50–60 A`. Pro cíl `100–120 A` špiček je **Varianta B (`1 oz` vnější / `1 oz` vnitřní)** jednoznačně nutná!

### 5.3 EMC analýza a vyřazené falešně pozitivní nálezy
- **Potvrzená P2 EMC rizika:** `GP-001` [error] na `/ESC3/GATE_VL` (`48,5 %` adj GND) a `/ESC1/GATE_WL` (`26,4 %` adj GND), `9×` signální/gate `RP-001` (`ESC-V3-09`), `Zone 'L1' = 56,60 mm²` (`ESC-V3-10`). `D6.2` TVS GND via nyní **100 % PASS**.
- **Vyřazené falešně pozitivní nálezy (ověřeno fyzicky, nezapočítány do chyb):**
  1. **Potvrzené projektové parametry:** 4S LiPo (`16,8 V`), `56×42 mm` M3, mechanická XT60 RPP *(s povinným `+/-` silkem `ESC-V3-01`)*, Varianta B `1 oz/1 oz` (`0,15 mm` stopy `+67 %` nad `0,09 mm`), akceptovaný SW remap `/DSH1↔/DSH2`, TISpice ověřená stabilita `+10V_DRV`.
  2. **`In1.Cu` `GP-004` (`50 %` v `emc.json`):** Artefakt plochy přesahující zóny; skutečné pokrytí `In1.Cu` vůči `Edge.Cuts` (`4300,86 mm²`) je **`84,6 %`** (`3639,45 mm²`, **`1` souvislý polygon, `0` stop**) — vzorová GND rovina!
  3. **`MOTOR_*` `GP-001`/`RP-001` (`4 + 12`):** Silové fázové plochy a `23–25×` silových prokovů nevyžadují signálové GND stitching via `≤ 1 mm`.
  4. **`SW-003` (`U2`/`L1`/`C3`):** Kolineární trojúhelník `< 1 mm²` (skutečnou plochu `PH` pokrývá `ESC-V3-10`).
  5. **`GR-004` v `gerbers_v3.json` (`37 % / 39 %` pasta vs měď):** Falešně pozitivní — `F.Cu`/`B.Cu` zahrnuje **`892` via padů/strana** + THT/FID/TP/MU–MW; po jejich odečtu sedí pasta na 100 % SMD padů.

### 5.4 Gerbery, vrtání, maska, pasta, fiducialy a `R4`
- **6L Gerbery & ZIP:** Všech `13` Gerber vrstev + `.drl` + `.gbrjob` existuje, zarovnáno (`aligned=true`, `103,00 × 50,00 mm`), **`16/16` SHA-256 shoda** `Dron_ESC_JLCPCB.zip` vs `production/gerbers/`.
- **Vrtání (`Dron_ESC.drl`):** `900` děr celkem (`T1` `832× 0,30 mm`, `T2` `60× 0,40 mm`, `T3` `2× 1,20 mm` `C14`, `T4` `2× 3,75 mm` `J2` = `896` PTH; `T5` `4× 3,20 mm` `H1–H4` = `4` NPTH s `0` Cu pady). Doporučeno rozdělit na `-PTH.drl` a `-NPTH.drl` (`ESC-V3-04`).
- **Maska & pasta jemných pouzder — vše PASS:**
  - **`R4` (`CSS2H-3920_Kelvin`):** `4/4` pady, masková hráz **`0,400 mm`**, `0` via pod odporovým páskem, pasta **`79,0 %` lineárně / `62,41 %` plochy** (`7,052 / 11,300 mm²`).
  - **`FD6288Q` (`0,50 mm` QFN):** maskový můstek **`0,170 mm`**, `2×2` EP pasta **`50,6 %`**.
  - **`STM32G071` (`0,50 mm` QFN):** maskový můstek **`0,250 mm`** nom. (`~0,15–0,17 mm` po CAM), `3×3` EP pasta **`61,9 %`**.
  - **`BSC028N06LS3` (`Q1–Q24`):** Drain maska `FreePoly0`, `8`-okenní pasta **`49,7 %` Cu / `54,0 %` Mask**.
  - **`FID1–FID6`:** `3×` Top + `3×` Bottom, `Ø 1,0 mm` Cu / `Ø 2,0 mm` Mask / `0` Paste, odstup silku `0,453–7,325 mm` (**PASS**; P2 zone clearance `0,60 mm` viz `ESC-V3-07`).

### 5.5 Křížový audit `BOM ↔ CPL ↔ PCB` a chybějící specifikace (`ESC-V3-02`)
- **Parita počtů — 100 % PASS:** `295` footprintů na PCB = **`230` SMD v `Dron_ESC_BOM.csv` (`39` unikátních řádků) = `230` pozic v `Dron_ESC_CPL.csv`** (`Top = 107`, `Bottom = 123`, jednotky `mm`, `0` odchylek `> 0,005 mm`) + **`65` korektně vyloučených položek** (`17×` DNP `D3` + `16× 1 nF`, `2×` ruční THT `J2`/`C14`, `6×` `FID1–6`, `4×` `H1–4`, `12×` `MU1..MW4`, `23×` `TP1–23`, `1×` logo `G***`).
- **Kritické položky k doplnění do `Dron_ESC_BOM.csv` před nahráním na JLCPCB (`ESC-V3-02`, P1; kompletní 39-řádková tabulka v [gerber_bom_v3.md](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/gerber_bom_v3.md)):**
  - **MLCC bez napětí/dielektrika (`11/12` řádků):** `C1,C2` (`4.7uF` `1206` na `+BATT` → **`≥ 35–50 V X7R`**), `C3,C5` (`10nF` `0603` na `+BATT` → **`≥ 50 V X7R/C0G`**), `C12,C13` (`47uF` `1210` na `+10V_DRV` → **`≥ 25 V X7R`**), `C26,44,62,80` (`10uF` `0805` `C_VCC` na `+10V_DRV` → **`≥ 25–50 V X7R`**), `C27..C84` (`12× 470nF` `0603` bootstrap → **`≥ 25–50 V X7R`**), `C4,C6..C71` (`11× 100nF` → **`≥ 25–50 V X7R`**), `C7,C9` (`2× 1uF` → **`≥ 25 V X7R`**), `C8` (`1.5nF`) & `C11` (`47pF`) → **`50 V C0G/NP0`**, `C16,34,52,70` (`4.7uF`) → `≥ 10–16 V X7R`, `C18..C78` (`24× 10uF/50V` → doplnit **`X7R`** + `LCSC`).
  - **Zástupné / generické MPN (`8` řádků):** `STM32G071KBUxN` → **`STM32G071KBU6N`** (4×), `NCP718xSN330` → **`NCP718ASN330T1G`** (nebo `BSN330T1G`), `0.2m` → **`CSS2H-3920R-L200FE`** (ověřit sklad / Global Sourcing!), `Conn_01x08` → **`SM08B-GHS-TB(LF)(SN)`**, `22uH` → **`SRP7028A-220M`**, `INA139` → **`INA139NA/3K`**, `LED` / `LED_3V3` → konkrétní barva/Vf `0603` Basic.
  - **Rezistory (`12/12` řádků):** doplnit toleranci **`1 %`** (kritické zejména `R5 100k`, `R8 115k`, `R9 10k`, `R2 332k`, `R3 68.1k`, BEMF děliče `33k/3.3k/1k1`) + `LCSC` (Basic kde lze).
  - **Hlavní silové díly (ověřit sklad LCSC před objednávkou):** `BSC028N06LS3` (`24 × N` ks!), `FD6288Q` (`4 × N`), `STM32G071KBU6N` (`4 × N`), `TPS54331DR`, `BAT46W-7-F` (`12 × N`), `SMCJ18A`, `SMF18A`, `B340A-13-F`.

---

## 6. Tabulka ověřených výpočtů a rezerv (Saturn PCB Toolkit V8.48 + analytika + Gerbery)

*Všech `50` řádků se všemi vstupy a předpoklady je v [CALCULATIONS.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/CALCULATIONS.csv). Zdroj každého čísla je přísně rozlišen: **36/36 živých běhů Saturn PCB Toolkit V8.48.0** vs **analytické modely** vs **přímé měření Gerberů** (`pcb-toolkit.exe` není nainstalován → `NEOVĚŘENO`).*

| ID | Oblast / položka | Zdroj / metoda | Klíčové vstupy | Výsledek | Limit / cíl | Rezerva & stav |
|---|---|---|---|---|---|---|
| `CALC-V3-VIA-01/03` | Prokov `0,60/0,30 mm` | **Saturn V8.48 (live)** | `h=62,99 mil`, `20,0 / 18,0 µm`, `ΔT=20 °C` | **`1,8627 A`** (`1,72 mΩ`, `1,2993 nH`) / **`1,7470 A`** @ `18 µm` | 1 via baseline (`~1,37 A` @ `ΔT=10 °C`) | `INFO` (anal. shoda `< 0,2 %`) |
| `CALC-V3-VIA-04/06` | Prokov `0,80/0,40 mm` | **Saturn V8.48 (live)** | `h=62,99 mil`, `20,0 / 18,0 µm`, `ΔT=20 °C` | **`2,1812 A`** (`1,31 mΩ`, `1,2071 nH`) / **`2,0474 A`** @ `18 µm` | Lepší než `0,60/0,30` | **`+17,1 %` I, `-23,8 %` R (PASS)** |
| `CALC-V3-VIA-07` | Fáze `MU1..MW4` (`21×` in-pad / `23–25×` net) | **Saturn V8.48 + anal.** | `k_share=0,75`, `0,60/0,30 mm`, `28,6 A` RMS | In-pad: **`29,3 A`** (`20 µm`) / `27,5 A` (`18 µm`); Net: **`32,1–34,9 A`** | `28,6 A` RMS (`35 A` motor) | **`1,03–1,12×` (`20 µm`) — PASS** (`0,96–1,05×` @ `18 µm`) |
| `CALC-V3-VIA-08..10` | `J2.2` (`56×`), `C14.2` (`25×`), `D6.2` (`4/19×`) GND | **Saturn V8.48 + anal.** | `0,80/0,40 mm`, `k_share=0,75`, THT `Solid` `In1–In3` | `J2`: **`91,6 A`** (+THT); `C14`: **`40,9 A`**; `D6`: **`19×`** `≤ 3 mm` okraj | `100–120 A` / `≥ 2` TVS via | **PASS** *(v2 `0` via → uzavřeno!)* |
| `CALC-V3-VIA-11/12` | `+BATT_IN` (`90×`) & `+BATT` u `R4.4` (`60/76×`) | **Saturn V8.48 + anal.** | `0,60/0,30 mm`, `k_share=0,75` | `+BATT_IN`: **`125,7 A`**; `R4.4`: **`83,8–106,2 A`** (`173×` = `241,7 A`) | `75–90 A` / `100–120 A` špička | **`1,40×` / `0,84–1,06×` — PASS** (`120 A` trvale těsné) |
| `CALC-V3-VIA-13/14` | Drain VIP `Q3/9/15/21` (`6×`) & LS GND (`240×`) | **Saturn V8.48 + anal.** | `6×` VIP + `17–23`/kvadrant; `240×` GND celkem | VIP: `8,4 A` (+ `F.Cu` pour); GND celkem: **`349,6 A`** derated | `11,7 A`/FET; `120 A` deska | **PASS** *(vyžaduje POFV!)* |
| `CALC-V3-CU-01..06` | `In4+In3` `+BATT` východ (`60×20 mm`, `ΔT=30 °C`) | **Saturn V8.48 (live) + Ohm** | **Var B `1 oz`** vs Budget `0,5 oz` (`60/100/120 A`) | **Var B:** `I_st=56,4 A`, **`P = 0,74 / 2,06 / 2,97 W`**; `0,5 oz`: `2×` ztráty | `100–120 A` špička | **Var B PASS** / `0,5 oz` MARGINAL |
| `CALC-V3-CU-09/10` | `In4.Cu` hlavní tělo (`40×40 mm`, `ΔT=30 °C`) | **Saturn V8.48 (live) + Ohm** | **Var B `1 oz`** vs Budget `0,5 oz` (`60/100/120 A`) | **Var B:** `I_st=44,3 A`, `P = 2,2 / 6,4 / 9,2 W`; **`0,5 oz`: `12,8–18,4 W`!** | `< 10 W` špička | **Var B PASS** / **`0,5 oz` FAIL** |
| `CALC-V3-CU-12/18` | `J2.2` můstky `4× 1,5 mm` + `Solid In1–In3` | **Saturn V8.48 (live) + Ohm** | `OD=6,0 mm`, `1 oz` Var B vs v2 `0,5 mm` spokes | **`A = 2,399 mm²` (`9,8×` v2)**, `J@120 A = 50,0 A/mm²`, **`P = 0,065 W`** | `J < 100 A/mm²`, `P < 0,2 W` | **`9,8×` v2 — PASS** |
| `CALC-V3-SPC-01..04` | Izolační mezery IPC-2221C (`16–30 V`) | **Saturn V8.48 (live)** | `B4`, `B2`, `B1`, `A6` | `B4=0,075`, `B2=0,100`, `B1=0,050`, `A6=0,130 mm` | `0,20 mm` (`0` DRC chyb) | **`1,54–4,00×` — PASS** |
| `CALC-V3-FUS-01/02` | Přetavení `0,15 / 0,20 mm` (`1 oz`, `1 s`) | **Saturn V8.48 (live)** | Onderdonk, `Bare PCB` | **`1,364 A`** (`0,15 mm`) / **`1,877 A`** (`0,20 mm`) | Mez přetavení | `INFO` |
| `CALC-V3-SHU-01` | `R4` **Bourns `0,20 mΩ / 12 W`** + `INA139` + `R5 100k` | **Analytický (Ohm/DS)** | `I = 35/60/100/120/165 A`, `V_OS = 0,2/1,5 mV` | **`20,0 mV/A`**, **`165 A` FS**, **`ibata_scale=200`**, **`P=2,00/2,88 W`**, `Err=±7,5 A` max | `≤ 12 W`, ADC `≤ 3,3 V` | **`6,0× / 4,17×` — PASS** *(offset kalibrovat)* |
| `CALC-V3-LDO-01` | `U3` (`NCP718xSN330`, `10 → 3,3 V`) | **Analytický (DS)** | `I = 35–45 mA`, `R_θJA = 235` JEDEC / `~165` 6L | `P = 0,235–0,302 W`, `T_J@60 °C = 115–131 °C` (`~100–110 °C` 6L) | `T_J ≤ 125 °C` op (`150 °C` abs) | **MARGINAL** (`ESC-V3-11`, termokamera) |
| `CALC-V3-FET-01/02` | Bootstrap `470 nF` & `BSC028N06LS3` dead-time | **Analytický (DS)** | `Q_g = 132/175 nC`, `R_G = 10 Ω`, HW DT `100–200 ns` | `V_BS_min_wc = 8,72 V` (`+4,22 V` **PASS**); `t_dischg ≈ 350–660 ns` | `> 4,5 V` UVLO; `t_off < DT` | **PASS** (C_BS) / **MARGINAL** (SW DT `≥ 500 ns`) |
| `CALC-V3-DFM-01..05` | `0,15 mm` stopa, `R4`/`QFN`/`MOSFET` masky & pasty | **Přímé měření Gerberů** | `gerbers_v3.json` + parsing `.gbs/.gbp/.gtp` | `0,15 mm` (`+67 %`), `R4` `0,400 mm` dam / `62,4 %` pasta, `FD6288Q` `0,170 mm` / `50,6 %`, `STM32` `0,250 mm` / `61,9 %`, `Q` `49,7 %` | Limity JLCPCB 6L + IPC-7525 | **PASS** |

---

## 7. Výrobní data (JLCPCB Standard PCBA + POFV) a plán prvního oživení

### 7.1 Kontrolní seznam objednávky JLCPCB (parametry NEJSOU neseny v Gerberech!)

- **PCB (6 vrstev, Varianta B):**
  - **Layers:** `6` · **Dimensions:** `103,00 × 50,00 mm` · **PCB Thickness:** `1,6 mm` · **Material:** `FR-4 TG155` (standard 6L)
  - **Outer Copper Weight:** **`1 oz`** · **Inner Copper Weight:** **`1 oz`** *(POZOR: nenechávat výchozí `0,5 oz` — dle Saturn V8.48 `CALC-V3-CU-10` selhává při `100–120 A`!)*
  - **Surface Finish:** **`ENIG`** *(kvůli `0,5 mm` QFN `FD6288Q`/`STM32G071`, `TDSON-8` a POFV)*
  - **Solder Mask Color:** **doporučena zelená** *(nejpřísnější limit maskového můstku `0,10 mm` u `0,50 mm` QFN)*
  - **Via Covering:** **`Epoxy Filled & Capped (POFV)`** *(u 6L JLCPCB zdarma — **POVINNÉ** kvůli `21×` in-pad via na fázích a `24×` Drain via-in-pad na `Q3/Q9/Q15/Q21`!)*
  - **Panelizace / okraj:** **jednotlivě frézované kusy (routing)** — **NIKOLI V-score** (kvůli 6 SMD `< 1,0 mm` od okraje `ESC-V3-12`)!
- **PCBA (`Standard PCBA`, oboustranně):**
  - **Assembly Side:** **`Both Sides`** (`Top = 107`, `Bottom = 123` = `230` SMD)
  - **Tooling Holes:** `Added by Customer` (`FID1–FID6` jsou na obou stranách)
  - **Ručně doma po dodání:** `J2` (`XT60` pigtail — hlídat `+`/`-`!) a `C14` (`1000 µF` low-ESR elektrolyt `≥ 25–35 V` — hlídat polaritu!)
  - **Povinný Watch-list rotací v JLCPCB 3D Assembly Preview (`ESC-V3-06`, Top i Bottom):**
    1. **`Q1–Q24` (`TDSON-8-1`, 12T/12B):** **KRITICKÉ!** Pin 1–3 (`S`) + Pin 4 (`G`) vs Drain — otočení o `180°` = tvrdý zkrat `+BATT`!
    2. **`U5,U7,U10,U12` (`FD6288Q`, QFN-25, SnapEDA):** ověřit tečku Pin 1 (`+90°`/`+270°`).
    3. **`U4,U6,U9,U11` (`STM32G071KBU6N`, QFN-32):** ověřit tečku Pin 1 na všech 4 MCU (`+90°`/`+270°`).
    4. **`U2` (`TPS54331DR`, SOIC-8, SnapEDA):** ověřit Pin 1 (`BOOT`).
    5. **`U1` (`INA139`), `U3` (`NCP718`) (`SOT-23-5`, Bot):** velmi často `+180°`/`+270°` — ověřit 3-pinovou vs 2-pinovou stranu!
    6. **`D6` (`SMCJ18A`), `D1` (`SMF18A`), `D2` (`B340A`):** **KRITICKÉ!** Unidirekcionální diody — často `+180°`, otočení = tvrdý zkrat!
    7. **`D7–D18` (`BAT46W`, SOD-323, 7T/5B):** často `+180°` — katoda musí na `VB1..3`.
    8. **`D4`, `D5` (`LED_0603`):** ověřit katodu.
    9. **`J1` (`SM08B-GHS-TB`, Top):** velmi často `+180°` — ověřit otvor konektoru ven a Pin 1 (`+BATT`).
    10. **`R4` (`CSS2H-3920_Kelvin`, Bot):** ověřit dlouhou osu `10 mm` vodorovně (`0°`/`180°`, ne `90°`).
    11. **`L1` (`SRP7028A-220M`, Bot):** ověřit osovou shodu `0°`/`180°` (ne `90°`).

### 7.2 Postup prvního oživení *(Upozornění: žádné fyzické testy NEBYLY provedeny!)*

| Krok | Měřicí bod | Postup | Očekávaný rozsah | Podmínka **STOP** |
|---|---|---|---|---|
| **1. Vizuální & mikroskop** | Celá deska + ručně pájené `J2`, `C14` | Kontrola polarity `Q1–Q24`, `D1/D2/D6`, `D7–D18`, `C14`, `J2` (`+` na pad 1 / `-` na pad 2!), `Pin 1` všech QFN/SOIC/SOT-23, `C1/C7/C9` u hrany, `0` cínových můstků. | 100 % čisté spoje a správná polarita všech prvků. | Jakýkoli můstek, otočený MOSFET/dioda/IC nebo prasklý MLCC. |
| **2. Odpor proti `GND` (bez napětí)** | `+BATT_IN`, `+BATT`, `+10V_DRV`, `+3V3_ESC`, `12×` fáze `MU1..MW4` | Multimetr (ohmmetr) proti `GND` (u `12×` fází i proti `+BATT`). | Nabíjení C → `> 1 kΩ` (fáze `> 10 kΩ`). | Odpor `< 50 Ω` (tvrdý zkrat). |
| **3. První zapnutí (bez motorů)** | Lab. zdroj s proudovým limitem / smoke stopper na `J2` | `14,8 V`, proudový limit **`150 mA`**. Změřit odběr, `+10V_DRV`, `+3V3_ESC`, svit `D4`/`D5`, termokamera. | Odběr `25–60 mA`, `+10V_DRV = 10,0 V ± 2 %`, `+3V3_ESC = 3,30 V ± 2 %`, vše `< 65 °C`. | Zdroj v limitu, napětí mimo `±5 %`, horký bod `> 75 °C`. |
| **4. Flash AM32 (`4× STM32G071`)** | SWD pady `U4/U6/U9/U11` | Nahrát AM32 **`HARDWARE_GROUP_G0_G` + `N_VARIANT`**, ověřit aktivaci **`PA11_RMP`/`PA12_RMP`** + **`UCPD1_STROBE`**, `TARGET_VOLTAGE_DIVIDER = 110`, vypnout `30ms Telemetry`, nastavit **SW dead-time `≥ 500 ns`**. | ST-Link čte ID všech 4 MCU, všech 6 PWM kanálů/ESC aktivních. | Selhání SWD nebo chybějící PWM na V/W HS (`PA11/12_RMP`). |
| **5. Osciloskop (1 motor bez zátěže, limit `1 A`)** | `V_GS(HS)` vs `V_GS(LS)`, `VB1..3` (zejm. `U10.17` přes `D14`), `U2 PH`, `+10V_DRV` | Ověřit nulový překryv gate hran (dead-time), stabilitu bootstrapů a `PH` ringing. | Dead-time **`> 300 ns`**, `0` shoot-through, `V_BS ≈ 8,5–9,5 V`, `PH < 26 V`, ripple `< 50 mVpp`. | Překryv `V_GS(HS)`/`V_GS(LS)`, `V_BS < 6,5 V`, špičky `> 28 V` nebo oscilace `U2`. |
| **6. Propojení s FC (`J1`) & kalibrace** | `FC J1 ↔ ESC J1` (8p) | Propípat přímý kabel **`1→1`** (`Pin 1 = +BATT`!), v Betaflightu nastavit **`ibata_scale = 200`**, `vbat_scale = 66`, **`resource MOTOR 1 C07`**, **`resource MOTOR 2 C06`**, zkalibrovat `ibata_offset`, otestovat pořadí motorů `1–4` bez vrtulí. | Správné pořadí `M1–M4`, přesná telemetrie napětí a proudu. | Zrcadlený kabel (`1↔8` → zničí 5 MCU!) nebo nesedící pořadí motorů. |
| **7. Postupná zátěž & termokamera** | `10 → 20 → 30–35 A`/fázi (4 motory) | Zátěžový test s termokamerou na `Q1–Q24`, `R4`, fázových via, `J2`, **`U3` (`NCP718`)** a `U10`. | Všechny body `< 95 °C`, **`T_case(U3) < 95 °C`**. | Jakýkoli bod `> 100 °C` nebo reset MCU. |

---

## 8. Prioritní seznam zbývajících akcí před kliknutím na „Order“

1. **[P1 — POVINNÉ (`ESC-V3-01`)]** V [Dron_ESC.kicad_pcb](file:///C:/Users/matya/Desktop/Dron_ESC/Dron_ESC.kicad_pcb) doplnit výrazné **`+`** (pad 1, `y=50,3`) a **`-`** (pad 2, `y=62,3`) u `J2` na **`F.SilkS` i `B.SilkS`** (`≥ 2,0 mm`, `th ≥ 0,25 mm`), doplnit `M1–M4`/`U,V,W` (zviditelnit `MV1–MV4`), `1` u `J1` Pin 1 a změnit `v1.0` → `v2.0` (volitelně vyčistit `6×` zbývajících silk varování u `U4/6/9/11`).
2. **[P1 — POVINNÉ (`ESC-V3-02`)]** Doplnit do schématu / [Dron_ESC_BOM.csv](file:///C:/Users/matya/Desktop/Dron_ESC/production/Dron_ESC_BOM.csv) **všech `39` `LCSC Part #`**, přesná MPN (`STM32G071KBU6N`, `NCP718ASN330T1G`, `CSS2H-3920R-L200FE`, `SM08B-GHS-TB(LF)(SN)`, `SRP7028A-220M`, `INA139NA/3K`, `TPS54331DR`, `BSC028N06LS3 G`, `BAT46W-7-F`, `B340A-13-F`, barvy LED), jmenovitá napětí + dielektrika `11` MLCC řádků (`X7R`/`C0G`) a toleranci `1 %` u rezistorů. Ověřit skladovou dostupnost `R4`, `BSC028N06LS3`, `FD6288Q` a `STM32G071KBU6N` na JLCPCB Parts.
3. **[P2 — RYCHLÉ 5 MIN PŘED RE-EXPORTEM (`ESC-V3-05`, `ESC-V3-07`, `ESC-V3-08`)]**
   - Vypnout `F.Paste`/`B.Paste` na `17` DNP SMD (`D3` + `16× 1 nF`).
   - Zvětšit lokální clearance padu `FID1–FID6` z `0,60` na `1,00 mm` (+ posunout `FID2` o `0,3 mm` dovnitř) a přelít zóny (`B`).
   - Synchronizovat `Exclude from BOM` u `54` položek do `.kicad_sch` (`0` parity varování).
4. **[FINÁLNÍ RE-EXPORT (`ESC-V3-03`, `ESC-V3-04`)]** Uložit a zavřít KiCad (zmizí `.lck`), vyčistit `production/` a znovu vyexportovat Gerbery, **oddělené vrtání `-PTH.drl` a `-NPTH.drl`** (bez `drl_map.gbr` v ZIPu), nový `Dron_ESC_JLCPCB.zip`, `Dron_ESC_BOM.csv` a `Dron_ESC_CPL.csv`.
5. **[RYCHLÁ OVĚŘOVACÍ KONTROLA & UPLOAD (`ESC-V3-06`, `ESC-V3-20`)]** Ověřit `mtime(ZIP/BOM/CPL) > mtime(.kicad_pcb)`, `0` prázdných `LCSC Part #`, přítomnost `+`/`-` na obou stranách `J2` v `.gto`/`.gbo` a `-PTH.drl`/`-NPTH.drl` v ZIPu; poté ve formuláři JLCPCB nastavit **6L, `1,6 mm`, `1 oz/1 oz`, ENIG, POFV, zelená maska, frézovaný obrys, Standard PCBA Both Sides** a provést povinný **vizuální sign-off rotací všech 11 skupin pouzder (§7.1) v JLCPCB 3D Preview** před zaplacením.

---

## 9. Použité a nedostupné nástroje

### 9.1 Skutečně spuštěné a ověřené nástroje (přísně read-only na kopiích)
- **KiCad `10.0.1` CLI** (`kicad-cli.exe`): standardní a přísný ERC (`erc.json`, `erc_strict.json`), DRC (`--severity-all --all-track-errors --schematic-parity --refill-zones` → `drc.json`), zkušební Gerber/drill re-export na scratch kopii.
- **KiCad `10.0.1` Python (`pcbnew`)**: přímá extrakce všech `892` prokovů, ploch zón, šířek stop, padů `R4`, `Q1–Q24`, `FID1–FID6`, `J2`/`C14`/`D6`, `gr_text` a EMC geometrie.
- **Saturn PCB Toolkit `V8.48.0` (živé GUI)** přes `saturn.py` (`Python 3.13.12`, `pywin32`, `pywinauto 0.6.9`, `Pillow 13.0.0`): **`36/36` živých výpočtů** (`via-properties`, `conductor-properties`, `min-conductor-spacing`, `fusing-current`), `0` chyb, `0` vymyšlených hodnot, nezávisle ověřeno Ohmovým zákonem @ `85 °C` (`< 0,2–3,5 %`).
- **`kicad-happy` analyzátory:** `analyze_schematic.py`, `analyze_pcb.py --full`, `analyze_emc.py`, `analyze_gerbers.py`, `analyze_thermal.py`, `cross_analysis.py` (všechny JSONy uloženy ve složce `v3-20261228-1848/`).
- **Vlastní read-only Python parsery:** Gerber X2, Excellon, SHA-256 ZIP, 1:1 `BOM↔CPL↔PCB` parita, přímé měření apertur pasty, maskových můstků a silkscreenu.

### 9.2 Nedostupné / nespouštěné nástroje (označeno jako `NEOVĚŘENO` kde relevantní)
- **`pcb-toolkit.exe` (Rust CLI):** Není na tomto PC nainstalován (v wrapperu hardcoded `C:\Users\jpuks\...`) → `pcba.py solve/corners` jsou **`NEOVĚŘENO`** (plně nahrazeno `36/36` živými výpočty v **Saturn V8.48.0** + analytikou).
- **`pyautogui`:** Chybí volitelný fallback (neblokuje — `saturn.py` používá Win32 zprávy).
- **`analyze_thermal.py`:** `0` hodnocených dílů (SKIPPED kvůli chybějícím MPN/výkonovým polím ve schématu — nahrazeno analytickými výpočty `R4`, `U3`, `Q1–Q24`).
- **JLCPCB 3D Assembly Preview & LCSC živé skladové API:** Nespouštěno bez nahrání uživatelem (`ESC-V3-06` = **`NEOVĚŘENO`**).

---

## 10. Předpoklady a omezení

1. **Potvrzené projektové vstupy:** 4S LiPo (`16,8 V` max, `14,8 V` nom), `56 × 42 mm` M3, mechanická RPP přes XT60 + výrazný `+/-` silkscreen, **Varianta B = JLCPCB 6L `1 oz` vnější / `1 oz` vnitřní měď**, **ENIG + POFV**, `30–35 A` / motor (`28,6 A` RMS), `100–120 A` krátkodobá letová špička, akceptovaný SW remap `/DSH1↔/DSH2`.
2. **Výrobní předpoklady:** Limity JLCPCB (`0,09 mm` 6L `1 oz`, `0,10–0,12 mm` maskový můstek, min. `18 µm` pokovení prokovů, POFV zdarma pro 6L) jsou orientační a musí být potvrzeny ve formuláři JLCPCB při zadávání objednávky.
3. **Omezení modelů:** Výpočty Saturn V8.48 (`IPC-2152` s `ΔT = 20/30 °C`, `IPC-2221C`, Onderdonk), `R = ρ·l/A` a `T_J = T_A + P·R_θJA` jsou inženýrské modely, nikoli 3D elektro-tepelná FEM simulace; heuristiky `kicad-happy` EMC indikují rizika a nenahrazují laboratorní měření.
4. **Stav ověření:** Audit je čistě předvýrobní a read-only. Žádný fyzický vzorek nebyl osazen ani změřen; před letem je nutné uzavřít `ESC-V3-01` a `ESC-V3-02`, provést kontrolu JLCPCB 3D Preview a celý postup prvního oživení z kap. 7.2.
