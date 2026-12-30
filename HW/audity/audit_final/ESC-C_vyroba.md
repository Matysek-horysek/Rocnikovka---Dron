# ESC-C: výroba a osazení (Dron_ESC), závěrečná kontrola 29. 12. 2026

**Závěr: desku lze objednat. BOM, CPL i gerbery sedí na desku, žádný P0. Před zaplacením je nutné rozhodnout o STM32 (ESC-C-02) a projít rotace v náhledu JLCPCB (ESC-C-01).**

Přílohy: `ESC-C_bom_katalog.csv` (39 řádků proti katalogu), `ESC-C_rotace_checklist.csv` (55 dílů, **nahrazuje** checklist z v5, ten má u STM32 už neplatné údaje).

## 1. Nálezy

| ID | Záv. | Stav | Místo a důkaz | Dopad | Oprava a ověření |
|---|---|---|---|---|---|
| ESC-C-01 | P1 | RIZIKO | **CPL má úhly z KiCadu, ne z knihovny JLCPCB.** `production/Dron_ESC_CPL.csv`: 230/230 úhlů = KiCad. Podle názvů knihovních pouzder nesedí 34 dílů: Q1-Q24, U2, U3, U5, U7, U9, U10, U12, D16, D18, J1. Názvy: C148250 `...-BL-EP`, C328453 `...-BL-EP2.6`, C603785 `...-BL` (pin 1 vlevo dole, KiCad ho má vlevo nahoře). Spodní strana: úhel = 180° minus úhel KiCadu. | Otočený MOSFET nebo budič = zkrat. JLCPCB rotace obvykle opraví podle potisku, za kontrolu ale odpovídá zákazník. | V náhledu projít všech 55 řádků nového checklistu, závazný je sloupec CÍLOVÝ STAV. Zapnout Confirm Parts Placement a ve výrobním souboru zkontrolovat podruhé. |
| ESC-C-02 | P2 | POTVRZENO | **STM32 jsou zpět v osazovací sadě.** Commit b7fb3f5: BOM řádek `STM32G071K8U6, C724237, 4 ks`, v CPL U4, U6 (top), U9, U11 (bottom). Zadání počítá s ručním pájením. | Při nahrání beze změny je JLCPCB osadí a naúčtuje (7,63 USD/ks, od 10 ks 6,66). Kdo si čipy koupí i sám, platí dvakrát. | Rozhodnout podle kap. 2. Ověření: počet dílů v objednávce 230, nebo 226. |
| ESC-C-03 | P2 | POTVRZENO | **Checklist rotací z v5 je u STM32 neplatný.** Uvádí C529351 (`-BL-EP`, korekce 270°) a „NEOSAZOVAT“. Nový C724237 má v knihovně `UFQFPN-32_L5.0-W5.0-P0.50-TL-EP3.5`, pin 1 vlevo nahoře, korekce 0°. | Kdo by čip v náhledu otočil o 270° podle v5, osadí ho špatně. | Použít nový checklist. Správné úhly: U4 0°, U6 90°, U9 180° (v CPL je 0), U11 90°. Pin 1: U4 vlevo nahoře, U6 vlevo dole (shora); U9 vpravo dole, U11 vlevo dole (zespodu). |
| ESC-C-04 | P2 | RIZIKO | **R4 bočník C4126121: skladem 17 ks**, předobjednat jde 15. Záloha C2073640 (stejná hodnota i pouzdro) má 6 ks. Na 5 desek je potřeba 5. | Když se vyprodá, nejde osadit měření proudu ani hlavní cesta +BATT. | Objednat brzy, sklad zkontrolovat v den objednávky. |
| ESC-C-05 | P2 | RIZIKO | **71 dvojic sítí s mezerou 0,09 až pod 0,10 mm** (v5: 72): F.Cu 24, B.Cu 30, In2 12, In3 5, In1 a In4 0. Minimum 0,09 mm = limit JLCPCB, rezerva nula. Úprava MCU přidala jen posuny (např. IN_VL/IN_WL ESC1 u 165,17; 56,89), jedna dvojice zmizela. | Vyrobitelné, vyšší riziko zkratu nebo dotazu výroby. | Pro prototyp přijmout, nechat elektrický test 100 %. |
| ESC-C-06 | P2 | POTVRZENO | **304 prokovů 0,3 mm leží v padech**: 12 motorových padů po 21; Q3, Q7, Q9, Q15, Q21 po 6; Q19 4; středové plochy U4 1, U5 2, U6 6, U7 2, U9 1, U10 1, U11 2, U12 3. Žádný neleží na okraji padu. | S prokovy jen „tented“ nebo „plugged“ odteče pájka z MOSFETů a QFN. | Zvolit Epoxy Filled & Capped. U 6 vrstev zdarma, díra do 0,5 mm (jlcpcb.com/help/article/pcb-via-covering). |
| ESC-C-07 | P2 | POTVRZENO | **Díly blíž než 2,5 mm od hrany** (tělo nebo pad): J1 0,81; R105 0,86; C1 1,00; U3 1,05; C9 1,11; C7 1,14; R3 2,03; C12 2,32; R104 2,41 mm. Deska 103 x 50 mm je pod 70 x 70 mm pro Standard PCBA, ta chce okraje i fiducialy (jlcpcb.com/capabilities/pcb-assembly-capabilities). | Bez okrajů dotaz nebo odklad zakázky. Při lámání okrajů praskají keramické C1, C7, C9. | Okraje nechat přidat JLCPCB, spoj můstky (mouse bites), ne V-CUT u C1, C7, C9, R105. |
| ESC-C-08 | P3 | POTVRZENO | Schéma nemá žádné LCSC číslo; hodnota MCU je `STM32G071KBU6`, v BOM správně `STM32G071K8U6`. Symbol je stále varianta N (pin 17 = PB15, u čipu bez N je tam PB2). | Pro tuto objednávku nic, pin 17 je nezapojený. Nový export BOM by čísla ztratil. | BOM nepřegenerovávat ze schématu. |
| ESC-C-09 | P3 | POTVRZENO | `Dron_ESC.kicad_pro` (necommitováno) vypíná 4 kontroly DRC. Se vším zapnutým vyjde jen 46x prokov mimo střed trasy a 17x odchylka od knihovny (odebraná pasta u 17 DNP). | Žádný. | Nic. |

