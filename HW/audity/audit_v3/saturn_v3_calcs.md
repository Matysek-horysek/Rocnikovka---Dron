# Dron_ESC v3 — Verifikace nástrojů, živé výpočty Saturn PCB Toolkit V8.48 a analytické výpočty

- **Datum běhu:** 2026-12-28
- **Režim:** striktně read-only vůči všem KiCad souborům (`C:\Users\matya\Desktop\Dron_ESC\Dron_ESC.kicad_pcb`, `*.kicad_sch`, `production\*`)
- **Projektové specifikace (potvrzené):** **4S LiPo (`16,8 V` max / `14,8 V` nom)**, `Dron_ESC` 6-vrstvá `1,60 mm`, **Varianta B = `1 oz` vnější / `1 oz` vnitřní měď** (s porovnáním na rozpočtovou variantu **`1 oz` vnější / `0,5 oz` vnitřní**), JLCPCB 6L Standard PCBA s **POFV** (v ceně 6L), testovací cíl `30–35 A` / motor (**`28,6 A` RMS / fáze** při 6-krokové komutaci), špička sběrnice **`100–120 A`** (`60 A` cestovní/visení), bočník `R4` aktualizován na **Bourns `CSS2H-3920R-L200FE` (`0,20 mΩ`, `12 W`, `±1 %`, `3920`)**.
- **Baseline porovnání:** `v2` audit (`HW\audit_v2\saturn_calcs.md` & `CALCULATIONS.csv`, 2026-12-26).
- **Strojová tabulka všech výpočtů (UTF-8):** [CALCULATIONS_RAW.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v3-20261228-1848/CALCULATIONS_RAW.csv) (45 záznamů).

---

## 1. Verifikace nástrojů (`saturn.py doctor`) a živý běh Saturn V8.48

| Nástroj / komponenta | Cesta / verze | Stav | Poznámka |
|---|---|---|---|
| **Python 3.13.12** (`scoop`) | `C:\Users\matya\scoop\apps\python313\current\python.exe` | **PASS** | `win32gui`, `win32event`, `pywinauto 0.6.9`, `Pillow 13.0.0` OK |
| **Saturn PCB Toolkit (živé GUI)** | `V8.48.0` (PID `11688`), `PCB Toolkit V8.48.exe` | **PASS** | Po obnovení z minimalizovaného stavu (`TApplication` `SW_RESTORE` + `TForm1` `SW_SHOWNOACTIVATE`): `no modal dialog`, `19/19` tabů rozpoznáno (`unknown=[]`, `missing=[]`) |
| **`saturn.py`** | `C:\Users\matya\Desktop\CLAUDE\CLAUDE\skills\saturn-pcb\saturn.py` | **PASS** | `doctor` hlásí `ok: false` výhradně kvůli chybějícímu `pcb-toolkit.exe`; **všech 36/36 živých výpočtů Saturn V8.48 prošlo (`0` chyb, `0` vymyšlených hodnot, `state_restored: true`)** |
| **KiCad 10.0 (`pcbnew` + `kicad-cli`)** | `C:\Program Files\KiCad\10.0\bin\python.exe` | **PASS** | Read-only extrakce všech 892 prokovů, zón, ploch mědi a konektivity padů z `Dron_ESC.kicad_pcb` |
| **`pyautogui`** | volitelný fallback | **WARNING** | Chybí; wrapper používá Win32 zprávy (neblokuje) |
| **`pcb-toolkit.exe` (Rust CLI)** | `C:\Users\jpuks\pcb-toolkit\target\release\pcb-toolkit.exe` | **CHYBÍ** | Není nainstalován → `pcba.py solve/corners` **NEOVĚŘENO**; plně nahrazeno živým Saturn V8.48 + nezávislými analytickými kontrolami |

> **Poznámka k metodice:** Všechny hodnoty označené **`Saturn V8.48 (GUI live)`** pocházejí přímo z běžící instance **Saturn PCB Toolkit V8.48.0** (včetně readback kontroly vstupů a blankování výstupů před `Solve!`). Kalkulačky `via-properties`, `min-conductor-spacing` a `fusing-current` mají status `verified`; `conductor-properties` má status `implemented` (v2 pozicové mapování) a byla křížově ověřena analytickým Ohmovým zákonem při `85 °C` (shoda `R_DC` do `~2 %`). Na záložce `Conductor Properties` byl volič `Solve For = Amperage` již pevně uzamčen režimem `IPC-2152 with modifiers` (`Plane Present = Yes`, protože `In4.Cu` sousedí s rovinami `GND` na `In1–In3.Cu` a `B.Cu`).

---

## 2. Měření geometrie `Dron_ESC.kicad_pcb` (v3 vs v2 delta přes `pcbnew`)

Celkový počet prokovů narostl z **`447` (v2)** na **`892` (v3, `+99,6 %`)**: **`832× 0,60/0,30 mm`** + **`60× 0,80/0,40 mm`** (`GND`).

