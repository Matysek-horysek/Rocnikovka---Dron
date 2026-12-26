# HORNET-KM v2 — Verifikace nástrojů, živé výpočty Saturn PCB Toolkit V8.48 a analytické výpočty

- **Datum běhu:** 2026-12-26
- **Režim:** striktně read-only vůči všem KiCad projektům (`Dron_ESC`, `Dron`, `Dron_Controler`, `Dron_GPS`)
- **Projektové parametry:** 4S LiPo (`16,8 V` max / `14,8 V` nom), `Dron_ESC` 6-vrstvá `1,6 mm` (`30–35 A` / motor testovací cíl, `100–120 A` špičkově celá sběrnice), `Dron` / `Dron_Controler` / `Dron_GPS` 4-vrstvé `1,6 mm`.
- **Strojová tabulka všech výpočtů:** [CALCULATIONS_RAW.csv](file:///C:/Users/matya/Desktop/Dron_ESC/pcb-review/v2-20261226-2054/CALCULATIONS_RAW.csv) (41 záznamů, UTF-8).

---

## 1. Verifikace nástrojů a provedené nedestruktivní opravy

### 1.1 Stav nástrojů na tomto PC

| Nástroj / komponenta | Cesta / verze | Stav | Poznámka |
|---|---|---|---|
| **Python 3.13.12** (`scoop`) | `C:\Users\matya\scoop\apps\python313\current\python.exe` | **PASS** | `win32gui`, `win32event`, `pywinauto 0.6.9`, `Pillow 13.0.0` OK |
| **Saturn PCB Toolkit (živé GUI)** | `V8.48.0` (PID `21652`), `PCB Toolkit V8.48.exe` | **PASS** | 19/19 tabů rozpoznáno (`unknown=[]`, `missing=[]`), ověřená verze |
| **`saturn.py`** | `C:\Users\matya\Desktop\CLAUDE\CLAUDE\skills\saturn-pcb\saturn.py` | **PASS (po opravě)** | `doctor` hlásí `ok: false` jen kvůli chybějícímu `pcb-toolkit.exe`; **všech 29 živých výpočtů Saturn V8.48 prošlo (`29/29 OK`)** |
| **`pyautogui`** | volitelný fallback | **WARNING (chybí)** | Wrapper používá Win32 zprávy, ne `pyautogui` — neblokuje |
| **KiCad CLI & Python (`pcbnew`)** | `KiCad 10.0.1` (`C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`) | **PASS** | Rozpoznáno v `saturn.py doctor` i `pcba.py doctor` |
| **`pcba.py` (`kicad-summary`, `kicad-net`)** | `C:\Users\matya\Desktop\CLAUDE\CLAUDE\skills\pcb-analysis\pcba.py` | **PASS** | Fungují nativně (read-only S-expression parser, nepotřebují `pcb-toolkit.exe`) |
| **`pcba.py` (`solve`, `corners`)** | dtto | **BLOKOVÁNO** | Vyžadují `pcb-toolkit.exe` → vrací `TOOL_MISSING` (u `z0` uvnitř bisekce `NO_SOLUTION_IN_LIMITS`) |
| **`pcba.py doctor` → `saturn` / `python-wrapper`** | `pcbtools/route.py` | **PATH MISMATCH** | `route.py` hledá `C:\Users\matya\.claude\skills\saturn-pcb\saturn.py`, zatímco skilly jsou v `C:\Users\matya\Desktop\CLAUDE\CLAUDE\skills\` |
| **`pcb-toolkit.exe` (Rust CLI)** | hardcoded `C:\Users\jpuks\pcb-toolkit\target\release\pcb-toolkit.exe` | **CHYBÍ** | Není nainstalován ani pod `C:\Users\matya\pcb-toolkit`; hardcoded cesta autora (`jpuks`) v `pcbtools/tk.py` a `saturn_cli/cli.py` |
| **`cli-anything` plugin** | hardcoded `C:\Users\jpuks\.claude\...` | **INFO (nepoužívá se)** | Dle `saturn-pcb/SKILL.md` není pro uzavřený Delphi Saturn použitelný |
| **`kicad-happy` skripty** | `C:\Users\matya\Desktop\CLAUDE\CLAUDE\plugins\marketplaces\kicad-happy\skills\` | **PASS** | Čistý Python bez externích závislostí |

### 1.2 Provedené nedestruktivní opravy / provozní nálezy
1. **Chyba falešného dialogu z Delphi hover tooltipu v `saturn_cli/winutil.py` (opraveno):**
   - Při běhu `saturn.py calculate` nad oknem Saturnu způsobil kurzor myši nad ovládacími prvky zobrazení Delphi tooltipu (`THintWindow`: `"Layer or passive circuit selection."`) a `SysShadow`. Funkce `owned_popups()` v `C:\Users\matya\Desktop\CLAUDE\CLAUDE\skills\saturn-pcb\saturn_cli\winutil.py` (ř. 211) filtrovala jen `TApplication`, takže tooltip vyhodnotila jako modální dialog (`DIALOG`).
   - **Nedestruktivní oprava:** Do výjimek v `owned_popups()` přidány pouze ne-modální třídy tooltipu/stínu `("TApplication", "THintWindow", "SysShadow")`. Skutečné modální dialogy (`#32770`, `TMessageForm`) zůstávají nadále přísně hlídané. Po úpravě proběhlo **29/29 živých výpočtů Saturn V8.48 bez chyby**.
2. **Minimalizované Delphi okno (`TApplication`):**
   - Při minimalizaci Saturnu na lištu Delphi skryje `TForm1` (`IsWindowVisible=0`) a minimalizuje `TApplication` (`IsIconic=1`), což způsobí `ElementNotFoundError` v `pywinauto` UIA při hledání `Tab`. Obnovení `TApplication` (`SW_RESTORE`) + `SW_SHOWNOACTIVATE` na `TForm1` tento stav spolehlivě řeší.
3. **Žádné úpravy uživatelských souborů KiCadu ani nebezpečné instalace balíčků nebyly provedeny.**

---

## 2. Živé výpočty Saturn PCB Toolkit V8.48

> **Důležitá poznámka k metodice:** Všechny hodnoty v tabulkách označené **`Saturn V8.48 (GUI live)`** byly přečteny přímo z běžící instance **Saturn PCB Toolkit V8.48.0** přes `saturn.py calculate --set ...` (s blankováním výstupů a readback verifikací). Kalkulačky `via-properties`, `min-conductor-spacing`, `fusing-current` a `conductor-impedance` mají status `verified`; `differential-pairs` a `conductor-properties` mají status `implemented` (v2 pozicové mapování) a byly nezávisle křížově ověřeny analytickými vzorci.

### 2.1 Via Properties (`saturn.py calculate via-properties`, `verified`)

- **Společné podmínky (živý panel `Options` v Saturn V8.48):** `Layer Set = Multi Layer`, `Property Selection = Via Properties`, `Units = Imperial`, výška desky `h = 62,99 mil` (`1,60 mm`), **`ΔT = 20 °C`**, **`T_amb = 22 °C`**, **`E_r = 4,6`**, model: **`IPC-2152 with modifiers`**.
- Pro porovnání proveden i běh s minimálním pokovením otvoru dle JLCPCB (`18 µm = 0,71 mil`) vedle nominálních `0,8 mil` (`20,32 µm`).

| Varianta prokovu | Pad / Hole / Antipad [mm (mil)] | Plating [mil (µm)] | `I_via` [A] (`ΔT=20°C`) | `R_DC` [mΩ] | `L_via` [nH] | `C_via` [pF] | `Z_via` [Ω] | `A` [sq.mil] | `P_diss` @ `I_via` [mW] | `f_res` [MHz] |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Současný `0,60/0,30 mm`** | `0,60 / 0,30 / 0,90` (`23,62 / 11,81 / 35,43`) | `0,80` (`20,3`) | **1,8816** | **1,70** | **1,2993** | 0,8171 | 39,876 | 31,69 | 6,00 | 4884,6 |
| **Kandidát `0,80/0,40 mm`** | `0,80 / 0,40 / 1,10` (`31,50 / 15,75 / 43,31`) | `0,80` (`20,3`) | **2,2030** (`+17,1 %`) | **1,29** (`-24,1 %`) | **1,2071** (`-7,1 %`) | 1,0897 | 33,283 | 41,59 | 6,27 | 4388,2 |
| `0,60/0,30 mm` (min. JLCPCB) | `0,60 / 0,30 / 0,90` (`23,62 / 11,81 / 35,43`) | `0,71` (`18,0`) | **1,7485** (`-7,1 %`) | **1,92** | 1,2993 | 0,8171 | 39,876 | 27,93 | 5,88 | 4884,6 |
| `0,80/0,40 mm` (min. JLCPCB) | `0,80 / 0,40 / 1,10` (`31,50 / 15,75 / 43,31`) | `0,71` (`18,0`) | **2,0492** (`+17,2 %`) | **1,46** | 1,2071 | 1,0897 | 33,283 | 36,71 | 6,14 | 4388,2 |

- **Nezávislý analytický cross-check:**
  - `L = 0,2 · h · [ln(4h/d) + 1]` nH (`h, d` v mm): pro `0,30 mm` → **`1,299 nH`** (Saturn `1,2993 nH`, shoda `0,02 %`); pro `0,40 mm` → **`1,207 nH`** (Saturn `1,2071 nH`, shoda `0,01 %`).
  - `R = ρ · h / [π · (d + t) · t]`: pro `0,30 mm / 20,32 µm` vychází `1,349 mΩ` při `20 °C` a `1,694 mΩ` při `85 °C` (Saturn `1,70 mΩ` při ohřátém válci); pro `0,40 mm` `1,028 mΩ` (`20 °C`) / `1,291 mΩ` (`85 °C`, Saturn `1,29 mΩ`).
  - Přepočet pro konzervativní `ΔT = 10 °C` (`I ∝ ΔT^0,44`): `0,60/0,30 mm` ≈ **`1,39 A`**, `0,80/0,40 mm` ≈ **`1,62 A`**.

#### Srovnání se skutečnými počty via na `Dron_ESC.kicad_pcb` (447 via, všechny `0,60/0,30 mm`)

*(Reálný faktor nerovnoměrného sdílení proudu mezi paralelními prokovy: `k_share = 0,75`, viz `pcb-expert` §3.5.)*

| Síť na `Dron_ESC` | Skutečný počet via (`0,60/0,30`) | Proud cíl [A] | Kapacita ideální (`N × 1,88 A`) | Kapacita derated (`0,75×`) | Zatížení / via [A] | Potřeba `0,60/0,30` (derated) | Potřeba `0,80/0,40` (derated) | Verdikt |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| **Fáze min (`ESC2/V`, `ESC4/W`)** | **8** | 30–35 (`28,6` RMS*) | 15,05 A | **11,29 A** | 3,75–4,38 A | 21–25 ks (20 RMS) | 18–21 ks (17 RMS) | **FAIL** |
| **Fáze typ (`7×` fáze)** | **9** | 30–35 (`28,6` RMS*) | 16,93 A | **12,70 A** | 3,33–3,89 A | 21–25 ks | 18–21 ks | **FAIL** |
| **Fáze max (`3×` fáze)** | **10** | 30–35 (`28,6` RMS*) | 18,82 A | **14,11 A** | 3,00–3,50 A | 21–25 ks | 18–21 ks | **FAIL** |
| **`+BATT_IN` (před `R4`)** | **15** | ~50–60 (`50 %` z `F.Cu`→`B.Cu`) | 28,22 A | **21,17 A** | 3,33–4,00 A | 35–43 ks | 30–36 ks | **FAIL** |
| **`+BATT` lokálně u `R4.4` (`≤10 mm`)** | **33** | 100–120 špičkově | 62,09 A | **46,57 A** | 3,03–3,64 A | 71–85 ks | 61–73 ks | **FAIL** |
| **`+BATT` celkem na desce** | **121** | 100–120 špičkově | 227,67 A | **170,76 A** | 0,83–0,99 A | 71–85 ks | 61–73 ks | **PASS (globálně)**† |
| **`GND` celkem na desce** | **102** | 100–120 špičkově | 191,92 A | **143,94 A** | 0,98–1,18 A | 71–85 ks | 61–73 ks | **PASS**‡ |

*\*V 6-krokové BLDC komutaci vede každá fáze 2/3 cyklu (`I_phase_RMS = √(2/3)·I_motor = 0,816 × 35 A = 28,6 A`), přesto je 8–10 via výrazně poddimenzováno.*
*†Globální počet `+BATT` via stačí, ale existují 2 lokální úzká hrdla: přechod `R4.4` (`B.Cu`) → `In4.Cu` (33 via do 10 mm) a `0` via přímo v Drain padech MOSFETů.*
*‡`J2.2` (XT60 `GND`) je THT a spojuje přímo všech 5 GND vrstev (`F.Cu`, `In1..In3.Cu`, `B.Cu`); v krčku u `C14` (`x ≥ 200 mm`) jsou ale jen 3 stitching via — doporučeno doplnit.*

---

### 2.2 Min Conductor Spacing (`saturn.py calculate min-conductor-spacing`, `verified`, IPC-2221C)

- **Napěťové pásmo:** **`16 - 30V`** (4S LiPo `16,8 V` max + rezerva pro spínací špičky do `30 V`, omezeno `SMF18A`/`SMCJ18A` `V_C = 29,2 V`).

| Kategorie IPC-2221C | Popis | Min. mezera Saturn [mil] | Min. mezera [mm] | Pravidlo desky (`Default`) | Rezerva | Verdikt |
|---|---|---:|---:|---:|---:|---|
| **`B4`** (`B4 - Bare PCB`) | Vnější vodiče s trvalým krytím (nepájivá maska) | **2,95** | **0,0749** | 0,20 mm | **2,67×** | **PASS** |
| **`B2`** (`B2 - Bare PCB`) | Vnější nekryté vodiče (do 3050 m n. m.) | **3,94** | **0,1001** | 0,20 mm | **2,00×** | **PASS** |
| **`B1`** (`B1 - Bare PCB`) | Vnitřní vodiče | **1,97** | **0,0500** | 0,20 mm | **4,00×** | **PASS** |
| **`A6`** (`A6 - Assembly`) | Vnější nekryté vývody součástek (osazení) | **5,12** | **0,1300** | 0,20 mm | **1,54×** | **PASS** |

> **Poznámka (`pcb-expert` §3.7):** IPC-2221C pokrývá funkční elektrické odstupy, nikoli bezpečnostní izolaci. Nepájivá maska není bezpečnostní izolace; pro 4S LiPo v prostředí dronu (vibrace, vlhkost, prach) je vhodné u holých `+BATT` / `GND` a fázových padů držet reálně ≥ `0,25–0,30 mm`.

---

### 2.3 Fusing Current (`saturn.py calculate fusing-current`, `verified`, Onderdonk)

- **Parametry:** `time_s = 1 s`, `Plating Thickness = Bare PCB` (čistá 1 oz resp. 0,5 oz měď bez dodatečného pokovení).

| Šířka stopy [mm (mil)] | Měď | Průřez `A` (Saturn, vč. etch faktoru) [sq.mil] | Přetavovací proud `I_fuse` (`1 s`) [A] | Stav |
|---|---|---:|---:|---|
| `0,15 mm` (`5,91 mil`) | `1 oz` (`35 µm`) | **7,29** | **1,364 A** | INFO |
| `0,20 mm` (`7,87 mil`) | `1 oz` (`35 µm`) | **10,04** | **1,8771 A** | INFO |
| `0,15 mm` (`5,91 mil`) | `0,5 oz` (`17,5 µm`, vnitřní) | **3,89** | **0,7278 A** | INFO |
| `0,20 mm` (`7,87 mil`) | `0,5 oz` (`17,5 µm`, vnitřní) | **5,26** | **0,9844 A** | INFO |

> **Poznámka:** Onderdonkův vzorec modeluje holý měděný drát ve vzduchu (adiabatický ohřev k `1083 °C` bez odvodu tepla do FR4, určeno pro `t ≤ 5 s`). Je konzervativní, ale dokládá, že nejištěná signálová stopa `0,15–0,20 mm` napojená přímo na `+BATT` (např. `VBAT_SENSE`, `BEMF`, feed k `TPS54331`) se při zkratu okamžitě přepálí jako pojistka — před jakýmkoli děličem/snímáním je správné držet krátký odbočný úsek a rezistory blízko `+BATT`.

---

### 2.4 Měděné roviny `In4.Cu` (`+BATT`) a `In1.Cu` (`GND`) — `0,5 oz` vs `1 oz` vs `2 oz` (`35 A / 100 A / 120 A`)

#### Změřená geometrie vylitých zón přímo z `Dron_ESC.kicad_pcb`
- **`+BATT` (`In4.Cu`):** jediná spojitá vnitřní napájecí vrstva! V krčku za shuntem (`x = 209..221 mm`) má šířku **`23,0 mm`** (efektivně ~**`20 mm`** po odečtení antipadů prokovů); v hlavním těle ESC (`x = 145..205 mm`) **`40,2–49,0 mm`** (efektivně ~**`40 mm`**). Doplněna pouze menšími lokálními ostrovy na `F.Cu`/`B.Cu`.
- **`GND` (`In1.Cu` + `In2.Cu` + `In3.Cu` + `F.Cu` + `B.Cu`):** `In1.Cu` má `23,0 mm` v krčku a `35,5–48,8 mm` v těle, ale **paralelně s ní vedou celé roviny `In2.Cu` a `In3.Cu` + rozlití na `F.Cu` a `B.Cu`** → efektivní průřez `GND` je **≥ 3× větší než `+BATT`**. Kritickým úzkým hrdlem je proto jednoznačně **`In4.Cu` (`+BATT`)**.

#### A) Živé výsledky Saturn V8.48 (`conductor-properties`, `IPC-2152 with modifiers`, `T_amb = 25 °C`, `PCB = 62,99 mil`)

| Vrstva / geometrie | Měď | `ΔT` [°C] | `I_steady` (Saturn) [A] | `R_DC` (Saturn) [mΩ] | `ΔV` @ zátěž [mV] | `P_loss = I²·R_DC` @ zátěž [W] | Verdikt (`100/120 A` peak, `35 A` větev) |
|---|---|---:|---:|---:|---:|---:|---|
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`0,5 oz`** | 20 | **14,98** | 2,46 | 246,5 (`@100 A`) | **24,60 W** (`@100 A`) | **FAIL** |
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`1,0 oz`** | 20 | **22,39** | 1,23 | 123,3 (`@100 A`) | **12,30 W** (`@100 A`) | **FAIL** (trvale) |
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`2,0 oz`** | 20 | **34,34** | 0,62 | 61,7 (`@100 A`) | **6,20 W** (`@100 A`) | **FAIL** (trvale) / OK špička |
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`0,5 oz`** | 30 | **19,02** | 2,55 | 306,3 (`@120 A`) | **36,72 W** (`@120 A`) | **FAIL** |
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`1,0 oz`** | 30 | **28,74** | 1,28 | 153,2 (`@120 A`) | **18,43 W** (`@120 A`) | **FAIL** (trvale) / těsná špička |
| `In4.Cu` `+BATT`, `W=20 mm` (krček), `L=40 mm` | **`2,0 oz`** | 30 | **44,56** | 0,64 | 76,7 (`@120 A`) | **9,22 W** (`@120 A`) | **MARGINAL** (OK pro špičky) |
| `In4.Cu` `+BATT`, `W=40 mm` (tělo), `L=40 mm` | **`0,5 oz`** | 30 | **28,75** | 1,28 | 127,6 (`@100 A`) | **12,80 W** (`@100 A`) | **FAIL** |
| `In4.Cu` `+BATT`, `W=40 mm` (tělo), `L=40 mm` | **`1,0 oz`** | 30 | **43,45** | 0,64 | 63,8 (`@100 A`) | **6,40 W** (`@100 A`) | **MARGINAL** (OK hover + špičky) |
| `In4.Cu` `+BATT`, `W=40 mm` (tělo), `L=40 mm` | **`2,0 oz`** | 30 | **67,39** | 0,32 | 31,9 (`@100 A`) | **3,20 W** (`@100 A`) | **PASS** |
| Vnější větev 1 motoru, `W=10 mm`, `L=20 mm` | **`1,0 oz`** | 20 | **15,66** | 1,23 | 43,2 (`@35 A`) | **1,51 W** (`@35 A`) | **FAIL** (trvale 35 A) |
| Vnější větev 1 motoru, `W=10 mm`, `L=20 mm` | **`2,0 oz`** | 20 | **23,39** | 0,62 | 21,6 (`@35 A`) | **0,76 W** (`@35 A`) | **MARGINAL** (OK pro 28,6 A RMS) |

#### B) Nezávislý analytický Ohmův zákon (`ρ_20 = 1,724×10⁻⁸ Ω·m`, `ρ_85 = 2,164×10⁻⁸ Ω·m`) & IPC-2221A
- **Plošný odpor `R_sq = ρ / t` (`20 °C` / `85 °C`):**
  - `0,5 oz` (`17,5 µm`): **`0,985 / 1,237 mΩ/sq`** → pro `20 × 40 mm` (`2,0 sq`): `R_85 = 2,474 mΩ`, `P_85 = 3,03 W (@35 A) / 24,74 W (@100 A) / 35,62 W (@120 A)`, `ΔV @ 120 A = 296,8 mV`. (Shoda se Saturnem `2,46–2,55 mΩ` do `2 %`.)
  - `1,0 oz` (`35,0 µm`): **`0,493 / 0,618 mΩ/sq`** → pro `20 × 40 mm`: `R_85 = 1,237 mΩ`, `P_85 = 1,51 W (@35 A) / 12,37 W (@100 A) / 17,81 W (@120 A)`, `ΔV @ 120 A = 148,4 mV`.
  - `2,0 oz` (`70,0 µm`): **`0,246 / 0,309 mΩ/sq`** → pro `20 × 40 mm`: `R_85 = 0,618 mΩ`, `P_85 = 0,76 W (@35 A) / 6,18 W (@100 A) / 8,90 W (@120 A)`, `ΔV @ 120 A = 74,2 mV`.
- **IPC-2221A referenční šířky pro vnitřní vrstvu (`k = 0,024`, `ΔT = 30 °C`; upozornění: extrapolace nad 35 A je hrubý konzervativní odhad):**
  - `35 A`: `0,5 oz` → `59,6 mm`, `1 oz` → `29,8 mm`, `2 oz` → `14,9 mm`.
  - `100 A`: `0,5 oz` → `254,4 mm`, `1 oz` → `127,2 mm`, `2 oz` → `63,6 mm`.
  - `120 A`: `0,5 oz` → `327,2 mm`, `1 oz` → `163,6 mm`, `2 oz` → `81,8 mm`.
- **Závěr pro výrobu `Dron_ESC`:** Standardní 6-vrstvý stackup JLCPCB má vnitřní vrstvy jen **`0,5 oz` (`17,5 µm`)**, což při `100–120 A` generuje `13–36 W` jen v `In4.Cu` → **NEVHODNÉ (FAIL)**. Nutné objednat minimálně **`2 oz` vnější / `1 oz` vnitřní měď** (nebo přidat silovou sběrnici `+BATT` na druhou vrstvu / externí měděnou lištu); pro trvalé vysoké proudy `2 oz` vnitřní.

---

### 2.5 Impedance USB `0,127 mm` na `Dron` (`FC`) — živé Saturn V8.48

- **Změřená geometrie z `Dron.kicad_pcb`:** `F.Cu`, šířka `w = 0,127 mm` (`5,0 mil`), `1 oz` měď, délky `USB_D+ = 23,26 mm`, `USB_D- = 24,71 mm` (nesoulad `1,45 mm ≈ 8,5 ps`, 0 via). Dominantní paralelní úsek (`14,53 mm`) má mezeru **`s = 0,173 mm`** (`6,81 mil`), nejužší úsek (`3,54 mm`) **`s = 0,163 mm`** (`6,42 mil`).
- **Porovnání stackupů (`pcb-expert` §3.6 — výrobní stackup má přednost před KiCad nominálem!):**
  - **KiCad stackup v `Dron.kicad_pcb`:** `h = 0,100 mm` (`3,937 mil`), `E_r = 4,5` (odpovídá JLCPCB **`JLC04161H-3313`**, `h = 0,0994 mm`).
  - **Standardní JLCPCB 4L stackup `JLC04161H-7628`:** `h = 0,2104 mm` (`8,283 mil`), `E_r = 4,6` (výchozí při objednávce bez volby `3313`!).

| Model (Saturn V8.48) | Stackup (`h`, `E_r`) | Geometrie (`w`, `s`) | `Z_0` SE [Ω] | `Z_diff` [Ω] | `Z_odd / Z_even` [Ω] | `t_pd` [ps/in] | Odchylka vs `90 Ω ±10 %` | Verdikt |
|---|---|---|---:|---:|---|---:|---:|---|
| `conductor-impedance` (`verified`, 480 MHz) | KiCad `0,100 mm`, `4,5` | `w=0,127 mm` | **57,62** | — | — | 148,1 | — (`+15,2 %` vs 50 Ω) | MARGINAL |
| `conductor-impedance` (`verified`, 12 MHz) | KiCad `0,100 mm`, `4,5` | `w=0,127 mm` | **57,62** | — | — | 148,1 | — (`+15,2 %` vs 50 Ω) | MARGINAL |
| `conductor-impedance` (`verified`, 480 MHz) | **JLC 7628** `0,2104 mm`, `4,6` | `w=0,127 mm` | **80,84** | — | — | 146,4 | — (`+61,7 %` vs 50 Ω) | **FAIL** |
| `differential-pairs` (`impl. v2`, Edge Cpld Ext) | KiCad `0,100 mm`, `4,5` | `w=0,127`, `s=0,173` (dom.) | 52,69 | **95,78** | `47,89 / 57,98` | — | **`+6,4 %`** | **PASS** (na 3313) |
| `differential-pairs` (`impl. v2`, Edge Cpld Ext) | KiCad `0,100 mm`, `4,5` | `w=0,127`, `s=0,163` (min.) | 52,69 | **94,82** | `47,41 / 58,57` | — | **`+5,4 %`** | **PASS** (na 3313) |
| `differential-pairs` (`impl. v2`, Edge Cpld Ext) | **JLC 7628** `0,2104 mm`, `4,6` | `w=0,127`, `s=0,173` (dom.) | 78,65 | **123,01** | `61,50 / 100,58` | — | **`+36,7 %`** | **FAIL** (na 7628) |

- **Praktický dopad:** `STM32F405RGT6` používá USB 2.0 **Full-Speed** (`12 Mbps`, `t_r = 4–20 ns`), délka stopy `~24 mm` představuje jen `~0,14 ns` zpoždění (`≪ t_r / 6`), takže elektricky krátké vedení v praxi funguje i na `7628`. Chcete-li však korektních `~95 Ω` bez úprav PCB, zvolte při objednávce JLCPCB stackup **`JLC04161H-3313`** (`h = 0,0994 mm`).

---

## 3. Analytické výpočty napájecích a výkonových bloků (`Dron_ESC`)

### 3.1 LDO `NCP718xSN330` (`U3`, `TSOT-23-5`, `+10V_DRV → +3V3_ESC`)
- **Vzorec:** `P_D = (V_IN − V_OUT) · I_load`; `T_J = T_A + P_D · R_θJA` *(pozor dle `pcb-expert` §3.2: `T_J` přes `R_θJA` je pouze odhad, skutečná `R_θJA` závisí na rozlití mědi konkrétní 6L desky)*.
- **Vstupy:** `V_IN = 10,00 V` nom (`10,20 V` max, `U2 TPS54331D` `115k/10k`), `V_OUT = 3,30 V` nom (`3,234 V` min), `ΔV = 6,70 V` nom (`6,966 V` worst-case). Zátěž: `4× STM32G071KBUxN` @ 64 MHz (`~28–40 mA`) + LED `D5` (`R11 = 1 kΩ` → `1,3 mA`) + pull-up `R1` (`4,7 kΩ` → `<0,7 mA`) = **`30–45 mA`** (`50 mA` worst-case). Pouzdro `TSOT-23-5`: `R_θJA = 235 °C/W` (JEDEC 1s0p dle datasheetu), odhad pro 6L desku s měděnými rovinami `~165 °C/W`. Limity: `T_J_op_max = 125 °C`, `T_J_abs_max = 150 °C` (TSD `175 °C`).

| Scénář odběru | `I_load` [mA] | `P_D` nom / wc [W] | `ΔT` (JEDEC `235 °C/W`) | `T_J` @ `T_A=25°C` | `T_J` @ `T_A=50°C` | `T_J` @ `T_A=60°C` (JEDEC / wc) | `T_J` @ `T_A=60°C` (6L ~`165 °C/W`) | Verdikt |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Nízký odhad | 30 | `0,201 / 0,209` | `+47,2 °C` | 72,2 °C | 97,2 °C | 107,2 / 109,1 °C | 93,2 °C | PASS |
| Nominální odhad | 35 | `0,235 / 0,244` | `+55,1 °C` | 80,1 °C | 105,1 °C | 115,1 / 117,3 °C | 98,7 °C | PASS / těsné |
| Vyšší odhad | 45 | `0,302 / 0,314` | `+70,9 °C` | 95,9 °C | 120,9 °C | **130,9 / 133,7 °C** | 109,7 °C | **MARGINAL** |
| Worst-case špička | 50 | `0,335 / 0,348` | `+78,7 °C` | 103,7 °C | **128,7 °C** | **138,7 / 141,9 °C** | 115,3 °C | **MARGINAL** |

- **Závěr:** Při běžné teplotě na stole OK, ale uvnitř rámu dronu (kdy ESC MOSFETy a sousední `TPS54331D` `U2` ohřejí okolí `U3` na `60–70 °C`) se `T_J` přiblíží nebo překročí provozní mez `125 °C`. Doporučeno ověřit termokamerou při zátěžovém testu a pro budoucí revizi zvážit SOT-223 / DFN s EP nebo předřadný rezistor / napájení z `5 V`.

---

### 3.2 Shunt `R4` (`0,25 mΩ`, `BVR4026`) + `INA139` (`U1`) + `R5 = 100 kΩ` + `R6 = 1 kΩ`
- **Ověřené zapojení ve v2 `sch.json`:** `R4` (`0,25 mΩ`, `R_Shunt_Isabellenhuette_BVR4026`) mezi `+BATT_IN` (`R4.1`) a `+BATT` (`R4.4`), Kelvin `R4.2 → U1.3 (+)`, `R4.3 → U1.4 (-)`; výstup `U1.1` → `R5 = 100 kΩ` na `GND` a sériově `R6 = 1 kΩ` na `CURR_SENSE` (`C10 = 100 nF`, `D3 = SMF5V0A`, `TP5`, `J1.7`).
- **Převod:** `G = 1000 µA/V · R5 = 100 V/V` → **`25,0 mV/A`**. Plný rozsah ADC (`3,30 V`) = **`132,0 A`**.
- **Výkonová ztráta `P = I² · R4` a přesnost offsetu (`V_OS = ±0,2 mV` typ / `±1,5 mV` max → `±0,8 A` typ / `±6,0 A` max):**

| Proud `I` [A] | `V_SENSE` [mV] | `V_OUT` [V] | `P_R4` [W] | Max. chyba z `V_OS` (`±6,0 A`) | Poznámka |
|---:|---:|---:|---:|---:|---|
| 35 | 8,75 | 0,875 | 0,306 | **±17,1 %** | Nízký signál oproti doporučení TI `50–100 mV` |
| 60 | 15,00 | 1,500 | 0,900 | ±10,0 % | — |
| **100** | 25,00 | 2,500 | **2,500** | ±6,0 % | Bezpečně pod limitem `BVR4026` (`5 W @ T_K ≤ 95 °C`) |
| **120** | 30,00 | 3,000 | **3,600** | ±5,0 % | Rezerva výkonu `1,39×` (sledovat `T_K` pájecích ploch) |
| 132 (FS) | 33,00 | 3,300 | 4,356 | ±4,5 % | Saturace ADC `3,3 V` |

- **Filtrace:** `R_th ≈ 100 kΩ`, `C_tot = C10 (100 nF) + FC C27 (100 nF) = 200 nF` → **`f_-3dB = 7,96 Hz`** (`τ = 20 ms`; na samotném ESC `15,92 Hz`) — vhodné pro měření spotřeby mAh, pomalé pro rychlou nadproudovou ochranu.
- **Ochrana ADC při `I > 132 A`:** `U1` napájený z `+10V_DRV` může vyjet až k `~8,8 V`. `D3` (`SMF5V0A`, `V_BR = 6,4–7,0 V`) **neklampuje na `3,3 V`**; proud do ochranné diody `BAT54S` (`D7`) na FC omezuje až **`R6 (1 kΩ) + R18 (1 kΩ) = 2 kΩ`** na bezpečných `(8,8 − 3,65) / 2 kΩ = 2,58 mA` (napětí na pinu `PA0` ≈ `3,65 V`, přesně na hraně abs. max `STM32F405` `V_DD + 0,3 V = 3,6 V`). **Verdikt: MARGINAL.**

---

### 3.3 MOSFETy `BSC028N06LS3` (`Q1..Q24`) + `FD6288Q` + `C_BS = 470 nF` + `BAT46W`
- **Ověření opravy z v1 (12× `BAT46W` + `C_BS` zvýšeno `220 nF → 470 nF 0603`):**
  - `BSC028N06LS3`: `Q_g = 132 nC` typ / `175 nC` max (`@ V_GS = 10 V`), `C_iss = 10 nF`, `R_DS(on) = 2,8 mΩ` max (`25 °C`) / `~3,9 mΩ` (`100 °C`).
  - Počáteční bootstrap napětí: `V_BS0 = 10,0 V − V_f(BAT46W ≈ 0,45 V) = 9,55 V`.
  - Pokles `ΔV = Q_g / C_BS_eff`:
    - Nominální (`470 nF`): **`0,281 V`** typ / **`0,372 V`** max (`C_BS / C_iss = 47×`).
    - S DC-bias deratingem MLCC `0603` při `9,5 V` (`-40 %` typ → `282 nF`; `-50 %` DC bias + `-10 %` tol. worst-case → `211,5 nF`): **`0,468 V`** typ / **`0,827 V`** worst-case (`C_BS_eff / C_iss = 21,1× ≥ 10×`).
    - Minimální napětí `V_BS_min_wc = 9,55 − 0,83 = 8,72 V` → rezerva **`+4,22 V`** nad `FD6288Q` `V_BSUV- max = 4,5 V` (`4,1 V` typ) → **PASS** (v1 P0 blokátor vyřešen s velkou rezervou; nadále ověřit napěťovou třídu `470 nF 0603` ≥ `25–50 V X7R` v BOM).
- **Rychlost spínání vs. hardwarový dead-time `FD6288Q` (`MARGINAL`):**
  - S `R_G = 10 Ω` (bez paralelní turn-off diody) a výstupním odporem driveru `FD6288Q` (`I_OH ≈ 0,7 A`, `I_OL ≈ 1,0 A`, `R_drv ≈ 10–14 Ω`): průměrný nabíjecí proud `I_g_on ≈ 0,23–0,40 A` (`t_chg ≈ 330–757 ns`), vybíjecí proud přes `R_G = 10 Ω` bez diody `I_g_off ≈ 0,20 A` (`t_dischg ≈ 350–660 ns`), zatímco interní dead-time `FD6288Q` je jen **`100 ns min / 200 ns typ`**.
  - **Riziko shoot-through:** V AM32 **povinně nastavit softwarový dead-time ≥ `500 ns`** a před zatížením motorů ověřit na osciloskopu (`HO`/`LO` + `PHASE`).
- **Vodivé ztráty a spotřeba gate drive:**
  - Vodivé ztráty při `I_motor = 35 A` (6-step, 2 FETy v sérii, 50 % efektivní střída/FET): `P_cond = 0,5 · 35² · 0,0028 = 1,72 W/FET` (`25 °C`) / **`2,39 W/FET`** (`100 °C`), tj. **`4,78 W` / motor** (jen vodivé ztráty, celkem ~`19 W` pro 4 motory + spínací ztráty!).
  - Celkový příkon gate drive (`24 FETů`, `Q_g = 132 nC`, `10 V`, ~50 % aktivní spínání): **`0,38 W`** @ `24 kHz` / **`0,76 W`** @ `48 kHz` (`38–76 mA` z `+10V_DRV`, pro `TPS54331D` `3 A` bezproblémové).

---

## 4. Předpoklady, omezení a neověřené oblasti

1. **`pcb-toolkit.exe` chybí** → automatizované inverzní řešení (`pcba.py solve`) a corner analýza (`pcba.py corners`) jsou **NEOVĚŘENO / nedostupné**; nahrazeno živým **Saturn PCB Toolkit V8.48** a nezávislými analytickými výpočty.
2. **Saturn `Via Properties`** běží se sdíleným nastavením panelu `Options` (`ΔT = 20 °C`, `T_amb = 22 °C`, `E_r = 4,6`); hodnoty pro `ΔT = 10 °C` jsou analyticky škálovány (`I ∝ ΔT^0,44`).
3. **Analytické modely** (`Saturn`, `IPC-2152`, `IPC-2221A`, `Onderdonk`, `T_J = T_A + P·R_θJA`) nepředstavují 3D elektro-tepelnou FEM simulaci ani laboratorní měření — zátěž `100–120 A` je uvažována jako krátkodobá letová špička a vyžaduje termokamerové ověření na prototypu.
4. **Neověřené údaje z BOM:** přesný MPN / napěťová třída a dielektrikum (`X7R` vs `X5R` / `16 V` vs `50 V`) pro `12× 470 nF 0603` bootstrap kondenzátory (nutno ověřit v BOM, aby DC-bias derating nepřekročil uvažovaných `-50 %`).
