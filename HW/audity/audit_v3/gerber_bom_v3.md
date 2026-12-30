# Audit výrobních dat (v3): Gerbery, vrtání, maska/pasta, BOM a CPL pro JLCPCB Standard PCBA

- **Projekt:** `Dron_ESC` (`4-IN-1 ESC v1.0`, 6vrstvá deska `103,00 × 50,00 mm`, 4S LiPo dle TVS `SMCJ18A`/`SMF18A` a `TPS54331D`)
- **Kontrolovaný rozsah:** Dílčí předvýrobní audit složky `C:\Users\matya\Desktop\Dron_ESC\production\` (`Dron_ESC_JLCPCB.zip`, `gerbers\`, `Dron_ESC_BOM.csv`, `Dron_ESC_CPL.csv`) oproti `Dron_ESC.kicad_pcb` a schématům (`Dron_ESC.kicad_sch`, `ESC.kicad_sch`, `ESC_Power.kicad_sch`).
- **Datum auditu:** 2026-12-28 (`v3-20261228-1848`)
- **Režim:** Striktne **jen čtení** originálních souborů projektu a `production/`.

---

## 1. Verdikt, platnost a blokátory

> **VERDIKT (dílčí review výrobních dat): NEVYRÁBĚT (NO-GO) pro přímé objednání JLCPCB Standard PCBA.**
>
> *Poznámka k platnosti:* Jde o **dílčí review výrobních dat (Gerber / Drill / Mask / Paste / Silkscreen / BOM / CPL)**. Celkové schválení desky (GO) vydat nelze bez uzavření souběžných kontrol schématu, ERC/DRC, layoutu, tepelného a výkonového návrhu.

Samotná **měděná geometrie, vrtání, zarovnání vrstev, fiducialy `FID1–FID6`, maskové hráze u `0,5 mm` QFN (`FD6288Q`, `STM32G071`), Kelvin shunt `R4`, segmentace pasty u `Q1–Q24` i 1:1 parita BOM↔CPL (`230`/`230`) jsou na velmi vysoké úrovni (PASS)**. Objednávku výroby a osazení však blokují **2 potvrzené chyby P1**:

1. **`GB-01` (P1 – Potvrzeno):** `Dron_ESC_BOM.csv` má **u všech 39/39 řádků prázdný sloupec `LCSC Part #`**, u **11/12 řádků kondenzátorů chybí jmenovité napětí a dielektrikum** (včetně `C1/C2` a `C3` přímo na `+BATT`, `C12/C13` a `C26/44/62/80` na `+10V_DRV`, bootstrapů `C27..C84`), u **všech 12 řádků rezistorů chybí tolerance (`1 %`)** a řada klíčových součástek má zástupné znaky nebo generické názvy bez MPN (`STM32G071KBUxN`, `NCP718xSN330`, `0.2m`, `Conn_01x08`, `22uH`, `LED`, `LED_3V3`, `INA139`). V tomto stavu nelze BOM spolehlivě nahrát na JLCPCB Standard PCBA.
2. **`GB-02` (P1 – Potvrzeno):** U silového bateriového vstupu **`J2` (`+BATT_IN` / `GND`) úplně chybí polaritní značení `+` a `-` na obou stranách (`F.SilkS` i `B.SilkS`)** — a to jak v exportovaných Gerberech (`Dron_ESC-F_Silkscreen.gto`, `Dron_ESC-B_Silkscreen.gbo`), tak v samotném `Dron_ESC.kicad_pcb`. Pro ručně pájený silový konektor bez ochrany proti přepólování je to vysoké riziko destrukce desky při montáži.

Kromě blokátorů P1 jsou níže zdokumentovány **4 střední nálezy P2** (časová razítka `production/*` starší o 201–223 s než `.kicad_pcb`, sloučený `MixedPlating` Excellon `Dron_ESC.drl`, otevřená pájecí pasta u 17 DNP součástek, povinná vizuální verifikace CPL rotací v JLCPCB 3D Preview) a **2 nízké nálezy P3** (`HandSolder` footprinty na 177/230 součástkách, nesoulad metadat `Dron_ESC-job.gbrjob` se skutečnými parametry objednávky).

---

## 2. Vstupy, verze a stav podkladů

- **Stav podkladů:** `COMPLETE` (v rozsahu výrobních dat: zdrojové `.kicad_pcb` + `.kicad_sch` + `production\gerbers\*` + `Dron_ESC_JLCPCB.zip` + `Dron_ESC_BOM.csv` + `Dron_ESC_CPL.csv`).
- **EDA:** KiCad `Pcbnew 10.0.1`.
- **Sledované časové razítko a integrita archivu:**

