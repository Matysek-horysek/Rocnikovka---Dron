# C - Výrobní data (gerbery, vrtání, CPL, rotace, limity JLCPCB), audit v5

Agent C, 28. 12. 2026. Deska sha256 944dba62... (kopie esc_copy5 = originál). Jen čtení, v projektu nic nezměněno.
Počítáno vlastními skripty (gerbonara + shapely, pcbnew 10.0.1) ve scratchpadu `v5_C`; staré mezivýsledky z v4 nepoužity.

**Závěr: žádný P0. Jeden P1 (C-01), a to je úkon v objednávce, ne chyba desky. Výrobní soubory odpovídají aktuální desce.**

## 1. Shoda `production\` s deskou: PASS

| Kontrola | Výsledek |
|---|---|
| Plochy z gerberů proti `data\reexport` (6x měď, 2x maska, 2x pasta, obrys) | symetrický rozdíl 0,000000 mm2 na všech 11 vrstvách |
| Netlist odvozený jen z gerberů + PTH.drl proti IPC-D-356 (1764 bodů, 205 názvů sítí) | 0 rozpojených sítí, 0 zkratů, 0 bodů mimo měď |
| Totéž proti `pads.csv` (204 sítí) | 0 rozpojených, 0 zkratů |
| Vrtání | 919 PTH (855x 0,3; 60x 0,4; 2x 1,2; 2x 3,75) + 4 NPTH 3,2 = 915 prokovů + 8 vrtaných padů; rozdíl 0, duplicity 0 |
| ZIP | 16 souborů, obsah bajtově shodný se složkou `gerbers\` |
| CPL proti `pos.csv` a `pads.csv` | 230/230 (107 Top, 123 Bottom), pozice do 0,0001 mm, úhel i strana sedí |
| BOM proti CPL | 230 = 230, stejné značky, `Quantity` souhlasí |

Potisk v `reexport` nebyl takto geometricky porovnán (jiná volba odečtu masky). Obsah potisku byl zkontrolován vykreslením produkčních gerberů a skriptem značek pinu 1 (kap. 7).

## 2. Nálezy

### C-01, P1, RIZIKO: CPL nemá korekce rotací pro knihovnu JLCPCB
- Místo: `production\Dron_ESC_CPL.csv`, sloupec Rotation = úhel z KiCadu. Podle konvence knihovny nesedí 33 osazovaných dílů: Q1-Q24, U2, U3, U5, U7, U10, U12, D16, D18, J1. Nejisté: U1, D4, J1. (Další 4 jsou STM32, ty se osazovat nemají.)
- Důkaz: C148250 `PG-TDSON-8_...-BL-EP`, C328453 `QFN-24_...-BL-EP2.6`, C603785 `TSOT-23-5_...-BL`. BL = pin 1 vlevo dole (https://image.easyeda.com/files/EasyEDA+Footprint+Naming+Rule+Reference.pdf); KiCad ho má vlevo nahoře, rozdíl 270°. Na spodní straně se úhel počítá jako 180° minus úhel KiCadu (zdroj: Fabrication-Toolkit, `process.py` ř. 252-254).
- Dopad: otočený MOSFET nebo budič = zkrat nebo zničený obvod.
- Proč to není P0: JLCPCB píše, že rotaci lze opravit v souboru, nebo ji podle potisku opraví jejich technici, a při rozporu pošlou e-mail (https://jlcpcb.com/help/article/pcb-assembly-faqs-part-2). Značka pinu 1 je na potisku správně u všech 24 Q a 11 U (kap. 7). Nespoléhat na to: za kontrolu polarity ve výrobním souboru odpovídá zákazník (https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service).
- Oprava: postup v kap. 5. Ověření: všechny řádky checklistu odškrtnuté v náhledu i ve výrobním souboru.

### C-02, P2, RIZIKO: 72 dvojic mědi různých sítí s mezerou 0,09 až pod 0,10 mm (v4: 71)
- F.Cu 25, B.Cu 30, In2 12, In3 5, In1 a In4 0. Minimum je 0,090 mm, limit JLCPCB pro vícevrstvou 1 oz je 0,09/0,09 mm (https://jlcpcb.com/capabilities/pcb-capabilities). Rezerva nula.
- Nově přibyla jedna: F.Cu (155,23; 51,72) `/ESC1/BEMF_W` a `/ESC1/GATE_UH`, souběh asi 2,7 mm. Ostatní změny jsou jen posun stejných dvojic: In2 (183,3; 66,6) GATE_VH/GATE_WH ESC4, B.Cu (149,96; 55,67) a (148,57; 56,23) BEMF_U ESC3 / U9-PF2.
- Dopad: vyrobitelné, vyšší riziko zkratu nebo dotazu výroby. Oprava: pro prototyp přijmout a nechat elektrický test; při další úpravě 0,13 mm. Ověření: `gaps.py`, nebo DRC s mezerou 0,10 mm.

### C-03, P2, POTVRZENO: 8 osazovaných dílů blíž než 2,5 mm od hrany (v4: 7)
- Top: J1 1,04 mm. Bottom: **R105 0,90** (v4 1,04, posunem se zhoršilo), C1 1,07, U3 1,08, C9 1,68, C7 1,71, C12 2,40, **R104 2,45** (nově).
- Důkaz: podmínky osazení JLCPCB (odkaz u C-01) chtějí tělo dílu aspoň 2,5 mm od hrany.
- Dopad: dotaz výroby, pnutí v keramických C1, C7, C9 při odlamování. Oprava: technologické okraje od JLCPCB, raději můstky (mouse bites) než V-CUT, okraje odlamovat opatrně. Ověření: výrobní soubor.

### C-04, P2, POTVRZENO: deska 103,0 x 50,0 mm je pod 70 x 70 mm pro Standard PCBA
- Důkaz: https://jlcpcb.com/capabilities/pcb-assembly-capabilities (okraje i fiducialy "Necessary"). Menším deskám zvolí způsob okrajů JLCPCB (podmínky osazení).
- Dopad: okraje nebo panel, možná vyšší cena; desky přijdou standardně i s okraji (https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order). Oprava: v objednávce zvolit okraje od JLCPCB.

### C-05, P2, POTVRZENO: volby, které se musí zadat ručně
- Vnitřní měď **1 oz** (výchozí je 0,5 oz). Povrch **ENIG** (`.gbrjob` má `Finish: None`).
- Prokovy **Epoxy Filled & Capped**: 304 prokovů 0,3 mm leží v otvorech masky (v4: 294). F 297: 12 motorových padů po 21, Q3/Q7/Q9/Q15/Q21 po 6, Q19 4, U4 1, U5 2, U6 6, U7 2. B 7: U9 1, U10 1, U11 2, U12 3. Okraj díry zasahuje pod pastu u 47 z nich. Jen Tented nebo Plugged by odsálo pájku.
- U 6 vrstev je to podle JLCPCB zdarma a výchozí, otvor do 0,5 mm (https://jlcpcb.com/help/article/pcb-via-covering). V objednávce to přesto zkontrolovat.
- Maska zelená (ne černá ani bílá): nejužší můstek 0,115 mm u FD6288Q, limit 0,10 mm pro zelenou, 0,13 mm pro černou a bílou.

### C-12, P2, POTVRZENO: STM32 (U4, U6, U9, U11) jsou stále v BOM i CPL
- Místo: BOM řádek `STM32G071KBU6N UFQFPN-32,"U11,U4,U6,U9"` (C529351), v CPL 4 řádky.
- Dopad: při nahrání beze změny je JLCPCB nacení a osadí. Nic se tím nezničí, ale není to záměr. Postup v kap. 6.

### P3
- C-06: "1", "J1", MW1 a R38 jsou pod tělem J1; R45 pod R4. MW1 je 6 mm od svého padu. Pin 1 u J1 ukáže po osazení jen čárka vpravo.
- C-07: U/V/W jsou jen dole, motorové pady jen nahoře. MV1-MV4, MU2 nemají popisek.
- C-08: obrysy pouzder 0,12 až 0,127 mm, limit potisku 0,15 mm. Texty 1,0/0,15 mm vyhovují.
- C-09: horní hrana obrysu je šikmá o 0,095 mm na 61 mm (y 31,398 až 31,302).
- C-10: FID2 má střed 3,69 mm od hrany; JLCPCB chce 3,35 mm včetně volné plochy. S fiducialy na okrajích nevadí.
- C-11: D6 je 0,95 mm od C14 a 1,1 mm od J2; pad + u J2 je na měď napojen plně, bude chtít silnou páječku a předehřev.
- C-13: B.Cu (135,46; 64,82): otvor masky k cizí mědi 0,0886 mm, doporučeno 0,09 mm. Zanedbatelné.
- 104 součástek a značek nemá na potisku označení (mimo jiné C16, C17, R87, R104, R105). Pro oživování mít po ruce výkres.

## 3. Naměřená minima proti limitům JLCPCB (6 vrstev, 1 oz)
Limity: https://jlcpcb.com/capabilities/pcb-capabilities

| Parametr | Deska | Limit | Stav |
|---|---|---|---|
| Trasa | 0,15 mm | 0,09 | PASS |
| Mezera | 0,09 mm | 0,09 | na hraně, C-02 |
| Prokov díra/pad | 0,3/0,6; 0,4/0,8 | 0,15/0,25 | PASS |
| Prstenec PTH (C14, J2) | 0,60; 1,125 mm | 0,15 | PASS |
| Díra-díra, celá deska | 0,299 mm (165,25; 66,65) | 0,20 | PASS |
| Pole u R4: +BATT_IN 42 ks, rozteč 0,65 | díra-díra 0,35 mm | 0,20 | PASS |
| Pole u R4: +BATT 44 ks, rozteč od 0,605 | díra-díra 0,305 mm | 0,20 | PASS |
| Díra prokovu k cizí mědi, vnější i vnitřní | 0,277 mm | 0,20 | PASS |
| Vrtaný pad C14/J2 k cizí mědi uvnitř | 0,80 mm | 0,30 | PASS |
| NPTH k mědi (H1-H4) | 0,20 mm | 0,20 | PASS, na hraně |
| Měď k okraji | 0,50 mm | 0,20 fréza / 0,40 V-CUT | PASS |
| Můstek masky | 0,115 mm | 0,10 zelená | PASS |
| Potisk k otvoru masky | 0,154 mm | 0,15 | PASS |
| Text potisku | 1,0/0,15 mm | 1,0/0,15 | PASS |

### Místa změněná od v4 (nejbližší prokov k padu, od hrany díry)
| Místo | Hodnota | Hodnocení |
|---|---|---|
| Q7 pin 5 | 6 nových prokovů přímo v padu | v pořádku jen s Filled & Capped |
| Q19 pin 5 | 4 nové prokovy přímo v padu | totéž |
| R4 pad 1 a 4 | 0,45 mm | mimo pad, PASS |
| R4 Kelvin pady 2, 3 | 0,77; 0,74 mm | PASS |
| U3 pin 2 | 0,413 mm | mimo pad, PASS (nejbližší u U3 je pin 3: 0,388 mm) |
| R87 | 1,29; 0,84 mm | PASS |

Žádný prokov neleží v otvoru masky jen částečně: každý je buď celý uvnitř, nebo aspoň 0,12 mm mimo.

## 4. DFA
- Nejmenší mezery těl: C83-D17 0,55; C27-D7, C66-D15, Q14-R63, Q20-R87 0,56 mm. Orientační minimum JLCPCB je 0,3 mm (https://jlcpcb.com/blog/pcb-component-placement-guide-2026). PASS, žádná kolize.
- Po posunu: Q20-R87 0,51 -> 0,56; U11-C70 0,96 -> 1,15; C71-R104 0,67 -> 0,61 mm.
- Fiducialy: 3 nahoře, 3 dole, měď 1,0 mm, maska 2,0 mm, cizí měď od 1,5 mm od středu. PASS.
- Pasta: 17 neosazených dílů (DNP) nemá žádnou aperturu. PASS.
- Oboustranné osazení: vyžaduje Standard PCBA.

## 5. Rotace: co přesně dělat v náhledu
Soubor `C_rotace_checklist.csv` (55 řádků, aktuální LCSC čísla z BOM, spočítáno z padů).
1. Nahrát BOM a CPL, dojít na stránku s rozmístěním dílů.
2. Vzít řádek z checklistu, najít díl a přečíst sloupec **CÍLOVÝ STAV**. Ten je závazný, úhel je jen pomůcka.
3. Porovnat značku na modelu (tečka, proužek katody) s trojúhelníkem nebo tečkou **na potisku desky**. Musí být u sebe. JLCPCB svou červenou tečku nenazývá pin 1, je to jen značka orientace, která má sedět na tečku potisku (FAQ výše).
4. Když nesedí, díl otáčet po 90°, dokud nesedí. Očekává se 270° u Q a většiny U, 180° u J1, D16, D18.
5. Zkontrolovat i velké pady: u MOSFETu drain (pin 5) proti velké ploše.
6. Spodní stranu kontrolovat v pohledu Bottom. Texty checklistu jsou psané pro pohled zespodu; na desce musí být potisk čitelný, ne zrcadlený.
7. Zapnout **Confirm Parts Placement** a **Confirm Production File** a ve výrobním souboru vše projít podruhé. Potvrzení má časový limit, potom jde zakázka do výroby (https://jlcpcb.com/help/article/how-to-confirm-the-production-file).

Nejpozorněji: U1, D4, J1 (model není ověřen). J1 C42376901 je náhrada od jiného výrobce než ve v4.

## 6. Ruční pájení STM32 (U4, U6 nahoře; U9, U11 dole)

### Objednávka
- JLCPCB dovoluje obojí: díl odškrtnout a zvolit **Do Not Place** (https://jlcpcb.com/help/article/component-matching-guidelines-for-pcba-orders), nebo ho v souborech nemít; při neshodě BOM a CPL se dá **Continue** (https://jlcpcb.com/help/article/common-bom-and-cpl-matching-issues-and-explanations).
- Doporučení: vyřadit z **obou** souborů (1 řádek BOM, 4 řádky CPL, zbude 226 dílů). Nejde to omylem zaškrtnout a nevznikne neshoda. Gerbery se nemění.

### Pasta
- JLCPCB dělá otvory v šabloně jen pro osazované díly: "Pads for components not selected for placement will not have stencil openings." (https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders). Šablona vychází z ověřených dat osazení, ne přímo z gerberů.
- Pads STM32 tedy přijdou **holé, zlacené, bez cínu**, i když F.Paste a B.Paste apertury mají. Na gerberech není třeba nic měnit.
- Pro QFN je to spíš výhoda: rovné plošky, čip nesedí na kopečcích. Nevýhoda: pastu je třeba nanést ručně. Kdo by cín chtěl, musí si zvláštní apertury vyžádat v poznámce; nedoporučuji.
- Prokovy v chladicí ploše (U4 1, U6 6, U9 1, U11 2) s Filled & Capped cín neodsají.

### Přístup horkým vzduchem
| Čip | Na stejné straně nejblíž | Na opačné straně pod čipem |
|---|---|---|
| U4 | D7 0,99; C17 1,28; D13 1,32; R35 1,35 mm | **U9 (překryv)**, R72, R82, R83 |
| U6 | C34 1,30; R66 1,42; R49 1,64 mm | D16, R106; C86 0,23 mm |
| U9 | C53 1,50; C51, R72, R73 1,70 mm | **U4 (překryv)**, C15, R26, R27, R35 |
| U11 | C70 1,20; R87 1,29; C69 1,69 mm | C33, R50-R52; U6 je 2,25 mm stranou |

- Zapájet půjde. Do 5 mm jsou jen nízké díly (0603, 1206, SOD-323, QFN, MOSFET), nic vysokého; J1, L1, R4, C14 a J2 jsou dál.
- U4 a U9 se kryjí v ploše asi 2,9 x 2,2 mm: při pájení druhého se prohřeje i první. Držet ho bude povrchové napětí cínu, desku tedy netlačit a neklepat s ní.
- Doporučený postup (úsudek, ne citace): předehřev zespodu asi 120-150 °C, tavidlo, málo pasty na středovou plochu (asi 50-60 %), úzká tryska, malý průtok, okolí krýt kaptonem. Nejdřív U9 a U11, potom U4 a U6. **C14 a J2 až úplně nakonec.** Po každém čipu změřit zkrat +3V3_ESC proti GND.

### Orientace pinu 1 (trojúhelník na potisku, vidět i po osazení)
- U4 (pohled shora): vlevo nahoře. U6 (shora): vlevo dole.
- U9 (pohled zespodu): **vpravo dole**. U11 (zespodu): vlevo dole.
- Čipy nejsou natočené stejně, každý kontrolovat zvlášť.

## 7. Potisk: PASS
- Trojúhelník nebo tečka pinu 1 je u správného padu u všech 24 Q a U1-U7, U9-U12 (měřeno v produkčních gerberech; nejbližší pad ke značce je vždy pin 1).
- Trojúhelníky STM32 jsou 0,88 mm od středu padu 1, mimo tělo čipu.
- `+` a `-` u J2 na obou stranách správně (+ u +BATT_IN y 50,3; - u GND y 62,3). M1-M4 sedí na sítě ESC1-ESC4. Šipka FWD míří doleva.
- Posun dílů nezakryl žádný nový text (porovnání v4 a v5: 0 změn). Do otvorů masky potisk nezasahuje.

## 8. Stav nálezů v4
| v4 | Stav | Důkaz z aktuálních souborů |
|---|---|---|
| C-01 rotace | OTEVŘENO | CPL = úhly KiCadu 230/230; checklist nový |
| C-02 mezery 0,09-0,10 | OTEVŘENO, 71 -> 72 | přibyla F.Cu (155,23; 51,72) |
| C-03 díly u hrany | OTEVŘENO, 7 -> 8 | R105 1,04 -> 0,90; nově R104 2,45 mm |
| C-04 rozměr desky | OTEVŘENO (vlastnost desky) | 103,0 x 50,0 mm |
| C-05 volby objednávky | OTEVŘENO, prokovů 294 -> 304 | +6 Q7, +4 Q19; `Finish: None` |
| C-06 až C-11 (P3) | OTEVŘENO | beze změny, kap. 2 |

## 9. NEOVĚŘENO
- Skutečný náhled JLCPCB (vyžaduje nahrání a přihlášení).
- Přesné modely U1 C129947, U2 C9865, D4 C2286, J1 C42376901, D1, D2, D6 a D7-D18 C2991954. Úhel je odvozen z obdobných dílů nebo tabulek.
- Konvence úhlu na spodní straně: z kódu pluginu, ne z dokumentace JLCPCB.
- Udržení L1, R4 a spodních MOSFETů při druhém přetavení (chybí hmotnosti). Na které strany přijdou okraje.
- Stránky JLCPCB jsem četl přes převod na text; před objednáním porovnat hodnoty na webu.