## 2. STM32: co plyne z commitu b7fb3f5

Audit v5 STM32 z BOM vyřadil, protože C529351 (KBU6N) byl vyprodaný. Commit b7fb3f5 přesunul IN_WL z pinu 17 na pin 16 (PB1), zvolil C724237 (766 ks skladem) a čipy do sady vrátil.

- **Varianta A, doporučená: nechat je osadit JLCPCB.** Nic neměnit, 39 řádků, 230 dílů. Na 2 desky 8 ks (asi 61 USD), na 5 desek 20 ks (asi 133 USD), bez poplatků. Odpadne horkovzdušné pájení QFN pod středovou plochou a kryjící se U4 a U9. Čipy samostatně nekupovat.
- **Varianta B: pájet ručně.** Smazat 1 řádek BOM **a** 4 řádky CPL (U4, U6, U9, U11), zbude 38 řádků a 226 dílů. Gerbery se nemění. Plošky přijdou bez pasty.
- Hodí se K8U6 i starší KBU6N: PB1 je na pinu 16 u obou (ST DS12232 rev. 5, obr. 6, str. 39) a lišící se piny 17 a 26-29 jsou na všech čtyřech čipech nezapojené. Firmware ale musí mít dolní fázi W na PB1.

J2 a C14 v BOM ani CPL nejsou, to odpovídá ručnímu pájení. Chybí i 17 DNP (16x 1 nF, D3), motorové pady a testovací body, správně.

## 3. PASS