| Soubor | Velikost [B] | Čas změny (`LastWriteTime`) | Delta vůči `.kicad_pcb` | Stav |
|---|---:|---|---:|---|
| `Dron_ESC.kicad_pcb` | 4 735 891 | `2026-12-28 18:48:51` | `0,0 s` (zdroj) | Aktivní lockfile `~Dron_ESC.kicad_pcb.lck` (`18:48:53`) |
| `Dron_ESC.kicad_sch` (+ listy) | 58 370 | `2026-12-28 18:38:46` | `-604,5 s` | Starší než `.kicad_pcb` i exporty (OK) |
| `production\Dron_ESC_BOM.csv` | 2 779 | `2026-12-28 18:45:08` | **`-222,6 s`** | **FAIL časové razítko** (obsahově 100 % shodný) |
| `production\Dron_ESC_CPL.csv` | 8 715 | `2026-12-28 18:45:08` | **`-222,9 s`** | **FAIL časové razítko** (obsahově 100 % shodný) |
| `production\gerbers\Dron_ESC.drl` | 14 419 | `2026-12-28 18:45:07` | **`-224,3 s`** | **FAIL časové razítko** (obsahově 100 % shodný) |
| `production\gerbers\*.gtl..gm1` | 14 souborů | `2026-12-28 18:45:28–29` | **`-202,3 s`** | **FAIL časové razítko** (obsahově 100 % shodné) |
| `production\Dron_ESC_JLCPCB.zip` | 885 279 | `2026-12-28 18:45:30` | **`-201,2 s`** | **FAIL časové razítko**, 16/16 SHA-256 = `gerbers\` |

**Důkaz obsahové shody `18:45:28` vs `18:48:51`:** Na izolované kopii `Dron_ESC.kicad_pcb` (`18:48:51`) mimo projekt byl spuštěn `kicad-cli pcb export gerbers --no-x2 --subtract-soldermask` a `kicad-cli pcb export drill`. Všech **13 Gerber vrstev** (`F.Cu`, `In1..In4.Cu`, `B.Cu`, `F/B.Mask`, `F/B.Paste`, `F/B.SilkS`, `Edge.Cuts`), `Dron_ESC.drl` (925 řádků) i `Dron_ESC-drl_map.gbr` (7 098 řádků) byly po odfiltrování hlavičky `CreationDate` **100 % řádek po řádku identické** se soubory v `production\gerbers\`. Stejně tak všech 230 souřadnic, vrstev a rotací v `Dron_ESC_CPL.csv` má nulovou odchylku (`0` rozdílů `> 0,005 mm`) oproti `.kicad_pcb`. Nález `GB-03` je tedy **procesní/revizní riziko** (a po opravě `GB-02` je stejně nutný nový re-export).

---

## 3. Počty nálezů P0–P3 a souhrn kontrol

| Závažnost | Počet | ID nálezů |
|---|---:|---|
| **P0 (kritická)** | **0** | — |
| **P1 (vysoká – blokátor)** | **2** | `GB-01`, `GB-02` |
| **P2 (střední)** | **4** | `GB-03`, `GB-04`, `GB-05`, `GB-06` |
| **P3 (nízká)** | **2** | `GB-07`, `GB-08` |

| Kontrolovaná oblast | Stav | Poznámka |
|---|---|---|
| Kompletnost 6L Gerberů + zarovnání + ZIP SHA-256 shoda | **PASS** | 13 Gerber vrstev + drill + map + gbrjob, `aligned=true`, 16/16 SHA-256 sedí |
| Časová razítka `production/*` novější než `.kicad_pcb` | **FAIL** (`GB-03`, P2) | `production/*` starší o 201–224 s; obsahově však 100 % identické |
| Vrtání PTH + NPTH pokrytí (`Dron_ESC.drl`) | **PASS s rizikem** (`GB-04`, P2) | 900 děr (`T1–T4` PTH, `T5` NPTH), ale sloučený `MixedPlating` soubor |
| Fiducialy `FID1–FID6` (Cu `1,0 mm`, Mask `2,0 mm`, 0 pasta, bez kolize silk) | **PASS** | Všech 6 ks (3× Top, 3× Bot) čistých, min. odstup silku od hrany masky `0,453 mm` |
| Shunt `R4` (`CSS2H-3920_Kelvin`: 4 pady, mask dam `0,40 mm`, redukovaná pasta) | **PASS** | `B.Cu/Mask` 1:1, masková hráz `0,400 mm`, pasta `79,0 %` lineárně (`62,4 %` plochy) |
| QFN `FD6288Q` (`U5/7/10/12`) a `STM32G071` (`U4/6/9/11`) mask bridges & EP pasta | **PASS** | Mask bridge `0,170 mm` (`FD6288Q`) / `0,250 mm` (`STM32`), EP pasta `50,6 %` / `61,9 %` |
| MOSFET `BSC028N06LS3` (`Q1–Q24`) Drain maska & segmentace pasty | **PASS** | Mask `FreePoly0` (`18,46 mm²`), Drain pasta 8 oken (`9,97 mm²` = `49,7 %` Cu / `54,0 %` Mask) |
| Polaritní potisk `+`/`-` u `J2` na `F.SilkS` i `B.SilkS` | **FAIL** (`GB-02`, P1) | Chybí na obou stranách (`F.SilkS` jen `"J2"`, `B.SilkS` 0 prvků pro `X > 215 mm`) |
| Pasta na DNP / mechanických / THT / TP položkách | **FAIL** (`GB-05`, P2) | `0` pasty na THT/FID/H/TP/MU–MW (PASS), ale **17 DNP SMD má otevřenou pastu** |
| Parita `BOM` ↔ `CPL` ↔ `.kicad_pcb` (`230`/`230`, `mm`, Top/Bot, 0 DNP/THT/mech) | **PASS** | Přesně `230` = `230`, `Top=107`/`Bot=123`, `mm`, `65` položek korektně vyloučeno |
| Specifikace BOM (39 řádků: LCSC, MPN, napětí C, tolerance R) | **FAIL** (`GB-01`, P1) | 39/39 bez `LCSC Part #`, 11/12 C bez napětí/dielektrika, zástupné MPN |
| Ověření rotací CPL v JLCPCB 3D Preview | **NEOVĚŘENO** (`GB-06`, P2) | Nelze ověřit bez nahrání do JLCPCB vieweru; sestaven kompletní watch-list |

---

## 4. Tabulka nálezů

| ID | Závažnost | Typ | Reference / lokace | Problém | Důkaz a zdroj | Mechanismus a dopad | Konkrétní oprava | Způsob ověření po opravě | Stav |
|---|---|---|---|---|---|---|---|---|---|
| **GB-01** | **P1** | Potvrzeno | `Dron_ESC_BOM.csv` (ř. 2–40, všech 39 unikátních řádků) | Všech 39 řádků má prázdný `LCSC Part #`; 11 z 12 řádků kondenzátorů postrádá napětí a dielektrikum; 12 řádků rezistorů nemá toleranci; 8 řádků má zástupné znaky či generické názvy bez MPN (`STM32G071KBUxN`, `NCP718xSN330`, `0.2m`, `Conn_01x08`, `22uH`, `LED`, `LED_3V3`, `INA139`). | Přímé čtení `production\Dron_ESC_BOM.csv` a křížová kontrola sítí v `Dron_ESC.kicad_pcb` (`C1/C2/C3` na `+BATT`, `C12/C13/C26..` na `+10V_DRV`, `C27..C84` bootstrap). | JLCPCB PCBA automatický párovač buď díly nespáruje, nebo vybere nevhodný kus (nízké napětí / Y5V / vysoký DC bias u MLCC → selhání bucku nebo průraz na `+BATT`; chybný suffix `NCP718` nebo `STM32`; neosazený shunt/konektor). | Doplnit přesná pole `MPN`, `LCSC Part #`, napětí+dielektrikum MLCC (`X7R`/`C0G`), toleranci R (`1 %`) a barvu LED přímo do schématu a přegenerovat `Dron_ESC_BOM.csv` (viz tabulka §5.5). | Kontrola CSV: 0 prázdných `LCSC Part #` (kromě případného ručně osazovaného dílu vyřazeného z PCBA), 100 % shoda při nahrání do JLCPCB BOM matcheru. | OTEVŘENO |
| **GB-02** | **P1** | Potvrzeno | `J2` (`224,8; 50,3` a `224,8; 62,3`), `F.SilkS` a `B.SilkS` | Zcela chybí polaritní značení `+` (`+BATT_IN`, pad 1) a `-` (`GND`, pad 2) u silového vstupu `J2` na horní i dolní straně desky. | Přímý parsing `Dron_ESC-F_Silkscreen.gto` (pro `X > 218 mm` pouze nápis `"J2"`), `Dron_ESC-B_Silkscreen.gbo` (**0** segmentů a **0** regionů pro `X > 215 mm`), potvrzeno i v `Dron_ESC.kicad_pcb` (0 `gr_text` na `B.SilkS`, 0 `+`/`-` u `J2`). | Při ručním pájení XT60 kabelů z kterékoliv strany desky nelze jednoznačně určit polaritu bez schématu. Přepólování LiPo 4S způsobí okamžitou destrukci `D6`, `D1`, `C14`, `U2` a `Q1–Q24`. | Přidat výrazné silkscreen značky `+` (u padu 1 `Y=50,3`) a `-` (u padu 2 `Y=62,3`) o výšce ≥ `2,0 mm` (tloušťka `0,3 mm`) na **`F.SilkS` i `B.SilkS`** s odstupem ≥ `0,5 mm` od masky `J2` a `Edge.Cuts`; poté přegenerovat Gerbery a ZIP. | Kontrola obou vrstev `F.SilkS` a `B.SilkS` v Gerber vieweru a skriptem (výskyt vektorů u `(224,8; -50,3)` a `(224,8; -62,3)` na obou stranách). | OTEVŘENO |
| **GB-03** | **P2** | Riziko | `production\*` vs `Dron_ESC.kicad_pcb` | Všechny výrobní soubory (`gerbers\`, `ZIP`, `BOM`, `CPL`) mají časové razítko `18:45:07–18:45:30`, tedy o `201–224 s` starší než `Dron_ESC.kicad_pcb` (`18:48:51`), a v projektu je aktivní `~Dron_ESC.kicad_pcb.lck`. | Výpis `LastWriteTime` + nezávislý re-export kopie `18:48:51` `.kicad_pcb` (prokázána 100% obsahová shoda všech 13 Gerberů, `.drl` i 230 pozic CPL). | Přestože obsah aktuálně odpovídá, narušený řetězec časových razítek a otevřený lockfile zvyšují riziko odeslání neaktuálního ZIPu po dalších úpravách. | Po provedení úprav (`GB-01`, `GB-02`, `GB-04`, `GB-05`) uložit a zavřít KiCad, smazat staré soubory v `production/` a provést čistý finální export `gerbers/`, `ZIP`, `BOM`, `CPL`. | Ověřit `mtime(ZIP, gerbers, BOM, CPL) > mtime(.kicad_pcb)` a SHA-256 shodu ZIP vs `gerbers/`. | OTEVŘENO |
| **GB-04** | **P2** | Riziko | `production\gerbers\Dron_ESC.drl` (`T1–T5`), `Dron_ESC_JLCPCB.zip` | Soubor `Dron_ESC.drl` slučuje PTH (`T1–T4`, 896 děr) a NPTH (`T5`, 4× `Ø 3,2 mm` `H1–H4`) do jednoho `MixedPlating` Excellon souboru; navíc ZIP obsahuje `Dron_ESC-drl_map.gbr`. | Hlavička `Dron_ESC.drl`: `; #@! TF.FileFunction,MixedPlating,1,6`, `T5C3.200` s komentářem `NonPlated,NPTH`. `H1–H4` mají 0 Cu padů (jen masku `Ø 3,2 mm`). | JLCPCB oficiálně doporučuje oddělené soubory `-PTH.drl` a `-NPTH.drl` (v KiCadu nezaškrtávat *Merge PTH and NPTH*). Některé CAM parsery komentáře `; #@!` ignorují, což může vést k EQ dotazu nebo nechtěnému pokovení `H1–H4`. | Při finálním exportu vrtání v KiCadu vygenerovat oddělené `Dron_ESC-PTH.drl` a `Dron_ESC-NPTH.drl` (bez `drl_map.gbr` v produkčním ZIPu pro JLCPCB). | V ZIPu existují oba soubory `-PTH.drl` (`896` děr) a `-NPTH.drl` (`4` díry `Ø 3,2 mm`); kontrola v JLCPCB Gerber Vieweru (H1–H4 bez pokovení). | OTEVŘENO |
| **GB-05** | **P2** | Potvrzeno | `F.Paste` (`8` ks), `B.Paste` (`9` ks): `D3` + 16× `1 nF` DNP (`C23,C25,C28,C31,C41,C43,C46,C49,C59,C61,C64,C67,C77,C79,C82,C85`) | Všech 17 DNP SMD součástek (korektně vyloučených z BOM a CPL) má v Gerber vrstvách `F.Paste` a `B.Paste` vygenerované otevřené apertury pro pájecí pastu. | Přímý parsing `Dron_ESC-F_Paste.gtp` (`8` DNP refdes) a `Dron_ESC-B_Paste.gbp` (`9` DNP refdes včetně `D3`). | Pokud šablona převezme vrstvy `F/B.Paste` 1:1 bez ručního odečtu DNP dle CPL, nanese se pasta na neosazené pady a při reflow vzniknou nekontrolované cínové kopečky či kuličky (solder balls) poblíž `0,5 mm` QFN. | V KiCadu u těchto 17 DNP footprintů odškrtnout `F.Paste`/`B.Paste` na padech (nebo při exportu/objednávce u JLCPCB výslovně potvrdit generování šablony jen pro osazované pozice z CPL). | Parsing `F_Paste.gtp`/`B_Paste.gbp` hlásí `0` apertur pro `D3` a 16× DNP `1 nF`. | OTEVŘENO |
| **GB-06** | **P2** | Otázka / Riziko | `Dron_ESC_CPL.csv` (všechny polarizované a IC součástky: `Q1–Q24`, `U1–U7`, `U9–U12`, `D1–D2`, `D4–D18`, `J1`, `R4`) | `CPL` je přímý KiCad export bez JLCPCB-specifických rotačních korekcí (a obsahuje záporné úhly `-90.0`). Různé konvence pin 1 mezi KiCadem, SnapEDA (`U2`, `U5/7/10/12`) a LCSC páskami často vyžadují korekci `+90°/+180°/+270°`. | Analýza lokálních souřadnic pin 1 v `Dron_ESC.kicad_pcb` a rotací v `Dron_ESC_CPL.csv` (viz §5.6). | Otočení `BSC028N06LS3` (`Q1–Q24`), `D1/D2/D6` nebo `J1` o 180° způsobí přímý zkrat napájení; otočení QFN/SOIC/SOT-23 zničí obvod při prvním zapnutí. | Při nahrání BOM+CPL na JLCPCB **povinně zkontrolovat a ručně upravit rotaci každé položky ze seznamu §5.6 v JLCPCB 3D/2D Assembly Preview** podle polohy pin 1 / katody / zámku konektoru. | Vizuální sign-off 3D náhledu JLCPCB (Top i Bottom) pro všech 11 typů pouzder z watch-listu §5.6 před zaplacením objednávky. | NEOVĚŘENO |
| **GB-07** | **P3** | Riziko | 26/39 řádků BOM (`177/230` součástek = `77,0 %`) | Většina pasivních SMD (`0603`, `0805`, `1206`, `1210`, `LED_0603`) používá footprinty `*_HandSolder` s prodlouženými pady a pastou. | Křížový audit `Dron_ESC_BOM.csv`: 26 řádků, 177 ks používá `*_HandSolder` (např. `C_0603` pad `1,08 × 0,95 mm` vs standard `0,80 × 0,95 mm`, tj. `+35 %` délky). | Pro strojové reflow na pouzdrech `0603+` je to běžně vyrobitelné, ale nadbytek pasty a větší délka padů zvyšují riziko mírného posunu/náklonu či tombstoningu u součástek připojených jedním padem na masivní měděnou plochu. | Pro prototyp akceptovatelné (není blokátor); při případné revizi v2 přepnout pasivní SMD na standardní IPC reflow footprinty bez `_HandSolder` (nebo zmenšit `solder_paste_margin_ratio` o ~10 %). | Vizuální kontrola pájených spojů na prvních kusech (případně kontrola footprintů v příští revizi). | OTEVŘENO |
| **GB-08** | **P3** | Potvrzeno | `production\gerbers\Dron_ESC-job.gbrjob` | Soubor `.gbrjob` uvádí `Finish: "None"` a tloušťku všech 6 vrstev mědi `0,035 mm` (1 oz). | Přímé čtení `Dron_ESC-job.gbrjob` (ř. 19, 130–191). | JLCPCB se řídí primárně webovým formulářem objednávky, nikoliv `.gbrjob`, ale nesoulad v `.gbrjob` může vyvolat dotaz EQ nebo přehlédnutí požadavku na `ENIG` a `2 oz` měď. | Ve formuláři JLCPCB explicitně nastavit požadovaný stackup, měď (např. 2 oz vnější / 1 oz vnitřní dle tepelného review), povrch **`ENIG`** (doporučeno pro `0,5 mm` QFN a POFV) a **`Via-in-Pad (POFV)`**; volitelně sladit Board Setup v KiCadu před re-exportem. | Kontrola souhrnu objednávky JLCPCB a `Dron_ESC-job.gbrjob` před výrobou. | OTEVŘENO |

---

## 5. Podrobná kontrola po blocích

### 5.1 Kompletnost Gerberů, zarovnání, rozměry a `analyze_gerbers.py`

Spuštěný nástroj `kicad-happy/analyze_gerbers.py` (uloženo do `v3-20261228-1848\gerbers_v3.json`) a nezávislý Python parser Gerberů potvrdily:

- **Počet vrstev a kompletnost:** `6` měděných vrstev (`F.Cu`, `In1.Cu`, `In2.Cu`, `In3.Cu`, `In4.Cu`, `B.Cu`), `F.Mask`, `B.Mask`, `F.Paste`, `B.Paste`, `F.SilkS`, `B.SilkS`, `Edge.Cuts`, `Dron_ESC.drl` (`complete: true`, `missing: []`).
- **Zarovnání a rozměry:** `aligned: true`, `issues: []`. Obrys `Edge.Cuts`: **`103,00 × 49,998 mm`** (`103,05 × 50,05 mm` včetně `0,05 mm` čáry obrysu, plocha `5 157,4 mm²`).
- **Netriviální geometrie všech 6 měděných vrstev:**
  - `F.Cu` (`651,6 kB`): `1 306` flashů, `993` segmentů, `80` regionů (zóny + polygony)
  - `In1.Cu` (`326,0 kB`): `896` flashů (via/THT), `1` celoplošný region (referenční rovina)
  - `In2.Cu` (`393,7 kB`): `896` flashů, `311` segmentů, `18` regionů
  - `In3.Cu` (`459,9 kB`): `896` flashů, `218` segmentů, `36` regionů
  - `In4.Cu` (`389,8 kB`): `896` flashů, `1` celoplošný region (referenční rovina)
  - `B.Cu` (`750,5 kB`): `1 331` flashů, `1 340` segmentů, `79` regionů
- **Minimální šířka stopy:** `0,150 mm` (rozsah `0,15–1,00 mm`, 10 unikátních šířek), `min_feature_mm = 0,125 mm` (potisk). Rezerva vůči limitu JLCPCB 6L (`0,09 mm` stopa/mezera) je **`+0,060 mm` (`+67 %`)**.
- **Vyhodnocení varování `GR-004` z `gerbers_v3.json` (FALEŠNĚ POZITIVNÍ):** `analyze_gerbers.py` nahlásil 2 heuristická varování `GR-004` (*F paste: 480 flashes vs 1306 copper = 37 %*; *B paste: 520 flashes vs 1331 copper = 39 %*). Toto varování je **falešně pozitivní**: v `F.Cu` a `B.Cu` je započteno **`892` via padů** na každé straně (a dále THT pady `J2`/`C14`, `FID1–6`, `TP1–23`, motorové pájecí plošky `MU/MV/MW`). Po odečtení ne-SMD flashů odpovídá `480` flashů + `8` regionů na `F.Paste` a `520` flashů + `8` regionů na `B.Paste` **100 % osazovaných SMD padů** (ba dokonce zahrnuje i 17 DNP součástek — viz `GB-05`).
- **Archiv `Dron_ESC_JLCPCB.zip`:** Obsahuje přesně `16` souborů s 100% SHA-256 shodou oproti `production\gerbers\`. Žádný soubor ze složky `gerbers\` v ZIPu nechybí.

### 5.2 Vrtání (`Dron_ESC.drl`) a kompatibilita PTH/NPTH

Excellon soubor `Dron_ESC.drl` (`METRIC`, `FMAT,2`, absolutní souřadnice v mm, `900` otvorů celkem):

| Nástroj | Průměr [mm] | Počet | Typ (X2 atribut) | Účel a souřadnice |
|---|---:|---:|---|---|
| `T1` | `0,300` | `832` | `Plated,PTH,ViaDrill` | Signálové, stitching a via-in-pad prokovy (POFV) |
| `T2` | `0,400` | `60` | `Plated,PTH,ViaDrill` | Silové prokovy |
| `T3` | `1,200` | `2` | `Plated,PTH,ComponentDrill` | `C14` (`1000 µF` THT elektrolyt) @ `(207,1; -53,876)` a `(207,1; -58,876)` |
| `T4` | `3,750` | `2` | `Plated,PTH,ComponentDrill` | `J2` (`+BATT_IN` / `GND` silové kabely) @ `(224,8; -50,3)` a `(224,8; -62,3)` |
| `T5` | `3,200` | `4` | `NonPlated,NPTH,ComponentDrill` | `H1–H4` M3 montážní otvory @ `(147,6; -35,3)`, `(147,6; -77,3)`, `(203,6; -35,3)`, `(203,6; -77,3)` |

- **Kontrola `H1–H4`:** Na `F.Cu` i `B.Cu` mají `0` měděných padů (pouze `Ø 3,20 mm` mask opening na `F/B.Mask`), jsou tedy správně navrženy jako NPTH.
- **Výrobní riziko (`GB-04`, P2):** Protože je použit sloučený režim `MixedPlating` v jednom souboru `Dron_ESC.drl`, doporučuje se pro JLCPCB přegenerovat vrtání jako samostatné `Dron_ESC-PTH.drl` (`T1–T4`, 896 děr) a `Dron_ESC-NPTH.drl` (`T5`, 4 díry) a odstranit `Dron_ESC-drl_map.gbr` z uploadovaného ZIPu.
- **Limit vrtání JLCPCB 6L:** Min. vrták `0,300 mm` je bezpečně nad limitem JLCPCB 6L (`0,15 mm` min. pro 6+ vrstev, standardní POFV `0,20–0,30 mm` je u 6L zdarma).

### 5.3 Přímá geometrická kontrola masek, pasty a potisku

#### A) Fiducialy `FID1–FID6` — **PASS**
| RefDes | Strana | Pozice (Gerber) [mm] | `Cu` Ø [mm] | `Mask` Ø [mm] | `Paste` ks | Min. odstup silku od středu [mm] | Čistá mezera silk ↔ hrana masky [mm] |
|---|---|---|---:|---:|---:|---:|---:|
| `FID1` | Top | `(133,00; -48,50)` | `1,000` | `2,000` | `0` | `1,946` | **`0,946`** |
| `FID2` | Top | `(145,00; -70,50)` | `1,000` | `2,000` | `0` | `2,505` | **`1,505`** |
| `FID3` | Top | `(196,00; -53,00)` | `1,000` | `2,000` | `0` | `3,310` | **`2,310`** |
| `FID4` | Bottom | `(136,00; -43,50)` | `1,000` | `2,000` | `0` | `3,886` | **`2,886`** |
| `FID5` | Bottom | `(151,50; -76,50)` | `1,000` | `2,000` | `0` | `1,453` | **`0,453`** |
| `FID6` | Bottom | `(210,50; -50,50)` | `1,000` | `2,000` | `0` | `8,325` | **`7,325`** |

Všech 6 fiducialů (3× Top, 3× Bottom, asymetrický trojúhelník po celé ploše desky) splňuje doporučení JLCPCB (`Ø 1,0 mm` měď, `Ø 2,0 mm` otvor v masce, bez pasty, bez zásahu silkscreenu).

#### B) Shunt `R4` (`HORNET_KM:R_Shunt_Bourns_CSS2H-3920_Kelvin`, Bottom @ `195,15; -54,75`, `180°`) — **PASS**
- **4 pady kompletní na `B.Cu`, `B.Mask` i `B.Paste`:**
  - Silové pady 1 & 4 (`+BATT_IN`, `+BATT`, středy `Y = -54,050 mm`, `X = 199,300` / `191,000 mm`):
    - `B.Cu`: `RoundRect 2,700 × 4,200 mm` (`11,300 mm²`)
    - `B.Mask`: `RoundRect 2,700 × 4,200 mm` (`11,300 mm²`, 1:1)
    - `B.Paste`: `RoundRect 2,133 × 3,318 mm` (`7,052 mm²` = **`79,0 %` lineárně / `62,4 %` plochy Cu**)
  - Kelvin sense pady 2 & 3 (`Net-(U1-+)`, `Net-(U1--)`, středy `Y = -57,050 mm`, `X = 199,300` / `191,000 mm`):
    - `B.Cu`: `RoundRect 2,700 × 1,000 mm` (`2,681 mm²`)
    - `B.Mask`: `RoundRect 2,700 × 1,000 mm` (`2,681 mm²`, 1:1)
    - `B.Paste`: `RoundRect 2,133 × 0,790 mm` (`1,673 mm²` = **`79,0 %` lineárně / `62,4 %` plochy Cu**)
- **Masková hráz (solder mask dam) mezi silovým a Kelvin padem:** `(-56,150) − (-56,550) =` **`0,400 mm`** (4× nad limitem JLCPCB `0,10 mm` zelená / 3,3× nad `0,12 mm` ostatní barvy).
- *Poznámka k hodnotě redukce pasty:* Popis footprintu uvádí `"80% solder paste"` — v KiCadu je nastavena lineární redukce na `79,0 %` šířky i délky, což dává **`62,4 %` plošného pokrytí pastou**. Pro velký 3920 shunt (`11,3 mm²` pad) je ~60–65 % plochy pasty výborná hodnota (brání nadzvednutí součástky, tvorbě dutin i přetečení pájky přes `0,40 mm` Kelvin mezeru).

#### C) Fine-pitch QFN a výkonové MOSFETy — **PASS**
- **`FD6288Q` (`U5/U7` Top, `U10/U12` Bottom — `QFN50P400X400X90-25N`, pitch `0,50 mm`):**
  - Periferní pady (`24×`): `Cu = 0,270 × 0,830 mm`, `Mask = 0,330 × 0,890 mm` (`+0,030 mm`/strana) → **maskový můstek = `0,500 − 0,330 = 0,170 mm`** (bez sloučení masky, bezpečně ≥ `0,10–0,12 mm`). `Paste = 0,270 × 0,830 mm` (`100 %`).
  - Exposed Pad (`EP`): `Cu = 2,70 × 2,70 mm` (`7,290 mm²`), `Mask = 2,76 × 2,76 mm` (`7,617 mm²`), `Paste = 2×2` mřížka regionů `0,960 × 0,960 mm` (`4 × 0,922 = 3,686 mm²` = **`50,6 %` plochy EP**).
- **`STM32G071KBUxN` (`U4/U6` Top, `U9/U11` Bottom — `QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm`, pitch `0,50 mm`):**
  - Periferní pady (`32×`): `Cu = 0,250 × 0,875 mm`, `Mask = 0,250 × 0,875 mm` (`0,00 mm` expanze v Gerberu) → **nominální maskový můstek = `0,250 mm`** (i po typické CAM expanzi JLCPCB `+0,04–0,05 mm`/strana zbyde `0,15–0,17 mm`, žádné sloučení masky). `Paste = 0,250 × 0,875 mm` (`100 %`).
  - Exposed Pad (`EP`): `Cu = 3,45 × 3,45 mm` (`11,903 mm²`), `Mask = 3,45 × 3,45 mm`, `Paste = 3×3` mřížka 9× `RoundRect 0,930 × 0,930 mm` (`7,367 mm²` = **`61,9 %` plochy EP**).
- **`BSC028N06LS3` (`Q1–Q24`, 12× Top, 12× Bottom — `TDSON-8-1`, pitch `1,27 mm`):**
  - Piny 1–4 (`S`/`G`): `Cu = 0,500 × 0,850 mm`, `Mask = 0,500 × 0,850 mm` (maskový můstek `0,770 mm`), `Paste = 0,400 × 0,750 mm` (`70,8 %`).
  - Drain pad: `Cu = 4,410 × 4,550 mm` (`20,066 mm²`), `Mask = FreePoly0` s výřezy (`18,458 mm²`), `Paste = 4× 1,50 × 1,50 mm` (`8,517 mm²`) + `4× 0,50 × 0,75 mm` (`1,448 mm²`) = **`9,965 mm²` (`49,7 %` Cu / `54,0 %` Mask)** — výborná segmentace proti voidům a plavání MOSFETu.
- **Ostatní IC a konektor (`U2`, `U1`, `U3`, `J1`):**
  - `U2` (`SOIC-8`, `1,27 mm`): `Cu = 0,60 × 1,97 mm`, `Mask = 0,804 × 2,174 mm` → maskový můstek `0,466 mm` (PASS).
  - `U1`, `U3` (`SOT-23-5`, `0,95 mm`): `Cu/Mask/Paste = 0,60 × 1,325 mm` → maskový můstek `0,350 mm` (PASS).
  - `J1` (`JST-GH`, `1,25 mm`): 8× signál `0,60 × 1,70 mm` (můstek `0,650 mm`) + 2× mechanické `1,00 × 2,70 mm` (PASS).

#### D) Polaritní potisk `+`/`-` u `J2` — **FAIL (`GB-02`, P1)**
- `J2` má pady na `(224,8; -50,3)` (pad 1, `+BATT_IN`, `RoundRect 6×6 mm`) a `(224,8; -62,3)` (pad 2, `GND`, `Circle Ø 6 mm`).
- Na **`F.SilkS`** jsou v oblasti `X > 218 mm` pouze tahy nápisu `"J2"` (`X = 224,23..225,33; Y = -55,75..-56,75`). Žádné `+` ani `-` neexistuje.
- Na **`B.SilkS`** je v oblasti `X > 215 mm` přesně **`0` tahů a `0` regionů** (v celém `Dron_ESC.kicad_pcb` je `0` `gr_text` na `B.SilkS`).

#### E) Pasta na DNP součástkách — **FAIL (`GB-05`, P2)**
- `F.Paste` obsahuje apertury pro **8** DNP součástek: `C23, C25, C28, C31, C41, C43, C46, C49`.
- `B.Paste` obsahuje apertury pro **9** DNP součástek: `C59, C61, C64, C67, C77, C79, C82, C85, D3`.
- Pro všechny ostatní neosazované/mechanické/THT prvky (`C14`, `J2`, `FID1–6`, `H1–4`, `MU1–4`, `MV1–4`, `MW1–4`, `TP1–23`) je v `F.Paste` i `B.Paste` čistých **`0` apertur (PASS)**.

---

### 5.4 Křížový audit `Dron_ESC_BOM.csv` ↔ `Dron_ESC_CPL.csv` ↔ `Dron_ESC.kicad_pcb`

- **Celkový počet footprintů v `Dron_ESC.kicad_pcb`:** **`295`**
- **Počet položek v `Dron_ESC_BOM.csv`:** **`230`** (39 unikátních řádků, součet sloupce `Quantity` = `230`, 0 duplicit, 0 nesouladů počtu refdes vs `Quantity`).
- **Počet položek v `Dron_ESC_CPL.csv`:** **`230`** (0 duplicit, `BOM − CPL = ∅`, `CPL − BOM = ∅`).
- **Rozdělení stran v `CPL` (oboustranná Standard PCBA):** **`Top = 107`**, **`Bottom = 123`** (`107 + 123 = 230`, 0 rozdílů oproti vrstvám v `.kicad_pcb`).
- **Jednotky v `CPL`:** 230/230 souřadnic `Mid X` a `Mid Y` má příponu **`mm`** (PASS).
- **Přesnost souřadnic a rotací `CPL` vs `.kicad_pcb`:** `0` odchylek pozice `> 0,005 mm`, `0` odchylek rotace `> 0,1°` (modulo `360°`, záporné úhly `-90.0` odpovídají KiCad zápisu).
- **Korektně vyloučené položky z BOM i CPL (`65` ks; `230 + 65 = 295`):**
  - `17×` DNP SMD: `D3` + 16× `1 nF` (`C23, C25, C28, C31, C41, C43, C46, C49, C59, C61, C64, C67, C77, C79, C82, C85`) — všechny mají `dnp`, `exclude_from_bom`, `exclude_from_pos_files`.
  - `2×` ruční THT: `J2` (`Conn_01x02`), `C14` (`1000 µF` elektrolyt) — oba `exclude_from_bom`, `exclude_from_pos_files`.
  - `6×` fiducialy: `FID1–FID6`.
  - `4×` montážní otvory: `H1–H4`.
  - `12×` pájecí plošky motorů: `MU1–4`, `MV1–4`, `MW1–4`.
  - `23×` testovací body: `TP1–TP23`.
  - `1×` grafika/logo: `G***`.
- **Kontrola průniku:** `0` z 230 položek v BOM/CPL nemá v `.kicad_pcb` příznak `dnp`, `exclude_from_bom` ani `exclude_from_pos_files` (PASS).

---

### 5.5 Kompletní audit všech 39 unikátních řádků `Dron_ESC_BOM.csv`

Všechny řádky mají **prázdný `LCSC Part #`** (`GB-01`, P1). Sloupec *Požadovaná specifikace / poznámka* udává, co je nutné doplnit před objednáním **JLCPCB Standard PCBA**:

| # | `Comment` (BOM) | Qty | Footprint | Strany (T/B) | Hlavní sítě / napěťové namáhání | Stav specifikace | Požadovaná specifikace pro JLCPCB Standard PCBA |
|---:|---|---:|---|---|---|---|---|
| 1 | `1.5nF` | 1 | `C_0603_..._HandSolder` | 0/1 | `U2-COMP` (`C8`, kompenzace buck) | **FAIL** | Doplnit `≥ 25–50 V C0G/NP0` (stabilní kompenzace) + `LCSC` (Basic) |
| 2 | `100nF` | 11 | `C_0603_..._HandSolder` | 4/7 | `C4` (`U2-BOOT` ~10V), `C6` (`+10V_DRV`), `C10/15/17/33/35/51/53/69/71` (`3V3`/`PF2`/`CURR`) | **FAIL** | Doplnit **`≥ 25–50 V X7R`** (společný řádek s `+10V_DRV`/`BOOT`, např. 50V X7R Basic) + `LCSC` |
| 3 | `10nF` | 2 | `C_0603_..._HandSolder` | 0/2 | **`C3` přímo na `+BATT`–`GND`**, `C5` (`U2-SS`) | **FAIL** | Doplnit **`≥ 50 V X7R/C0G`** (kvůli `C3` na `+BATT` + TVS špičky až `29,2 V`!) + `LCSC` |
| 4 | `1nF` | 4 | `C_0603_..._HandSolder` | 2/2 | `BEMF_BAT` (`C32,C50,C68,C86`, ≤ 3,3 V) | **FAIL** | Doplnit `≥ 25–50 V C0G/X7R` (5–10 %) + `LCSC` (Basic) |
| 5 | `1uF` | 2 | `C_0603_..._HandSolder` | 0/2 | `C7` (`+10V_DRV`, vstup `U3`), `C9` (`+3V3_ESC`) | **FAIL** | Doplnit **`≥ 25 V X7R`** (ideálně `25–50 V X7R` kvůli `C7` na `+10V_DRV`) + `LCSC` |
| 6 | `4.7uF` | 4 | `C_0603_..._HandSolder` | 2/2 | `+3V3_ESC` (`C16,C34,C52,C70`, MCU bulk) | **FAIL** | Doplnit `≥ 10–16 V X7R` (nebo 16 V X5R) + `LCSC` |
| 7 | `470nF` | 12 | `C_0603_..._HandSolder` | 6/6 | Bootstrap `C_BS` (`FD6288Q` `VB–VS`, ~10 V + dV/dt) | **FAIL** | Doplnit **`≥ 25–50 V X7R`** (nízký DC bias při 10 V!) + `LCSC` |
| 8 | `47pF` | 1 | `C_0603_..._HandSolder` | 0/1 | `U2-COMP` (`C11`, kompenzace buck) | **FAIL** | Doplnit `50 V C0G/NP0 5 %` + `LCSC` (Basic) |
| 9 | `10uF` | 4 | `C_0805_..._HandSolder` | 2/2 | `C_VCC` `FD6288Q` (`+10V_DRV`–`GND`, `C26,44,62,80`) | **FAIL** | Doplnit **`≥ 25–50 V X7R`** (při 10 V DC bias musí zůstat ≥ 5–6 µF) + `LCSC` |
| 10 | `10uF/50V` | 24 | `C_1206_..._HandSolder` | 12/12 | DC-link `+BATT`–`GND` (`C18..C78`) | **FAIL** (LCSC) | Napětí `50 V` uvedeno, doplnit **`X7R`** (ne X5R/Y5V) + `LCSC` |
| 11 | `4.7uF` | 2 | `C_1206_..._HandSolder` | 0/2 | Vstup `TPS54331D` (`C1,C2` na **`+BATT`–`GND`**) | **FAIL** | Doplnit **`≥ 35–50 V X7R`** (doporučeno `50 V X7R` 1206) + `LCSC` |
| 12 | `47uF` | 2 | `C_1210_..._HandSolder` | 0/2 | Výstup `TPS54331D` (`C12,C13` na **`+10V_DRV`–`GND`**) | **FAIL** | Doplnit **`≥ 25 V X7R`** (při 10 V DC bias a 570 kHz ripple; vyhnout se 16 V X5R) + `LCSC` |
| 13 | `B340A` | 1 | `D_SMA` | 0/1 | Freewheeling dioda `U2` (`D2`, 40 V / 3 A Schottky) | **FAIL** (LCSC) | Doplnit přesné MPN (`B340A-13-F` apod.) + `LCSC` (Basic) |
| 14 | `SMCJ18A` | 1 | `D_SMC` | 1/0 | Hlavní TVS `+BATT_IN` (`D6`, 18 V unidir., 1500 W) | **FAIL** (LCSC) | Doplnit `LCSC`; ve schématu má popis „Zener diode“ (je to unidir. TVS — hlídat polaritu!) |
| 15 | `SMF18A` | 1 | `D_SMF` | 1/0 | Sekundární TVS `+BATT` (`D1`, 18 V unidir., 200 W) | **FAIL** (LCSC) | Doplnit `LCSC`; hlídat unidirekcionální polaritu (katoda na `+BATT`) |
| 16 | `BAT46W` | 12 | `D_SOD-323` | 7/5 | Bootstrap diody `D7–D18` (100 V / 250 mA Schottky) | **FAIL** (LCSC) | Doplnit konkrétní MPN (`BAT46W-7-F` / `BAT46WS`, 100 V) + `LCSC` |
| 17 | `Conn_01x08` | 1 | `JST_GH_SM08B-GHS-TB_1x08-1MP_P1.25mm_Horizontal` | 1/0 | FC konektor `J1` (`+BATT`, `GND`, `DSH1–4`, `TLM`, `CURR`) | **FAIL** | Generický název! Nahradit MPN **`SM08B-GHS-TB(LF)(SN)`** (příp. ověřený JST-GH ekv.) + `LCSC` |
| 18 | `LED` | 1 | `LED_0603_..._HandSolder` | 1/0 | Indikace `+10V_DRV` (`D4`, `R10 = 4k7`) | **FAIL** | Chybí barva (`Vf`) a MPN — doplnit (např. zelená/červená 0603 Basic) + `LCSC` |
| 19 | `LED_3V3` | 1 | `LED_0603_..._HandSolder` | 1/0 | Indikace `+3V3_ESC` (`D5`, `R11 = 1k`) | **FAIL** | Chybí barva (`Vf`) a MPN — doplnit (např. modrá/zelená 0603 Basic) + `LCSC` |
| 20 | `22uH` | 1 | `L_Bourns_SRP7028A_7.3x6.6mm` | 0/1 | Buck cívka `L1` (`TPS54331D` SW → `+10V_DRV`) | **FAIL** | Chybí MPN — doplnit **`SRP7028A-220M`** (Bourns, 22 µH, 7,3×6,6 mm) + `LCSC` |
| 21 | `STM32G071KBUxN` | 4 | `QFN-32-1EP_5x5mm_P0.5mm_EP3.45x3.45mm` | 2/2 | 4× MCU ESC (`U4,U6,U9,U11`) | **FAIL** | Zástupný znak `x`! Doplnit přesné MPN **`STM32G071KBU6N`** (resp. `KBU7N`) + `LCSC` |
| 22 | `FD6288Q` | 4 | `QFN50P400X400X90-25N` | 2/2 | 4× 3fázový gate driver (`U5,U7,U10,U12`) | **FAIL** (LCSC) | MPN přesné (`FD6288Q`, Fortior Tech), doplnit `LCSC` |
| 23 | `100k` | 1 | `R_0603_..._HandSolder` | 0/1 | `R5` (gain rezistor `INA139` — určuje přesnost proudu!) | **FAIL** | Doplnit **`1 %`** (100 mW) + `LCSC` (Basic) |
| 24 | `10R` | 24 | `R_0603_..._HandSolder` | 12/12 | Gate rezistory `R12..R93` | **FAIL** | Doplnit `1 %` / `5 %` (0,1 W) + `LCSC` (Basic) |
| 25 | `10k` | 25 | `R_0603_..._HandSolder` | 12/13 | Gate pull-down (`24×`) + `R9` (`TPS54331D` FB spodní!) | **FAIL** | Doplnit **`1 %`** (kritické kvůli `R9` zpětné vazby bucku!) + `LCSC` (Basic) |
| 26 | `115k` | 1 | `R_0603_..._HandSolder` | 0/1 | `R8` (`TPS54331D` FB horní — nastavuje `+10V_DRV`) | **FAIL** | Doplnit **`1 %`** + `LCSC` (ověřit Basic vs Extended) |
| 27 | `1k` | 2 | `R_0603_..._HandSolder` | 1/1 | `R11` (LED `3V3`), `R6` (RC filtr `/CURR_SENSE`) | **FAIL** | Doplnit `1 %` + `LCSC` (Basic) |
| 28 | `1k1` | 4 | `R_0603_..._HandSolder` | 2/2 | `R27,R51,R75,R99` (`COMP_N` BEMF hvězda) | **FAIL** | Doplnit **`1 %`** (symetrie BEMF) + `LCSC` |
| 29 | `3.3k` | 16 | `R_0603_..._HandSolder` | 8/8 | BEMF spodní děliče (`R29..R107`) | **FAIL** | Doplnit **`1 %`** + `LCSC` (Basic) |
| 30 | `332k` | 1 | `R_0603_..._HandSolder` | 0/1 | `R2` (`TPS54331D` UVLO horní z `+BATT`) | **FAIL** | Doplnit **`1 %`** + `LCSC` (ověřit Basic vs Extended; příp. `330k` Basic) |
| 31 | `33k` | 28 | `R_0603_..._HandSolder` | 14/14 | BEMF horní děliče + neutrální bod (`R24..R106`) | **FAIL** | Doplnit **`1 %`** + `LCSC` (Basic) |
| 32 | `4k7` | 2 | `R_0603_..._HandSolder` | 2/0 | `R1` (pull-up `/ESC_TLM_ALL`), `R10` (LED `10V`) | **FAIL** | Doplnit `1 %` + `LCSC` (Basic) |
| 33 | `68.1k` | 1 | `R_0603_..._HandSolder` | 0/1 | `R3` (`TPS54331D` UVLO spodní) | **FAIL** | Doplnit **`1 %`** + `LCSC` (příp. sladit s Basic řadou `68k` + `R7`) |
| 34 | `68k` | 1 | `R_0603_..._HandSolder` | 0/1 | `R7` (`TPS54331D` COMP rezistor) | **FAIL** | Doplnit **`1 %`** + `LCSC` (Basic) |
| 35 | `0.2m` | 1 | `R_Shunt_Bourns_CSS2H-3920_Kelvin` | 0/1 | Proudový shunt `R4` (`+BATT_IN` → `+BATT`, 12 W) | **FAIL** | Chybí MPN — doplnit **`CSS2H-3920R-L200FE`** (Bourns, 0,2 mΩ, 1 %, 12 W) + `LCSC` (ověřit sklad/Global Sourcing!) |
| 36 | `TPS54331D` | 1 | `SOIC127P599X175-8N` | 0/1 | Buck 28 V / 3 A (`U2`, `+BATT` → `+10V_DRV`) | **FAIL** (LCSC) | Pro strojové PCBA uvést **`TPS54331DR`** (Tape & Reel) + `LCSC` |
| 37 | `INA139` | 1 | `SOT-23-5` | 0/1 | High-side proudový zesilovač `U1` | **FAIL** | Doplnit přesné objednací MPN **`INA139NA/3K`** (nebo `/250`) + `LCSC` |
| 38 | `NCP718xSN330` | 1 | `SOT-23-5` | 0/1 | LDO 3,3 V / 300 mA (`U3`, `+10V_DRV` → `+3V3_ESC`) | **FAIL** | Zástupný znak `x`! Doplnit konkrétní MPN **`NCP718ASN330T1G`** (nebo `BSN330T1G`) + `LCSC` |
| 39 | `BSC028N06LS3` | 24 | `TDSON-8-1` | 12/12 | 24× silové MOSFETy 60 V / 2,8 mΩ (`Q1–Q24`) | **FAIL** (LCSC) | Doplnit přesné MPN (`BSC028N06LS3 G` / `BSC028N06LS3GATMA1`) + `LCSC` a ověřit zásobu `24 × N` ks! |

---

### 5.6 Watch-list rotačních offsetů CPL pro JLCPCB 3D Preview (`GB-06`)

Vzhledem k rozdílným nulovým rotacím mezi KiCadem, SnapEDA (`U2`, `U5/7/10/12`), vlastním footprintem (`R4`) a databází pásek LCSC **musí být každá z níže uvedených skupin před objednáním vizuálně ověřena v JLCPCB 3D/2D Assembly Preview**:

| Pouzdro | RefDes (počet, strana) | CPL rotace v souboru | Poloha pin 1 v KiCad PCB | Typický JLCPCB offset a riziko |
|---|---|---|---|---|
| `TDSON-8-1` | `Q1–Q24` (12× Top, 12× Bot) | `-90°` / `+90°` | Pin 1–3 (`S`) vlevo, Pin 4 (`G`), Drain vpravo | **KRITICKÉ** (`+90°/+180°/+270°`): otočení o 180° zkratuje `+BATT` přes body diody! Ověřit **Top i Bottom** zvlášť. |
| `QFN50P400X400X90-25N` | `U5,U7` (Top), `U10,U12` (Bot) | `-90°`, `0°`, `90°` | SnapEDA: pin 1 vlevo nahoře `(-1,94; -1,25)` | Často **`+90°` nebo `+270°`**; ověřit tečku pin 1 proti rohu `IN_UH`/`VCC`. |
| `QFN-32-1EP` | `U4,U6` (Top), `U9,U11` (Bot) | `0°`, `90°` | KiCad: pin 1 vlevo nahoře `(-2,44; -1,75)` | Často **`+90°` nebo `+270°`**; ověřit tečku pin 1 na všech 4 MCU. |
| `SOIC127P599X175-8N` | `U2` (`TPS54331D`, Bot) | `90°` | SnapEDA: pin 1 `(-2,47; +1,905)` | Často **`+90°` / `+270°`** (příp. `+180°`); ověřit pin 1 (`BOOT`). |
| `SOT-23-5` | `U1` (`INA139`), `U3` (`NCP718`) (Bot) | `0°`, `-90°` | KiCad: 3 piny vlevo, 2 vpravo | Velmi často **`+180°` nebo `+270°`**; ověřit 3-pinovou vs 2-pinovou stranu! |
| `D_SMC` / `D_SMF` / `D_SMA` | `D6` (Top), `D1` (Top), `D2` (Bot) | `-90°`, `180°`, `-90°` | Pin 1 (katoda) vlevo `(-X)` | Často **`+180°`**! Otočení `D6`/`D1` nebo `D2` = tvrdý zkrat napájení! |
| `D_SOD-323` | `D7–D18` (`BAT46W`, 7× Top, 5× Bot) | `-90°`, `0°`, `90°`, `180°` | Pin 1 (katoda) vlevo `(-X)` | Často **`+180°`**; otočení znemožní nabíjení bootstrapů `C_BS`. |
| `LED_0603` | `D4`, `D5` (Top) | `90°` | Pin 1 (katoda) vlevo `(-X)` | Často **`+180°`** podle konkrétního LCSC LED dílu. |
| `JST_GH_SM08B-GHS-TB` | `J1` (Top) | `180°` | Pin 1 `(-4,375; -1,85)` | Velmi často **`+180°`**! Ověřit orientaci otvoru konektoru směrem k okraji desky a polohu pinu 1 (`+BATT`). |
| `CSS2H-3920_Kelvin` | `R4` (Bot) | `180°` | Dlouhá osa podél X (`10,0 × 5,2 mm`) | Ověřit, že dlouhá osa `10 mm` leží vodorovně (`0°`/`180°`, ne otočená o `90°`). |
| `L_Bourns_SRP7028A` | `L1` (Bot) | `0°` | Piny podél osy X (`±2,725 mm`) | Nepolarizovaná, ale ověřit osovou shodu `0°`/`180°` (ne `90°`). |

---

## 6. Tabulka měření, výpočtů a rezerv (DFM / JLCPCB 6L)

| Parametr | Naměřená hodnota (Gerber) | Limit JLCPCB 6L | Rezerva | Stav |
|---|---:|---:|---:|---|
| Min. šířka měděné stopy | `0,150 mm` | `0,090 mm` (abs.) / `0,127 mm` (dop.) | `+0,060 mm` | **PASS** |
| Min. průměr vrtání (`T1`) | `0,300 mm` | `0,150 mm` (6L min.) / `0,200 mm` (std POFV) | `+0,100 mm` | **PASS** |
| `FD6288Q` maskový můstek (`0,50 mm` pitch) | `0,500 − 0,330 = 0,170 mm` | `0,100 mm` (zelená) / `0,120 mm` (jiná) | `+0,050..+0,070 mm` | **PASS** |
| `STM32G071` maskový můstek (`0,50 mm` pitch) | `0,500 − 0,250 = 0,250 mm` nom. (~`0,150 mm` po CAM) | `0,100 mm` (zelená) / `0,120 mm` (jiná) | `+0,030..+0,050 mm` | **PASS** |
| `R4` Kelvin masková hráz | `0,400 mm` | `0,100–0,120 mm` | `+0,280 mm` | **PASS** |
| `R4` pokrytí pastou (plocha) | `7,052 / 11,300 = 62,4 %` (`79,0 %` lin.) | dop. `55–75 %` pro 3920 shunt | v pásmu | **PASS** |
| `FD6288Q` EP pokrytí pastou (2×2) | `3,686 / 7,290 = 50,6 %` | dop. `50–65 %` (IPC-7525) | v pásmu | **PASS** |
| `STM32G071` EP pokrytí pastou (3×3) | `7,367 / 11,903 = 61,9 %` | dop. `50–65 %` (IPC-7525) | v pásmu | **PASS** |
| `BSC028N06LS3` Drain pokrytí pastou (8 oken) | `9,965 / 20,066 = 49,7 %` Cu (`54,0 %` Mask) | dop. `50–60 %` | v pásmu | **PASS** |
| `FID1–FID6` odstup silku od hrany `Ø 2,0 mm` masky | `0,453–7,325 mm` | `> 0,0 mm` (dop. ≥ `0,25 mm`) | `≥ +0,20 mm` | **PASS** |

---

## 7. Parametry objednávky JLCPCB (nejsou neseny v Gerberech)

Parametry, které je nutné nastavit ručně ve formuláři objednávky JLCPCB:
- **PCB:** `6` vrstev, tloušťka `1,6 mm`, barva masky **doporučena zelená** (nejmenší tolerance maskového můstku `0,10 mm` pro `0,50 mm` QFN), povrchová úprava **`ENIG`** (rovný povrch pro `0,5 mm` QFN, `TDSON-8` a POFV), měď dle výsledku výkonového/tepelného review (pozor: `gbrjob` uvádí `1 oz`, pro 4-in-1 ESC zkontrolovat požadavek na `2 oz` outer / `1 oz` inner), **`Via Covering = Epoxy Filled & Capped (POFV)`** (u 6+ vrstev na JLCPCB zdarma — nutné pro via-in-pad pod `Q1–Q24`, `U4–U12`).
- **PCBA:** **`Standard PCBA`**, **`Assemble Both Sides`** (`Top = 107`, `Bottom = 123`), **`Tooling holes: Added by Customer`** (fiducialy `FID1–FID6` jsou již na obou stranách), ruční dopájení po dodání: `J2` (XT60 kabely) a `C14` (`1000 µF` THT low-ESR elektrolyt).

---

## 8. Prioritní seznam oprav a postup opakované kontroly

1. **[P1 – `GB-02`]** V KiCadu přidat výrazné polaritní značení `+` (pad 1, `+BATT_IN`) a `-` (pad 2, `GND`) u `J2` na **`F.SilkS` i `B.SilkS`**.
2. **[P1 – `GB-01`]** Ve schématu doplnit pole `LCSC Part #`, přesná MPN (odstranit zástupné znaky `x` u `STM32G071KBU6N` a `NCP718ASN330T1G`, generické názvy `0.2m`, `Conn_01x08`, `22uH`, `LED`, `LED_3V3`), jmenovitá napětí + dielektrika MLCC (`X7R`/`C0G`) a tolerance rezistorů (`1 %`). Ověřit skladovou dostupnost `R4` (`CSS2H-3920R-L200FE`), `BSC028N06LS3`, `FD6288Q` a `STM32G071KBU6N` na JLCPCB Parts.
3. **[P2 – `GB-05`]** Potlačit `F.Paste` / `B.Paste` na 17 DNP součástkách (`D3` + 16× `1 nF`).
4. **[P2 – `GB-04` + `GB-03`]** Zavřít KiCad po uložení (aby zmizel `.lck`), vyčistit `production/` a přegenerovat kompletní výrobní balík s **oddělenými drill soubory** (`-PTH.drl` a `-NPTH.drl`), bez `drl_map.gbr` v ZIPu, a s časovými razítky novějšími než `Dron_ESC.kicad_pcb`.
5. **[P2 – `GB-06`]** Po nahrání `ZIP + BOM + CPL` na JLCPCB provést povinnou vizuální kontrolu rotací všech 11 skupin součástek (§5.6) v JLCPCB 3D Preview (Top i Bottom) před potvrzením objednávky.
6. **Opakovaná kontrola:** Znovu spustit `analyze_gerbers.py`, ověřit `mtime(ZIP/BOM/CPL) > mtime(.kicad_pcb)`, 0 prázdných `LCSC Part #`, přítomnost `+`/`-` na `F.SilkS` i `B.SilkS` a existenci `-PTH.drl` + `-NPTH.drl`.

---

## 9. Použité a nedostupné nástroje

- **Použité nástroje:**
  - `kicad-happy/analyze_gerbers.py` (spuštěno přes KiCad Python 10.0 → uloženo do `v3-20261228-1848\gerbers_v3.json`).
  - `kicad-cli.exe` (`10.0.1`) na izolované kopii `.kicad_pcb` ve scratch adresáři mimo projekt (verifikace 100% obsahové shody `18:45` vs `18:48:51`).
  - Vlastní read-only Python parsery Gerber X2 / Excellon / ZIP / CSV / `.kicad_pcb` / `.kicad_sch` (přímé měření apertur, ploch pasty, maskových můstků, odstupů silkscreenu, SHA-256 a 1:1 parity BOM/CPL/PCB).
- **Nedostupné / nespouštěné v rámci tohoto dílčího auditu:**
  - Online dotaz na skladovost/ceny JLCPCB/LCSC API (neprováděno) a interaktivní JLCPCB 3D Assembly Preview (vyžaduje nahrání uživatelem).
  - DRC/ERC, layout/SI/PI/EMC a tepelný audit (řeší samostatní recenzenti v rámci v3 review).

---

## 10. Předpoklady a omezení

- Jmenovité napětí baterie `4S LiPo` (`16,8 V` max) je odvozeno z osazených TVS diod `SMCJ18A`/`SMF18A` (`V_RWM = 18 V`, `V_BR min = 20,0 V`) a maximálního vstupu `TPS54331D` (`28 V`). Pokud by deska měla pracovat na `6S` (`25,2 V`), byly by TVS `18A` kritická chyba P0 (řeší audit schématu/napájení).
- Limity JLCPCB (`0,09 mm` 6L stopa/mezera, `0,10/0,12 mm` maskový můstek, POFV zdarma pro 6L) jsou orientační dle aktuálních standardů výrobce a je nutné je při zadávání objednávky potvrdit na webu JLCPCB.
- AI předvýrobní audit nenahrazuje vizuální kontrolu Gerberů v nezávislém prohlížeči (`GerbView` / JLCPCB Gerber Viewer) ani vizuální kontrolu 3D náhledu osazení před zaplacením objednávky.