| Prvek / oblast na `Dron_ESC.kicad_pcb` | v2 (baseline) | **v3 (změřeno přes `pcbnew`)** | Delta v2 → v3 |
|---|---:|---:|---|
| **Celkem prokovů na desce** | 447 (`0,60/0,30`) | **892** (`832× 0,60/0,30` + `60× 0,80/0,40`) | **`+445 (+99,6 %)`** |
| **Fázové prokovy `MU1..MW4`** | 8–10 celkem / síť | **`21` via-in-pad (POFV) na každém padu** (`23–25` celkem / síť; `21–22` do `10 mm`) | **`+110 %` až `+163 %`** |
| **`GND` prokovy u `J2.2`** (`0,80/0,40 mm`) | **0** do `15 mm` | **`56×` do `15 mm`** (`34×` ≤ `10 mm`, `60×` ≤ `20 mm`; okraj padu ≤ `5 mm`: `25×`) | **Kritický blokátor odstraněn** |
| **`GND` prokovy u `C14.2`** (`0,80/0,40 mm`) | ~3 | **`25×` do `8 mm`** (`30× 0,80/0,40` + `1× 0,60/0,30` ≤ `10 mm`; okraj ≤ `8 mm`: `28×`) | **`~8×` navýšení** |
| **`GND` prokovy u `D6.2` (`SMCJ18A`)** | **0** do `3 mm` | **`4×` do `3 mm` od středu / `19×` do `3 mm` od okraje padu** (`7×` ≤ `2 mm` od okraje) | **Splňuje `≥2` ≤ `3 mm` (PASS)** |
| **Tepelné můstky `J2.2 / C14.2 / D6.2`** | `4× 0,50 mm` na všech 5 vrstvách (`0,245 mm²`) | **`4× 1,50 mm` na `F.Cu`+`B.Cu` (`Z17`, prio 41) + `Solid` na `In1–In3.Cu`** (`2,399 mm²` Var B / `1,410 mm²` Budget) | **`9,8×` (Var B) / `5,8×` (Budget) průřez** |
| **`+BATT_IN` prokovy (`J2.1 → R4.1`)** | 15 (`0,60/0,30`) | **`90× 0,60/0,30 mm`** (`36×` ≤ `15 mm` od `R4.1`, `67×` ≤ `20 mm`, 4 paralelní vrstvy `1128,5 mm²`) | **`6,0×` navýšení** |
| **`+BATT` prokovy u `R4.4` / celkem** | 33 ≤ `10 mm` / 121 celkem | **`60×` ≤ `10 mm`** (`38×` ≤ `5 mm`, `46×` ≤ `8 mm`, **`76×` ≤ `12 mm`**, `95×` ≤ `15 mm`) / **`173` celkem** | **`1,82×` (≤10 mm), `2,3×` (≤12 mm)** |
| **Drain via-in-pad `Q3/Q9/Q15/Q21`** | **0** | **`6× 0,60/0,30 mm` via-in-pad (POFV)** v padu `5` každého prostředního HS FETu (`17–23` `+BATT` via/kvadrant) | **Nově doplněno (POFV)** |
| **LS FET `GND` prokovy (`Q4/Q10/Q16/Q22/Q24`)** | 0 in-pad | `0` in-pad; **`4–8×` ≤ `3 mm` od okraje source** (`Q4:4, Q16:6, Q24:7, Q10/22:8`), **`16–20×` ≤ `5 mm`**, **`21–24`/kvadrant** | **Celkem `240` GND via (`2,35×` v2)** |
| **Plocha `+BATT` `In4.Cu` + `In3.Cu`** | pouze `In4.Cu` (`~3500 mm²`) | **`In4.Cu = 3532,70 mm²`** + **`In3.Cu = 733,66 mm²`** (5 ostrovů, `166` prokovů; východ u `R4.4`: `427,6 mm²` paralelně!) | **`+733,7 mm²` paralelní `In3.Cu`** |
| **Plocha `+BATT_IN` (`J2.1 → R4.1`)** | `F.Cu`+`B.Cu` | **4 vrstvy `Solid`**: `F.Cu 278,1` + `In2 284,8` + `In3 277,5` + `B.Cu 288,2` = **`1128,52 mm²`** (`W ≈ 9,5–10 mm`/vrstvu) | **4-vrstvá paralelní sběrnice** |
| **Plocha `GND` (5 vrstev)** | 5 vrstev | `In1 3639,5` + `In2 2749,4` + `In3 2073,2` (`Solid`) + `F.Cu 1466,7` + `B.Cu 1397,7` = **`11 326,4 mm²`** | **Masivní referenční a návratová měď** |
| **Propojení `R5.1` na `GND`** | **ODPOJENO (P0)** | **PROPOJENO** (`5` okolních `GND` spojů na `B.Cu` u `R5.1`) | **v2 P0 chyba opravena** |

