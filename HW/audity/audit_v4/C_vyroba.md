# C - Výrobní data (gerbery, vrtání, CPL, rotace, limity JLCPCB)

Průběžný soubor agenta C, 28. 12. 2026. Jen čtení, v projektu nic nezměněno.

## 1. Shoda `production\` s aktuální deskou (sha256 b23e67e3...)

- Čerstvý export z kopie se stejnými volbami jako produkce (`--no-x2 --subtract-soldermask`): všech 13 gerberů a `.gbrjob` se liší JEN datem (řádky CreationDate a "Created by"). Vrtání PTH i NPTH také jen datem.
- Nezávisle geometricky (gerbonara + shapely, produkce proti `data\reexport`): symetrický rozdíl ploch 0,000000 mm2 na F/In1-In4/B.Cu, F/B.Mask, F/B.Paste, Edge.Cuts. Potisk v `data\reexport` byl exportovaný bez odečtu masky, porovnán proto textově s exportem se shodnými volbami: shodný.
- Vrtání: 896 PTH (832x 0,3; 60x 0,4; 2x 1,2; 2x 3,75) + 4 NPTH 3,2 = přesně `vias.csv` (892) + vrtané pady (8), rozdíl 0, duplicity 0.
- ZIP: 16 souborů, všechny bajtově shodné se složkou `gerbers\`, žádný navíc ani chybějící, bez drl_map.
- CPL (18:45:08): 230/230 dílů shodných s `pos.csv` i `pads.csv` (pozice do 0,0001 mm, úhel, strana). BOM = CPL = 230, bez rozdílu, `Quantity` souhlasí.
- Závěr: uložení desky v 19:16:12 nezměnilo nic, co by se promítlo do výrobních dat.
- Čas `CPL` (18:45:08) je sice starší než deska, obsah je ale totožný. Poslední úpravy (potisk, pasta DNP) polohy dílů nezměnily.

## 2. Nálezy

Žádný P0. Jeden P1 (podmínka před zaplacením, ne chyba desky).

### C-01, P1, RIZIKO: CPL je surový export z KiCadu bez korekcí JLCPCB
- Místo: `production\Dron_ESC_CPL.csv`. Podle konvence knihovny nesedí úhel u 37 z 53 polarizovaných dílů: Q1-Q24, U2-U7, U9-U12, J1, D16, D18. U1, D4 a D5 jsou nejisté.
- Důkaz: `Rotation` = úhel z KiCadu u všech 230 řádků. EasyEDA/JLCPCB má u těchto čísel při 0° pin 1 vlevo dole (přípona -BL): C148250 `PG-TDSON-8_...-BL-EP`, C529351 `UFQFPN-32_...-BL-EP`, C328453 `QFN-24_...-BL-EP2.6`, C603785 `TSOT-23-5_...-BL`. KiCad footprint má pin 1 vlevo nahoře, rozdíl je 270°. Význam BL/RD: https://image.easyeda.com/files/EasyEDA+Footprint+Naming+Rule+Reference.pdf (s. 3). Názvy: https://www.flux.ai/lcsc/bsc028n06ns.md, .../stm32g071kbu6n.md, .../fd6288q.md, .../ncp718asn330t1g.md
- Spodní strana: JLCPCB bere úhel při pohledu na díl, tedy 180° minus úhel KiCadu (zdrojový kód https://github.com/bennymeg/Fabrication-Toolkit, `plugins/process.py`, ř. 252-254). Proto jsou vedle i D16 a D18.
- Dopad: otočený MOSFET nebo QFN znamená zkrat nebo zničený obvod.
- Protiargument: JLCPCB úhel před výrobou ukáže v náhledu a dovolí opravit; obsluha kontroluje i potisk pinu 1, který je na desce správně. Proto ne P0. Přímé ověření přes EasyEDA API nevyšlo (HTTP 403), v náhledu JLCPCB to ověřeno není.
- Oprava: projít `C_rotace_checklist.csv` řádek po řádku a díly otočit v náhledu. Závazný je sloupec CÍLOVÝ STAV, úhel je jen pomůcka. Footprinty U2, U5, U7, U10, U12 nemají ve veřejných tabulkách záznam, plugin by je tiše neopravil.
- Ověření: v náhledu Top i Bottom sedí všech 55 řádků; zapnout "Confirm Parts Placement".

### C-02, P2, RIZIKO: 71 míst s mezerou 0,09-0,10 mm, tedy na minimu JLCPCB
- Místo: F.Cu 24, B.Cu 30, In2 12, In3 5 (dvojice ostrůvků různých sítí). Příklady: F.Cu (159,19; 58,75) /DSH1 a /ESC1/IN_UL; In3 (142,59; 49,46) +3V3_ESC a +10V_DRV; B.Cu (148,42; 50,51) ESC3 MOTOR_V a MOTOR_U.
- Důkaz: změřeno v gerberech; minimum JLCPCB pro vícevrstvou 1 oz je 0,09/0,09 mm (https://jlcpcb.com/capabilities/pcb-capabilities). Rezerva nula.
- Dopad: vyrobitelné, ale vyšší riziko zkratu nebo dotazu výroby. Oprava: pro prototyp přijmout, nechat elektrický test (flying probe); příště 0,13 mm a víc.

### C-03, P2, POTVRZENO: 7 osazovaných dílů blíž než 2,5 mm od hrany
- J1 1,04 mm (Top); R105 1,04; C1 1,07; U3 1,08; C9 1,68; C7 1,71; C12 2,40 mm (Bottom). Měřeno od obrysu těla ve vrstvě Fab.
- Důkaz: podmínky JLCPCB, bod 2.3: tělo dílu nejméně 2,5 mm od hrany (https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service).
- Dopad: dotaz výroby, pnutí v MLCC C1, C7, C9 při odlamování. Oprava: nechat JLCPCB přidat okraje (Edge Rails by JLCPCB); preferovat frézování s můstky před V-CUT. Ověření: výrobní soubor před schválením.

### C-04, P2, POTVRZENO: deska 103,0 x 50,0 mm je pod minimem 70 x 70 mm pro Standard PCBA
- Důkaz: https://jlcpcb.com/capabilities/pcb-assembly-capabilities; podle https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq se menším deskám přidají technologické okraje.
- Dopad: ne blokátor, jen okraje nebo panel a možná vyšší cena. Oprava: zvolit okraje a fiducialy od JLCPCB, nepočítat s dodáním přesně podle obrysu bez odlomení.

### C-05, P2, POTVRZENO: volby objednávky, bez kterých data nestačí
- Vnitřní měď je u JLCPCB výchozí 0,5 oz (stejná stránka capabilities), deska počítá s 1 oz. `.gbrjob` uvádí `Finish: None`. Obojí je nutné zadat ručně.
- 294 prokovů 0,3 mm leží v otvorech masky: F 287 (12 motorových padů po 21, Q3/Q9/Q15/Q21 po 6, U4 1, U5 2, U6 6, U7 2), B 7 (U9 1, U10 1, U11 2, U12 3); 33 z nich pod pastou. Je nutné "Epoxy Filled & Capped". U 6 vrstev je to výchozí a zdarma, otvor 0,2-0,5 mm (https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv). Jen "Tented" nebo "Plugged" by odsálo pájku.
- Maska: nejužší můstek 0,115 mm (pad-EP u FD6288Q, 48x na každé straně). Limit je 0,10 mm pro zelenou, červenou, žlutou, modrou, fialovou, ale 0,13 mm pro černou a bílou. Černou ani bílou masku nevolit.

### P3
- C-06: nápis "1" u J1 (179,98; 34,30) a texty MW1 a R38 leží pod tělem konektoru; po osazení zůstane vidět jen čárka u pinu 1 vpravo. "MW1" je 6 mm od svého padu.
- C-07: písmena U/V/W jsou jen na spodní straně, motorové pady jen nahoře; nahoře je vidět MU a MW, MV1-MV4 jsou skryté.
- C-08: čáry potisku 0,12-0,127 mm (obrysy pouzder) pod limitem 0,15 mm; texty jsou v pořádku.
- C-09: horní hrana Edge.Cuts je šikmá o 0,095 mm na 61 mm (y 31,398 až 31,302).
- C-10: FID2 má střed 3,69 mm od hrany, okraj otvoru masky 2,69 mm; JLCPCB chce 3,35 mm včetně volné plochy. S okraji od JLCPCB nevadí.
- C-11: ruční pájení: tělo D6 je 0,95 mm od obrysu C14 a 1,1 mm od padu J2; pad + u J2 je na měď napojen plně (bez tepelných můstků), bude potřeba silná páječka a předehřev.

## 3. Opravy z v3 ověřené v gerberech
- J2: `+` (224,8; 45,8) a `-` (224,8; 66,8) na Top i Bottom, výška 1,8, tloušťka 0,3 mm. `+` je u padu 1 (+BATT_IN, y 50,3), `-` u padu 2 (GND, y 62,3). OPRAVENO.
- "v2.0", M1-M4 na obou stranách, U/V/W dole, "1" u J1. M1=ESC1 (U4, DSH1), M2=ESC2 (U6, DSH2), M3=ESC3 (U9, DSH3), M4=ESC4 (U11, DSH4); U/V/W sedí na sítě MOTOR_U/V/W. OPRAVENO (výhrady C-06, C-07).
- PTH/NPTH odděleno, drl_map v ZIPu není. OPRAVENO.
- Pasta u 17 DNP (D3, 16x 1 nF): žádná apertura. OPRAVENO.
- Fiducialy: nejbližší měď 1,5 mm od středu, maska 2,0 mm. OPRAVENO.

## 4. Naměřená minima proti limitům JLCPCB

| Parametr | Deska | Limit JLCPCB | Stav |
|---|---|---|---|
| Trasa | 0,15 mm | 0,09 | PASS |
| Mezera | 0,09 mm | 0,09 | na hraně, C-02 |
| Prokov díra/pad | 0,3/0,6; 0,4/0,8 | 0,15/0,25 | PASS |
| Prstenec PTH (C14, J2) | 0,6; 1,125 mm | 0,15 | PASS |
| Díra-díra | 0,299 mm | prokovy 0,20 | PASS |
| POFV prokov k běžné díře | 1,60 mm | nad 0,45 | PASS |
| Díra prokovu k cizí mědi | 0,277 mm | 0,20 | PASS |
| NPTH k mědi | 0,20 mm | 0,20 | PASS, na hraně |
| Měď k okraji | 0,50 mm | 0,20 fréza / 0,40 V-CUT | PASS |
| Můstek masky | 0,115 mm | 0,10 (černá, bílá 0,13) | PASS pro zelenou |
| Text potisku | 1,0 / 0,15 mm | 1,0 / 0,15 | PASS |

- `.kicad_dru` není v porovnávaných hodnotách benevolentnější než stránka JLCPCB. Chybí v něm můstek masky a vzdálenost dílů od hrany.
- Mezi pady prokovů stejné sítě je 416 dvojic pod 0,09 mm; různé sítě 0. Bez vlivu.
- Okolo H1-H4 je měď 0,2 mm od díry, jen GND.
- Pasta: Drain Q 50 % (8 oken), EP STM32 62 % (9 oken), EP FD6288Q 51 % (4 okna), R4 62 %. PASS.
- Programovací pady TP10/11, TP14/15, TP18/19, TP22/23 (1,0 mm) jsou volné, mezera od sousedů nejméně 0,6 mm. PASS.

## 5. Mimo rozsah, předat agentovi B
- BOM řádek Q1-Q24: C148250 je v katalogu JLCPCB i LCSC BSC028N06NS, ne BSC028N06LS3 G (podle vyhledávání C534316). Zdroj `data\lcsc_raw.json`.
- L1 C1330991: sklad 0 v JLCPCB i LCSC v době stažení.

## 6. NEOVĚŘENO
- Skutečný náhled JLCPCB (vyžaduje nahrání a přihlášení). EasyEDA API vrátilo 403 pro všech 15 dotazů, dál jsem to neobcházel.
- Korekce U1 (180 nebo 270), D4 a D5 (0 nebo 180); u D1, D2, D6, D7-D18, U2, J1 je korekce z obdobných dílů nebo tabulek, ne z přesného LCSC čísla.
- Výška dílů: JLCPCB na uvedených stránkách limit neuvádí. Udržení L1, R4 a MOSFETů na spodní straně při druhém přetavení (chybí hmotnosti).
- Na které strany dá JLCPCB okraje a zda V-CUT nebo můstky.
