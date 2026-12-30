# ESC-B: délky tras, vzájemná poloha a rušení (Dron_ESC)

29. 12. 2026. Data: `HW/Dron_ESC/Dron_ESC.kicad_pcb` (kopie), délky v `ESC-B_delky.csv`.

## 1. Závěr
**PASS s podmínkou měření při oživení.** Délky a souběhy tras nejsou důvodem desku neobjednat, nenašel jsem P0 ani P1. Dvě rizika P2 (podkmit VS a falešné sepnutí) vycházejí hlavně ze spínání tranzistorů, délky tras je skoro nemění.

## 2. Nálezy

| ID | Záv. | Stav | Místo | Důkaz | Dopad | Oprava / ověření |
|---|---|---|---|---|---|---|
| ESC-B-01 | P2 | RIZIKO | VS piny U5, U7, U10, U12 (12, 15, 18), sítě MOTOR_x | Při vypnutí horního FETu z 35 A vychází di/dt asi 2,5–3,4 A/ns. Spodní část smyčky odhaduji na 1,5–2,5 nH, takže krátký podkmit VS je asi −5 až −9 V po dobu několika ns. FD6288 doporučuje nejméně COM−4 V, typicky snese −6 V staticky (datasheet str. 10–11). Podle VB ≥ −0,3 V by mez při VBS asi 9,6 V byla kolem −9,9 V. Mezi VS a motorem není odpor. | Při špičkovém proudu může HO chybně překlopit. | Desku neměnit. Osciloskopem s krátkou zemí měřit VS proti COM u budiče při 5, 15 a 30 A. Pod −4 V zvětšit Rg horních FETů (R12, R16, R20 a obdobné) z 10 na 15–22 Ω. |
| ESC-B-02 | P2 | RIZIKO | hradla Q1–Q24, Rg 10 Ω pro zapnutí i vypnutí | Model: dv/dt zvedne hradlo vypnutého FETu na 1,9–2,0 V. Typický práh je 2,8 V při 25 °C a asi 2,15 V při 100 °C (Infineon BSC028N06NS, diagram 10), rezerva za tepla je tedy asi 0,2 V. Nejhorší kus (práh asi 1,45 V při 100 °C, dvojnásobné Crss) vychází na 2,5 V. | U nejhoršího kusu krátké částečné sepnutí, asi 7 µJ na hranu, tj. 0,16 W při 24 kHz a 0,32 W při 48 kHz na FET. Není to tvrdý zkrat. | Desku neměnit. Při oživení porovnat klidový odběr a teplotu FETů, měřit Vgs vypnutého FETu. Větší společný Rg zpomalí hranu, ale zhorší držení hradla, změnu proto vždy změřit. |
| ESC-B-03 | P3 | RIZIKO | `/ESC3/BEMF_W`, In2 (146,5; 60,1), souběh s ESC3/MOTOR_U a GATE_UL | Cm 0,21 pF (MOTOR_U) a 0,23 pF (GATE_UL), uzel 3 kΩ a 9,5 pF. Špička asi 0,35 V, časová konstanta 28 ns, pod 10 mV klesne asi za 100 ns. Plný rozsah děliče je 1,53 V. | Největší rušení BEMF na desce. PWM perioda je při 24 kHz 41,7 µs, takže jde o 0,25 % periody. | Neměnit. Kdyby fáze W na ESC3 zlobila, osadit C67 hodnotou 47–100 pF, ne 1 nF (ta dá zpoždění 3 µs). |
| ESC-B-04 | P3 | RIZIKO | `/ESC4/BEMF_U` 35,1 mm a `/ESC4/BEMF_V` 40,2 mm | Děliče R100–R103 jsou u y = 47, procesor U11 u y = 71, vysokoimpedanční část je tedy dlouhá. BEMF_W má jen 10,1 mm. Špičky 0,16 V (od ESC2/MOTOR_U) a 0,20 V (od GATE_UL), odeznění asi 100–120 ns. Rozdíl zpoždění fází asi 18 ns. | Zanedbatelné proti komutačnímu intervalu (desítky až stovky µs). | Neměnit. V příští revizi dát děliče k U11. |
| ESC-B-05 | P3 | RIZIKO | R4, U1 (INA139) | Smyčka snímání má vazbu nejvýš asi 0,7 nH. Zvlnění odhadem 19 A/µs v ní dá asi 13 mV, užitečný signál při 35 A je 7 mV. Střední hodnota je nulová, ale INA139 neumí záporný vstup (datasheet str. 11), a vstupní filtr chybí. | Při velkém zvlnění může měřit víc, než je pravda. | Kalibrovat `ibata_scale` pod zátěží proti klešťovému ampérmetru, ne jen posun v klidu. |
| ESC-B-06 | P3 | POTVRZENO | D2 (B.Cu, 142,06; 61,67) | Anoda D2 má nejbližší GND prokov 2,16 mm a zem C2 je 7,4 mm daleko. | Jen větší vyzařování měniče, proud je proti dimenzování malý. | Neměnit, případně v příští revizi přidat 2–3 prokovy. |