- **BOM = CPL = deska = schéma:** 39 řádků, 230 dílů, shodné množiny, počty sedí, žádný duplicitní refdes. Schéma a deska se shodují v hodnotě i pouzdru u všech 288 dílů; na desce navíc jen FID1-6 a logo.
- **CPL:** 230/230 pozic s odchylkou 0 mm, strana i úhel shodné s deskou, včetně posunutého D13 (163,00; 57,70).
- **Katalog:** všech 39 čísel existuje, model, třída, pouzdro, hodnota i napětí sedí. 19 Basic, 20 Extended. Sklad stačí na 5 desek. Další nízké sklady: R3 573, U3 1 304, D1 1 709, L1 1 758, D6 2 812; Q1-Q24 12 257 (potřeba 120).
- **Checklist rotací:** poloha pinu 1 u všech 55 dílů přepočtena z aktuálních padů, cílové stavy v5 sedí. Značky pinu 1 jsou na potisku.
- **Změny od v5:** b7fa1e2 = 24 tras GND 0,75 mm na B.Cu (14,6 mm, Q6). b7fb3f5 = přepojení pinu 16/17 u čtyř MCU, posun D13 a dvou prokovů. Prokov bootstrapu D13 je teď 0,42 mm od plošek U4, dřív 0,22 mm.
- **62dc92c:** změnily se jen výplně zón. Trasy, prokovy, pady a díly jsou beze změny. Měď je na všech 6 vrstvách nejméně 3,25 mm od středu H1-H4 (dřív 1,8 mm). Zóny přišly o 80 až 92 mm2 na vrstvu, tedy o 2,5 až 7 %.
- **DFM:** trasa min. 0,15 mm; prokovy 855x 0,3/0,6 a 60x 0,4/0,8 (prstenec 0,15 a 0,20); C14 1,2/2,4 a J2 3,75/6,0 mm; díra-díra min. 0,299 mm; pad k cizí trase vždy přes 0,12 mm. DRC se zapnutými pravidly JLCPCB a přepočtenými zónami: 0 chyb.
- **Pasta:** středové plochy dělené (FD6288Q 51 %, STM32 65 %, MOSFET 53 % celého dílu), DNP a díly mimo BOM pastu nemají.
- **Rozestupy dílů:** žádný překryv, plošky C44-U7 0,59 mm. Oboustranné osazení znamená Standard PCBA.
- **Fiducialy:** 3 nahoře, 3 dole.
- **Logo:** necommitovaný soubor se od verze v gitu liší jen zápisem. Tvar soubor/git/deska má rozdíl 0,0000 mm2. Na desce je v potisku nahoře (128,3-139,5; 59,6-70,9). Nezasahuje do žádného padu ani značky; leží pod ním 13 zakrytých prokovů.

## 4. Volby při objednávce

| Volba | Nastavit |
|---|---|
| Vrstvy, rozměr | 6 vrstev, 103,0 x 50,0 mm, FR-4 |
| Tloušťka | 1,6 mm, řízená impedance ne |
| Měď vnější / **vnitřní** | 1 oz / **1 oz** (vnitřní zadat ručně) |
| Povrch | **ENIG** (v gerberech není uveden) |
| Prokovy | **Epoxy Filled & Capped** |
| Maska | zelená |
| Test | elektrický test 100 % |
| Osazení | **Standard PCBA, obě strany**, okraje a fiducialy od JLCPCB |
| Potvrzení | **Confirm Production File** a **Confirm Parts Placement** zapnout |
| Náhrady dílů | nepřijímat bez kontroly |

## 5. Neověřeno

- Skutečný náhled JLCPCB (vyžaduje přihlášení a nahrání). Pouzdra v knihovně znám jen podle názvů z flux.ai, EasyEDA dotaz odmítla (403).
- Přesný název pouzdra pro U1, U2, J1, D1, D2, D4, D6 a D7-D18: úhel odvozen z obdobných dílů. **U1, D4 a J1 prohlédnout nejpozorněji.**
- Pravidlo úhlu na spodní straně je z veřejných nástrojů pro KiCad (Fabrication-Toolkit, KiBot), ne z dokumentace JLCPCB.
- Maskové můstky (v5: nejméně 0,115 mm) a shodu gerberů jsem znovu neměřil; maska se od v5 změnila jen u D13.
- Celková cena a poplatky JLCPCB.