> **Důležité zjištění k topologii `In3.Cu` (`+BATT`, `Z40 = 733,66 mm²`):** Zóna na `In3.Cu` tvoří **5 samostatných posilovacích ostrovů** spojených s `In4.Cu` celkem `166` prokovy:
> - **Východní blok (`R4.4 → ESC2 / ESC4`, `x = 180,3..201,6 mm`):** 2 ostrovy (`262,06 + 165,50 = 427,56 mm²`), šířka **`20,25–26,50 mm`** paralelně nad `In4.Cu` (`31,75–49,00 mm`) → součet **`52,0–75,5 mm`**.
> - **Středový most (`x = 171,9..180,3 mm`, šířka mezery `8,4 mm`):** `In3.Cu` má **`0,00 mm`** (vynechaný signálový/MCU koridor), takže `50 %` proudu sběrnice (`30 / 50 / 60 A` do `ESC1 + ESC3`) nese čistě **`In4.Cu` (`44,25–45,50 mm` šířky)**.
> - **Západní blok (`ESC1 / ESC3`, `x = 147,4..171,9 mm`):** 3 ostrovy (`155,48 + 113,55 + 37,07 = 306,10 mm²`, šířka `10,25–17,25 mm`) paralelně s `In4.Cu` (`32,25–46,00 mm`).
> - Poznámka ke `Solid` vrstvám `J2.2 / C14.2`: `In4.Cu` je celá `+BATT`, takže `GND` piny `J2.2` a `C14.2` se `Solid` připojují na **`In1.Cu`, `In2.Cu` a `In3.Cu`** (3 vnitřní vrstvy) + `1,5 mm` můstky na `F.Cu` a `B.Cu`; naproti tomu `+BATT_IN` piny `J2.1` a `C14.1` jsou `Solid` na 4 vrstvách (`F.Cu`, `In2.Cu`, `In3.Cu`, `B.Cu`).

---

## 3. Živé výpočty Saturn PCB Toolkit V8.48 (`36/36 OK`)

### 3.1 Via Properties (`saturn.py calculate via-properties`, `verified`)

- **Podmínky Saturn V8.48 (`Options`):** `Layer Set = Multi Layer`, `Units = Imperial`, `h = 62,99 mil` (`1,60 mm`), **`ΔT = 20 °C`**, **`T_amb = 22 °C`**, **`E_r = 4,6`**, model **`IPC-2152 with modifiers`**.
- Vyhodnoceno pro přesné nominální pokovení **`20,0 µm` (`0,787 mil`)**, v2 referenční **`20,32 µm` (`0,80 mil`)** a minimální pokovení JLCPCB **`18,0 µm` (`0,709 mil`)**.