## 3. Kontroly

### Smyčky hradel: PASS
| | ESC1 | ESC2 | ESC3 | ESC4 |
|---|---|---|---|---|
| Hradlo H, U/V/W [mm] | 34,8 / 28,7 / 20,4 | 14,8 / 24,6 / 33,6 | 30,3 / 19,7 / 23,8 | 32,8 / 37,4 / 39,2 |
| Hradlo L, U/V/W [mm] | 44,4 / 27,3 / 18,7 | 28,4 / 18,6 / 34,5 | 43,6 / 19,6 / 19,6 | 32,1 / 38,5 / **52,9** |
| VS, U/V/W [mm] | 35,7 / 24,5 / 17,8 | 38,8 / 39,0 / 38,1 | 38,1 / 25,8 / 20,1 | 34,3 / 37,0 / 28,0 |
| L smyčky H [nH] | 25 / 18 / 11 | 18 / 19 / 21 | 24 / 14 / 17 | 22 / 24 / 20 |
| L smyčky L [nH] | 17 / 12 / 9 | 12 / 7 / 11 | 15 / 8 / 6 | 15 / 12 / 16 |

- **Zákmit:** celkový odpor je asi 17 Ω a Ciss 2,7 nF, kritické tlumení by nastalo až u asi 200 nH (při vypínání 138 nH). Nejhorší smyčka má 25 nH, tlumení vychází 2,8 až 5,8. Hradla nezakmitají.
- **Symetrie:** délky se liší až 2,8krát, ale rozdíl 34 mm je asi 0,2 ns. V modelu změna smyčky z 5 na 45 nH zvedne napětí vypnutého hradla jen o 0,06 V.
- **Šířka:** 0,2 mm k Rg, 0,254 mm (místy 0,15–0,2) od Rg k hradlu. Špička proudu asi 0,5 A trvá desítky ns.
- **VS trasy 0,2 mm:** špička asi 0,5 A, střední proud 0,9–1,8 mA (Qg 37 nC × 24–48 kHz). Nejdelší 39 mm má asi 0,1 Ω, úbytek 50 mV. Oteplení zanedbatelné. VS ústí do plochy u motorové plošky, neteče jím proud motoru.
- **Vazba cizí fáze na hradlo:** nejhorší je ESC4/GATE_UL vedle ESC4/MOTOR_V (20,5 mm, 1,2 pF, 3,6 nH). Na hradle za Rg to dá méně než 0,1 V.

### Komutační smyčky: PASS
- Každý z 12 půlmostů má 2× 10 µF/50 V, jeden shora a jeden zdola (C18–C22 a C24, C36–C40 a C42, C54–C58 a C60, C72–C76 a C78).
- Střed plošky +BATT je 4,1–4,4 mm od drainu horního FETu, GND 2,1–3,2 mm od source dolního. Obě vrstvy propojuje 23–25 prokovů MOTOR na fázi. Mezi kanály není rozdíl.
- Smyčku odhaduji na 3–6 nH. Špička Vds vychází 27–44 V, mez tranzistoru je 60 V.