| Prokov (`Pad / Hole / Antipad`) | Pokovení [µm (mil)] | `I_via` [A] (`ΔT=20°C`) | `I_via` [A] (`ΔT=10°C`*) | `R_DC` [mΩ] | `L_via` [nH] | `C_via` [pF] | `Z_via` [Ω] | `A` [sq.mil] | `P_diss` [mW] | `f_res` [MHz] |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0,60 / 0,30 / 0,90 mm`** (`23,62/11,81/35,43 mil`) | **`20,0` (`0,787`)** | **1,8627** | 1,373 | **1,72** | **1,2993** | 0,8171 | 39,876 | 31,15 | 5,98 | 4884,6 |
| `0,60 / 0,30 / 0,90 mm` (v2 ref.) | `20,32` (`0,800`) | 1,8816 | 1,387 | 1,70 | 1,2993 | 0,8171 | 39,876 | 31,69 | 6,00 | 4884,6 |
| **`0,60 / 0,30 / 0,90 mm` (JLCPCB min)** | **`18,0` (`0,709`)** | **1,7470** | 1,288 | **1,93** | **1,2993** | 0,8171 | 39,876 | 27,88 | 5,88 | 4884,6 |
| **`0,80 / 0,40 / 1,10 mm`** (`31,50/15,75/43,31 mil`) | **`20,0` (`0,787`)** | **2,1812** | 1,608 | **1,31** | **1,2071** | 1,0897 | 33,283 | 40,89 | 6,25 | 4388,2 |
| `0,80 / 0,40 / 1,10 mm` (v2 ref.) | `20,32` (`0,800`) | 2,2030 | 1,624 | 1,29 | 1,2071 | 1,0897 | 33,283 | 41,59 | 6,27 | 4388,2 |
| **`0,80 / 0,40 / 1,10 mm` (JLCPCB min)** | **`18,0` (`0,709`)** | **2,0474** | 1,509 | **1,47** | **1,2071** | 1,0897 | 33,283 | 36,66 | 6,14 | 4388,2 |

*\*Analytické škálování pro konzervativní `ΔT = 10 °C`: `I(10 °C) = I(20 °C) · (10/20)^0,44 = 0,7371 · I(20 °C)`.*

#### Vyhodnocení všech v3 skupin prokovů (faktor nerovnoměrného sdílení `k_share = 0,75`, `pcb-expert` §3.5)

| Skupina prokovů na `Dron_ESC` v3 | Typ / počet `N` | Cílový proud [A] | Kapacita ideální (`20 µm`) | **Derated `0,75×` (`20 µm`)** | **Derated `0,75×` (`18 µm` min)** | Rezerva (`20 / 18 µm`) | Delta vs v2 | Verdikt v3 |
|---|---:|---:|---:|---:|---:|---:|---|---|
| **Fáze `MU1..MW4` (in-pad POFV)** | `21×` `0,60/0,30` | **`28,6` RMS** (`35` motor) | 39,1 A | **29,3 A** | **27,5 A** | **`1,03×` / `0,96×`** | v2: `11,3–14,1 A` (`FAIL`) | **PASS** (`20 µm`) / **MARGINAL** (`18 µm`) |
| **Fáze `MU1..MW4` (celkem/síť min)** | `23–25×` `0,60/0,30` | `28,6` RMS | 42,8–46,6 A | **32,1–34,9 A** | **30,1–32,8 A** | **`1,12×` / `1,05×`** | v2: `8–10` ks (`FAIL`) | **PASS** |
| **`J2.2` `GND` (`r ≤ 15 mm` / klastr)** | `56` (`60`)× `0,80/0,40` | `100–120` špička* | 122,1 (`130,9`) A | **91,6 (`98,2`) A** | **86,0 (`92,1`) A** | `0,76–0,82×` (`*`+THT) | v2: **`0`** (`FAIL`) | **PASS** (*THT spojuje přímo `In1–In3` `Solid`*) |
| **`C14.2` `GND` (`r ≤ 8 mm`)** | `25×` `0,80/0,40` | `~30–40` ripple | 54,5 A | **40,9 A** | **38,4 A** | **`1,02×` / `0,96×`** | v2: `~3` (`FAIL`) | **PASS** (*+THT `Solid` `In1–In3`*) |
| **`D6.2` `GND` (`r ≤ 3 mm` střed / okraj)** | `4` (`19`)× `0,80/0,40` | TVS špička | 8,7 (`41,4`) A | **6,5 (`31,1`) A** | **6,1 (`29,2`) A** | `≥2` práh: **`9,5×`** | v2: **`0`** (`FAIL`) | **PASS** (`19×` ≤ `3 mm` od okraje padu!) |
| **`+BATT_IN` (`J2.1 → R4.1`, celkem)** | `90×` `0,60/0,30` | `~75–90` (`75 %` ze `120 A`†) | 167,6 A | **125,7 A** | **117,9 A** | **`1,40×` / `1,31×`** | v2: `15×` (`21,2 A`, `FAIL`) | **PASS** (`36×` ≤ `15 mm` od `R4.1`) |
| **`+BATT` lokálně u `R4.4` (`≤10 / ≤12 mm`)** | `60` (`76`)× `0,60/0,30` | `100–120` špička | 111,8 (`141,6`) A | **83,8 (`106,2`) A** | **78,6 (`99,6`) A** | **`0,84–1,06×` (@100 A)** | v2: `33×` (`46,6 A`, `FAIL`) | **PASS** (`≤100 A`) / **MARGINAL** (`120 A` trvale) |
| **`+BATT` celkem na desce** | `173×` `0,60/0,30` | `100–120` špička | 322,2 A | **241,7 A** | **226,7 A** | **`2,01×` / `1,89×`** | v2: `121×` (`170,8 A`) | **PASS** |
| **Drain VIP `Q3/Q9/Q15/Q21` (in-pad)** | `6×` `0,60/0,30` / FET | `11,7` (`1/3` z `35 A`)‡ | 11,2 A | **8,4 A** | **7,9 A** | `0,72×` in-pad‡ | v2: **`0`** (`FAIL`) | **PASS** (*sdílený `F.Cu` pour `17–23` via/ESC*) |
| **Kvadrant ESC `+BATT` (`ESC1..4`)** | `17–23×` `0,60/0,30` | `35` špička / `28,6` RMS | 31,7–42,8 A | **23,7–32,1 A** | **22,3–30,1 A** | `0,83–1,12×` vs RMS | `ESC2` sdílí `Z00` (`69` via) | **PASS** (`ESC1/3/4`) / **MARGINAL** (`ESC2` min) |
| **LS FET `Q4/Q10/Q16/Q22/Q24` `GND`** | `4–8×` ≤ `3 mm` (`16–20×` ≤ `5 mm`) | `11,7` / FET (`28,6` RMS/ESC) | 29,8–37,3 A (≤5 mm) | **22,4–27,9 A** (≤5 mm) | **21,0–26,2 A** | **`1,91×` / `1,79×`** | `21–24` via/kvadrant | **PASS** (`Q4` má `4` ≤ `3 mm`, `19` ≤ `5 mm`) |
| **`GND` celkem na desce** | `180×0,6` + `60×0,8` | `100–120` špička | 466,2 A | **349,6 A** | **328,0 A** | **`2,91×` / `2,73×`** | v2: `102×` (`143,9 A`) | **PASS** |

*\*`J2.2` je THT (`Ø 3,75 mm` vrták / `Ø 6,0 mm` pad) napojený `Solid` přímo na `In1–In3.Cu`, takže `56–60× 0,80/0,40 mm` prokovy proud jen rozrovnávají mezi `F.Cu`, `B.Cu` a vnitřními rovinami.*
*†`+BATT_IN` vede po 4 vrstvách (`F.Cu, In2, In3, B.Cu`); `B.Cu` napájí `R4.1` přímo (~25 % proudu), zbylých ~75 % (`90 A` @ `120 A`) přechází přes `90` prokovů.*
*‡Všechny 3 HS MOSFETy každého ESC leží na jedné společné `F.Cu` Drain ploše (`Z00/Z04/Z07/Z11`, `114–165 mm²`) s `29–69` `+BATT` prokovy; `6×` VIP v `Q3/Q9/Q15/Q21` přímo snižuje tepelný a elektrický odpor pod prostředním FETem.*

---

### 3.2 Conductor Properties (`saturn.py calculate conductor-properties`) + Ohmův zákon @ `85 °C`

**Porovnání Varianta B (`1 oz` vnější / `1 oz` vnitřní) vs. rozpočtová varianta (`1 oz` vnější / `0,5 oz` vnitřní)** při zatížení **`60 A` (visení/let) / `100 A` / `120 A` (špička)**.
*(Saturn V8.48: `IPC-2152 with modifiers`, `T_amb = 25 °C`, `PCB = 62,99 mil`, `Bare PCB`, `Plane Present = Yes`; analytický Ohm: `ρ_20 = 1,724×10⁻⁸ Ω·m`, `ρ_85 = 2,164×10⁻⁸ Ω·m`.)*

| Úsek sběrnice / geometrie | Měď | `ΔT` [°C] | `I_steady` Saturn [A] | `R_DC` Saturn / Ohm `85°C` [mΩ] | `ΔV` @ `60 / 100 / 120 A` [mV] (Saturn / `85°C`) | **`P_loss` @ `60 / 100 / 120 A` [W]** (`85 °C`) | Verdikt |
|---|---|---:|---:|---:|---|---:|---|
| **`In4.Cu + In3.Cu` východ** (`R4.4→ESC2/4`, `W_eff=60 mm`, `L=20 mm`) | **`1 oz` (Var B)** | 20 / 30 | **43,20 / 56,43** | `0,210 / 0,206` | `12,3 / 21,3 / 25,5` (Sat) · `12,4 / 20,6 / 24,7` (`85°C`) | **`0,74 / 2,06 / 2,97 W`** | **PASS** (Var B) |
| `In4.Cu + In3.Cu` východ (`W_eff=60 mm`, `L=20 mm`) | `0,5 oz` (Budget) | 20 / 30 | 28,90 / 37,33 | `0,410–0,430 / 0,412` | `24,6 / 42,5 / 51,0` (Sat) · `24,7 / 41,2 / 49,5` (`85°C`) | `1,48 / 4,12 / 5,94 W` | **MARGINAL** |
| **`In4.Cu` středový most** (`x=172..180`, `W=44 mm`, `L=20 mm`, **50 % proudu = `30/50/60 A`**) | **`1 oz` (Var B)** | 20 / 30 | **36,09 / 46,90** | `0,280–0,290 / 0,281` | `@30/50/60 A`: `8,4 / 14,1 / 16,9` (`85°C`; Sat `@60A: 17,4`) | **`0,25 / 0,70 / 1,01 W`** | **PASS** (Var B) |
| `In4.Cu` středový most (`W=44 mm`, `L=20 mm`, `30/50/60 A`) | `0,5 oz` (Budget) | 30 | 31,03 | `0,580 / 0,562` | `@30/50/60 A`: `16,9 / 28,1 / 33,7` (`85°C`; Sat `@60A: 34,8`) | `0,51 / 1,41 / 2,02 W` | **MARGINAL** |
| **`In4.Cu` hlavní tělo** (`40×40 mm`, srovnání s v2) | **`1 oz` (Var B)** | 20 / 30 | **34,15 / 44,31** | `0,620–0,640 / 0,618` | `37,0 / 63,8 / 76,6` (Sat) · `37,1 / 61,8 / 74,2` (`85°C`) | **`2,23 / 6,18 / 8,90 W`** | **PASS** (špičky) / **MARGINAL** (100 A trvale) |
| `In4.Cu` hlavní tělo (`40×40 mm`, srovnání s v2) | `0,5 oz` (Budget) | 20 / 30 | 22,85 / 29,32 | `1,230–1,280 / 1,237` | `73,9 / 127,6 / 153,1` (Sat) · `74,2 / 123,7 / 148,4` (`85°C`) | **`4,45 / 12,37 / 17,81 W`** | **FAIL** (`100–120 A`) |
| **`+BATT_IN` 4 vrstvy** (`J2.1→R4.1`, `9,5×25 mm`/vrstvu, `W_eq=38 mm`) | **`4× 1 oz` (Var B)** | 30 | **~75,2** (`4× 18,79`) | `0,420 / 0,407` | `24,4 / 40,7 / 48,8` (`85°C`; Sat 1L `@30A: 50,5`) | **`1,46 / 4,07 / 5,86 W`** | **PASS** (Var B) |
| `+BATT_IN` 4 vrstvy (`2× 1 oz` + `2× 0,5 oz`, `W_eq=28,5 mm`) | `1/0,5 oz` (Budget) | 30 | ~62,5 (`2×18,8+2×12,4`) | `0,560 / 0,542` | `32,5 / 54,2 / 65,1` (`85°C`) | `1,95 / 5,42 / 7,81 W` | **MARGINAL** |
| **Fázový rozliv motoru** (`F.Cu`+`B.Cu`, `5×10 mm`/vrstvu, `14,3 A`/vrstvu = `28,6 A` RMS) | **`1 oz` vnější** | 20 / 30 | **20,4 / 25,6** (`2×10,2 / 12,8`) | `0,62–0,64` (2L par.) | `17,7–18,3` (`@28,6 A` RMS) | **`0,51–0,52 W`** / fáze | **PASS** (pro `28,6 A` RMS) |

#### Tepelné můstky `1,5 mm` (`F.Cu`+`B.Cu`) + `Solid` (`In1–In3.Cu`) na `J2.2 / C14.2 / D6.2`
- **Saturn V8.48 pro 1 můstek (`L = 0,5 mm`, `1 oz`):**
  - **v3 (`W = 1,5 mm`):** `I_steady = 5,05 A` (`ΔT = 20 °C`) / **`6,22 A`** (`ΔT = 30 °C`), `R_DC = 0,21–0,22 mΩ` (`8×` můstků na `F.Cu`+`B.Cu` = **`40,4–49,7 A`** samostatně bez vnitřních vrstev!).
  - **v2 (`W = 0,5 mm`):** `I_steady = 2,63 A` (`ΔT = 20 °C`), `R_DC = 0,64 mΩ` → v3 můstek má **`3,0×` menší odpor** a **`1,92×` vyšší proudovou zatížitelnost**!
- **Celkový výstupní průřez `J2.2` (`Ø 6,0 mm` pad, obvod `18,85 mm`):**
  - **v2 (`5L × 4 × 0,5 mm` můstky, `1/0,5 oz`):** `A = 0,245 mm²` → `J @ 120 A = 489,8 A/mm²`, `R_85 = 0,0442 mΩ`, `P @ 120 A = 0,636 W` (**FAIL**).
  - **v3 Varianta B (`F/B 4× 1,5 mm` + `In1–In3 Solid 1 oz`):** `A = 0,420 + 1,979 = 2,399 mm²` (**`9,8×` v2**) → **`J @ 120 A = 50,0 A/mm²`**, `R_85 = 0,0045 mΩ`, **`P @ 120 A = 0,065 W`** (**PASS**!).
  - **v3 Budget (`F/B 4× 1,5 mm` + `In1–In3 Solid 0,5 oz`):** `A = 0,420 + 0,990 = 1,410 mm²` (**`5,8×` v2**) → `J @ 120 A = 85,1 A/mm²`, `R_85 = 0,0077 mΩ`, `P @ 120 A = 0,111 W` (**PASS**).
- **Doporučení pro objednávku JLCPCB (citlivost `1 oz` vs `0,5 oz` vnitřní):** Rozpočtová varianta **`1 oz` / `0,5 oz`** zdvojnásobuje ztráty na `+BATT` (`12,4–17,8 W` v `In4.Cu` při `100–120 A`, `I_steady` jen `29–37 A`) a hodí se výhradně pro klidné visení / laboratorní testy `≤ 50–60 A`. Pro plný cíl **`100–120 A` špiček** je jednoznačně doporučena **Varianta B (`1 oz` vnější / `1 oz` vnitřní měď)** (případně `2 oz` vnější / `1 oz` vnitřní, pokud je v rozpočtu).

---

### 3.3 Min Conductor Spacing (`saturn.py calculate min-conductor-spacing`, `verified`, IPC-2221C)

- **Napěťové pásmo:** **`16 - 30V`** (4S LiPo `16,8 V` max + špičky omezené `SMCJ18A` na `V_C ≤ 29,2 V`).

| Kategorie IPC-2221C | Popis | Min. mezera Saturn [mil] | Min. mezera [mm] | Pravidlo desky (`0,20 mm`) | Rezerva | Verdikt |
|---|---|---:|---:|---:|---:|---|
| **`B4`** (`B4 - Bare PCB`) | Vnější vodiče s maskou | **2,95** | **0,0749** | 0,20 mm | **2,67×** | **PASS** |
| **`B2`** (`B2 - Bare PCB`) | Vnější nekryté vodiče | **3,94** | **0,1001** | 0,20 mm | **2,00×** | **PASS** |
| **`B1`** (`B1 - Bare PCB`) | Vnitřní vodiče | **1,97** | **0,0500** | 0,20 mm | **4,00×** | **PASS** |
| **`A6`** (`A6 - Assembly`) | Nekryté vývody součástek | **5,12** | **0,1300** | 0,20 mm | **1,54×** | **PASS** |

*(Upozornění `pcb-expert` §3.7: IPC-2221C je funkční mezera, nikoli bezpečnostní izolace; nepájivá maska není bezpečnostní izolace.)*

---

### 3.4 Fusing Current (`saturn.py calculate fusing-current`, `verified`, Onderdonk)

- **Parametry:** `time_s = 1 s`, `Plating Thickness = Bare PCB` (adiabatický model holého měděného drátu, `t ≤ 5 s`; mez přetavení, **nikoli provozní zatížitelnost**).

| Šířka stopy [mm (mil)] | Měď | Průřez `A` (Saturn) [sq.mil] | `I_fuse` (`1 s`) [A] | Stav |
|---|---|---:|---:|---|
| `0,15 mm` (`5,91 mil`) | `1 oz` (`35 µm`) | **7,29** | **1,3640 A** | INFO |
| `0,20 mm` (`7,87 mil`) | `1 oz` (`35 µm`) | **10,04** | **1,8771 A** | INFO |
| `0,15 mm` (`5,91 mil`) | `0,5 oz` (`17,5 µm`) | **3,89** | **0,7278 A** | INFO |
| `0,20 mm` (`7,87 mil`) | `0,5 oz` (`17,5 µm`) | **5,26** | **0,9844 A** | INFO |

---

## 4. Analytické aktualizace výkonových a napájecích bloků (`Dron_ESC` v3)

### 4.1 Nový bočník `R4` — Bourns `CSS2H-3920R-L200FE` (`0,20 mΩ`, `12 W`, `±1 %`, `3920`) + `INA139` (`U1`) + `R5 = 100 kΩ`
- **Změna v2 → v3:** Nahrazení nestandardního `0,25 mΩ / 5 W` (`BVR4026`) standardním skladovým 4-vývodovým Kelvin bočníkem **Bourns `CSS2H-3920R-L200FE`** (`0,20 mΩ`, `12 W`, `±1 %`, `3920`, footprint `HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`) + **opravené připojení `R5.1` na `GND`**!
- **Převod a firmware:** `G = 1000 µA/V · R5 = 100 V/V` → citlivost **`20,0 mV/A`** (v2: `25,0 mV/A`). Plný rozsah ADC `3,30 V` = **`165,0 A`** (`+25 %` oproti v2 `132,0 A`).
  - **Betaflight parametr:** **`ibata_scale = 200`** *(jednotky `0,1 mV/A`: `20,0 mV/A → 200`)*.
- **Výkonová ztráta `P = I² · R4` a chyba vstupního offsetu `INA139` (`V_OS = ±0,2 mV` typ / `±1,5 mV` max → `±1,0 A` typ / `±7,5 A` max):**

| Proud `I` [A] | `V_SENSE` [mV] | `V_OUT` [V] | `P_R4` [W] | Rezerva vůči `12 W` | Max. chyba z `V_OS` (`±7,5 A`) | Poznámka |
|---:|---:|---:|---:|---:|---:|---|
| 35 | 7,00 | 0,700 | 0,245 | **49,0×** | **±21,4 %** | Nižší relativní přesnost při nízkém proudu (kalibrovat nulový offset) |
| 60 | 12,00 | 1,200 | 0,720 | **16,7×** | ±12,5 % | Cestovní let / visení |
| **100** | 20,00 | 2,000 | **2,000** | **6,00×** | ±7,5 % | v2: `2,50 W / 5 W` (`2,0×`) → **`3×` vyšší výkonová rezerva** |
| **120** | 24,00 | 2,400 | **2,880** | **4,17×** | ±6,25 % | v2: `3,60 W / 5 W` (`1,39×`) → **`3×` vyšší výkonová rezerva** |
| **165 (FS)** | 33,00 | 3,300 | **5,445** | **2,20×** | ±4,5 % | Saturace ADC `3,3 V` (i v saturaci < `46 %` výkonového ratingu!) |

- **Filtrace a ochrana ADC:** `R_th ≈ 100 kΩ`, `C10 = 100 nF` (ESC) + `C27 = 100 nF` (FC) → `f_-3dB = 15,92 Hz` (samotné ESC) / `7,96 Hz` (s FC). Při přetížení nad `165 A` saturuje `INA139` k `~8,8 V`; sériový odpor `R6 (1 kΩ) + FC R18 (1 kΩ) = 2 kΩ` omezuje proud do ochranné diody `BAT54S` na FC na bezpečných `2,58 mA` (`PA0 ≈ 3,65 V`).
- **Verdikt:** **PASS** pro výkon a rozsah (`6,0× / 4,17×` rezerva), **MARGINAL** pro přesnost při nízkých proudech (`±7,5 A` max z `V_OS` `INA139`; doporučena SW kalibrace offsetu `ibata_offset` v Betaflightu a doplnění přesného MPN `CSS2H-3920R-L200FE` + LCSC kódu do `Dron_ESC_BOM.csv`).

### 4.2 LDO `U3` (`NCP718xSN330`, `TSOT-23-5`, `+10V_DRV → +3V3_ESC`)
- **Vzorec (`pcb-expert` §3.2 — odhad):** `P_D = (V_IN − V_OUT) · I_load`; `T_J = T_A + P_D · R_θJA`.
- **Vstupy (beze změny v3):** `V_IN = 10,0 V` nom (`10,2 V` max), `V_OUT = 3,30 V` (`3,234 V` min), `I_load = 35–45 mA` (`50 mA` wc: `4× STM32G071KBUxN` + `LED D5` `1,3 mA` + pull-upy), `R_θJA = 235 °C/W` (JEDEC 1s0p) / `~165 °C/W` (odhad 6L), `T_J_op_max = 125 °C` (`150 °C` abs).
- **Výsledek:** `P_D = 0,235–0,302 W` (`0,348 W` wc) → při `T_A = 60 °C` (ohřátý prostor u sousedního `TPS54331D` `U2`) `T_J(JEDEC) = 115,1–130,9 °C` (`141,9 °C` wc), odhad 6L `~98,7–109,7 °C` (`115,3 °C` wc).
- **Nález v3:** Pin `4` (`NC`) je v `Dron_ESC.kicad_pcb` nadále `unconnected-(U3-NC-Pad4)` (chybí tepelné připojení na `GND`). **Verdikt: MARGINAL** — povinně ověřit termokamerou při zátěžovém testu.

### 4.3 Bootstrap `470 nF` (`12× C27..C84` + `12× BAT46W`)
- **Vstupy:** `BSC028N06LS3` `Q_g = 132 nC` typ / `175 nC` max (`@ 10 V`), `C_iss = 10 nF`, `V_BS0 = 10,0 − 0,45 = 9,55 V`, `C_BS = 470 nF 0603` (derating `-40 %` typ = `282 nF`; worst-case `-50 %` DC bias & `-10 %` tol. = `211,5 nF`).
- **Výsledek:** `ΔV = 0,281 / 0,372 V` nom · **`0,468 V` typ / `0,827 V` worst-case** → **`V_BS_min_wc = 8,72 V`** (rezerva **`+4,22 V`** nad `FD6288Q` `V_BSUV- max = 4,5 V`; `C_BS_eff / C_iss = 21,1× ≥ 10×`).
- **Verdikt:** **PASS** (elektricky), **podmíněno doplněním `≥ 25–50 V X7R` do `Dron_ESC_BOM.csv`** (v BOM je dosud jen holé `470nF` bez napěťové třídy a dielektrika!).

### 4.4 `BSC028N06LS3` (`Q1..Q24`) + `FD6288Q` (`R_G = 10 Ω`) — dead-time a ztráty
- **Spínání vs. HW dead-time:** `R_G = 10 Ω` bez paralelní turn-off diody + `FD6288Q` (`I_OH ≈ 0,7 A`, `I_OL ≈ 1,0 A`) → `t_chg ≈ 330–757 ns`, **`t_dischg ≈ 350–660 ns`** oproti internímu HW dead-time `FD6288Q` jen **`100 ns min / 200 ns typ`**.
- **Vodivé a gate ztráty:** `P_cond @ 35 A = 1,72 W/FET` (`25 °C`) / **`2,39 W/FET` (`100 °C`)** = **`4,78 W` / motor** (`~19,1 W` pro 4 motory + spínací ztráty); `P_gate (24 FET, 48 kHz) = 0,76 W` (`76 mA` z `+10V_DRV`).
- **Verdikt: MARGINAL** — v AM32 **povinně nastavit softwarový dead-time ≥ `500 ns`** a před připojením zátěže změřit překryv `HO`/`LO` + `PHASE` osciloskopem.

---

## 5. Předpoklady, omezení a neověřené oblasti

1. **`pcb-toolkit.exe` chybí** → `pcba.py solve` / `corners` jsou **NEOVĚŘENO**; všechny kritické výpočty byly provedeny živě v **Saturn PCB Toolkit V8.48.0** a ověřeny analyticky.
2. **Saturn `Via Properties`** běží se sdíleným nastavením `ΔT = 20 °C`, `T_amb = 22 °C`, `E_r = 4,6`; hodnoty pro `ΔT = 10 °C` jsou škálovány vztahem `(10/20)^0,44`.
3. **Analytické modely** (`IPC-2152`, `IPC-2221C`, `Onderdonk`, `T_J = T_A + P·R_θJA`) nenahrazují 3D elektro-tepelnou FEM simulaci ani měření termokamerou — `100–120 A` je hodnoceno jako krátkodobá letová špička, nikoli nekonečně dlouhá trvalá zátěž bez chlazení vzduchem.
4. **Neověřené v BOM:** `Dron_ESC_BOM.csv` nemá vyplněné `LCSC Part #` ani napěťové třídy/dielektrika (`470 nF 0603` musí být `≥ 25–50 V X7R`; `R4` musí být přesný MPN `CSS2H-3920R-L200FE`).