### Ostatní signály
| Kontrola | Výsledek |
|---|---|
| CURR_SENSE a ESC2/MOTOR_U (In2, 11,6 mm, 0,09 mm) | **PASS.** Cm 0,66 pF, Lm 1,4 nH. Náboj 11 pC dá na C10 100 nF 0,11 mV, tj. asi 6 mA. Indukčně nejvýš asi 0,14 V na několik ns u J1, filtr na FC (R18 1k, C27 100 nF) z toho nechá asi 7 µV. |
| CURR_SENSE a ESC2/MOTOR_V (10,6 mm, 0,38 mm) | **PASS.** Cm 0,13 pF, pětkrát méně. |
| Posun země mezi R5 a J1 | **PASS.** Model GND vrstev: −8,9 mV při 100 A, tj. −0,44 A (0,4 %). |
| INA139 Kelvin | **PASS.** Vývody jdou přímo z plošek R4.2 a R4.3, 6,9 a 8,3 mm, vedou nad sebou (B.Cu / F.Cu), každý nad rovinou 0,1 mm. |
| BEMF ESC1, ESC2, zbytek ESC3 | **PASS.** Špičky do 0,21 V, pod 10 mV do 75 ns. |
| Střed COMP_N | **PASS.** 11,3–14,5 mm, 1 kΩ, bez souběhu s MOTOR a GATE. |
| Průchod nulou AM32 | **PASS.** AM32 čte komparátor 2–12krát po sobě a G071 má podle changelogu zaslepení komparátoru od časovače (v1.80, v1.92). Komparátor má zpoždění 30–50 ns. |
| DSH1–4 (43,5 / 33,2 / 31,2 / 41,6 mm) | **PASS.** Nejhůř DSH2 asi 0,1 V proti prahu 0,99 V. Rozdíl délek 12 mm je asi 0,1 ns, bit DShot600 trvá 1,67 µs. |
| IN_xx (5,1–14,7 mm) | **PASS.** Nejhůř ESC2/IN_WH vedle MOTOR_W asi 85 mV, sousední IN do 40 mV. Práh FD6288 je 0,8 V. |
| ESC_TLM_ALL (95 mm) | **PASS.** Souběh s ESC4/MOTOR_U 9,7 mm, 0,42 pF. Asi 0,2–0,25 V po desítky ns proti prahu 0,99 V, bit 115 200 Bd trvá 8,7 µs. |
| +3V3_ESC pod ESC3/MOTOR_W (13,7 mm) | **PASS.** 1,6 pF, náboj 27 pC, na 100 nF 0,3 mV. |
| TPS54331D | **PASS.** VSENSE je 2,9 mm a COMP 1,9 mm od SW plochy (57 mm²). C3 je 2,6 mm a C2 4,9 mm od VIN. |

### In4 = +BATT místo GND: nevadí
- In1 je souvislá GND, In4 souvislá +BATT, obojí 0,1 mm od vnějších tras. Jako vysokofrekvenční reference poslouží i +BATT. Trasy na F.Cu a B.Cu bez jakékoli roviny mají na signálových sítích nejvýš 2,6 mm (antipady prokovů).
- Roviny spojuje 27 kondenzátorů. Od signálových prokovů jsou 2–4 mm u můstků, typicky 7–12 mm u procesorů, nejdál 13,7 mm u ESC4/BEMF_U. Přidaná indukčnost asi 1–3 nH je proti smyčkám hradel malá.
- IN_xx ESC3/4 vedou nad +BATT: hrana 2 V za 3 ns na bateriové rovině dá asi 70 mV, práh je 0,8 V.

## 4. Neověřeno
- Vše jsou výpočty, nic není změřené. Kapacity a indukčnosti jsou z vlastního 2D řešiče (kontrola proti Hammerstadovi do 22 %), spínání z vlastního modelu půlmostu. Počítej s chybou ±50 %.
- Indukčnost komutační smyčky a její spodní části je odhad, na něm závisí ESC-B-01.
- Délka zaslepení komparátoru v použitém sestavení AM32 a chování při rozběhu.
- Vyzařování (EMC) a kabely motorů.
- Skladba JLCPCB: s prepregem 0,21 mm by souběhy na F.Cu a B.Cu s mezerou 0,09 mm měly Cm asi o 30 % a Lm asi 2,2krát větší. Rezervy to unesou.
