# Audit v5 - agent B: součástky, footprinty, piny, BOM, LCSC

Deska: aktuální soubory po commitu ce8b615. Katalog JLCPCB dotázán 2026-12-28, 21:46:43-21:47:46, jedním vláknem, všech 39 řádků. Tabulka: `B_bom_lcsc.csv`, surová data: `data\B_lcsc_raw.json`. Nic mimo `HW\audit_v5` a scratchpad jsem neměnil.

**Výsledek: 38 z 39 řádků BOM lze objednat tak, jak jsou. Zbývá vyřadit STM32 a předem ho koupit.** Žádné P0. Jedno P1 (dostupnost STM32), čtyři P2, tři P3.

## Nálezy

### B5-01 | P1 | RIZIKO | STM32G071KBU6N je skoro všude vyprodaný
- Místo: U4, U6 (nahoře), U9, U11 (dole). Potřeba 4 ks na desku: 8 ks na 2 desky, 20 ks na 5 desek, plus 2-4 ks rezerva.
- Stav 2026-12-28:

| Zdroj | Stav | Jak ověřeno |
|---|---|---|
| JLCPCB C529351 | 0, předobjednání 0 | API, 21:47:18 |
| LCSC C529351 | 0 | API LCSC |
| **Farnell** | **4 142 ks**, asi 2,2-3,5 USD | FindChips, 21:52; stránka Farnellu se nenačetla |
| DigiKey 10326761 | 0, výrobní lhůta 52 týdnů | stránka produktu; výtahy z vyhledávače uváděly i 650 ks, ty jsou starší |
| ST eStore | Out of Stock | stránka produktu |
| EBV | 0 | FindChips |
| TME | 0, min. odběr 2 940 ks | jen výtah z vyhledávače, stránka vrací 403 |
| Avnet | 0, lhůta 113 týdnů | jen výtah z vyhledávače |
| Mouser | NEOVĚŘENO | stránka neodpověděla |

- Dopad: bez STM32 se nerozběhne žádný motor. Osazené desky by čekaly na čipy.
- Oprava: koupit čipy **před** objednáním desek (Farnell). Kontrolovat, že označení končí na **N**.
- Pokus o vyvrácení: Farnell má podle agregátoru tisíce kusů, takže problém zmizí nákupem. Proto RIZIKO, ne potvrzená chyba.
- Ověření: potvrzená objednávka nebo čipy v ruce.

### B5-02 | P2 | POTVRZENO | STM32 je stále v BOM i CPL
- Místo: `production\Dron_ESC_BOM.csv:22` a `production\Dron_ESC_CPL.csv:121` (U9), `:123` (U11), `:228` (U4), `:230` (U6).
- Co se stane: JLCPCB ohlásí "Shortfall" a nabídne náhradu, Pre-order, Global Sourcing nebo Consigned Parts ([nápověda JLCPCB](https://jlcpcb.com/help/article/common-bom-and-cpl-matching-issues-and-explanations)). Hrozí, že někdo potvrdí nabídnutou náhradu bez N (C724237 STM32G071K8U6 má 771 ks), která má jiný pin 17.
- Oprava: smazat uvedený 1 řádek BOM a 4 řádky CPL. Zůstane 38 řádků BOM a 226 dílů v obou souborech. Mazat z obou: při nesouladu se JLCPCB ptá a je nutné potvrdit "Continue".
- Ověření: počet dílů BOM = CPL = 226, U4/U6/U9/U11 v náhledu bez součástky.

### B5-03 | P2 | POTVRZENO | Plošky STM32 přijdou bez pasty
- Důkaz: JLCPCB dělá otvory v šabloně jen pro díly vybrané k osazení ([nápověda JLCPCB](https://jlcpcb.com/help/article/smt-stencil-data-prepared-for-smt-orders)). V gerberech pasta pro U4 je (9 okének pod EP), ale po vyřazení se nepoužije.
- Dopad: plošky budou holé ENIG, cín a tavidlo musí dodat uživatel. Pro ruční práci to nevadí, plošky jsou aspoň rovné.
- Volitelně: do poznámky objednávky napsat, že se má pasta nanést i na U4, U6, U9, U11 (obě strany se osazují, takže to jde). Může to stát navíc.

### B5-04 | P2 | RIZIKO | R4 bočník: jen 17 ks skladem
- C4126121, potřeba 5, předobjednat jde 15. Stejný počet jako ve v4. Záloha C2073640 (CSS2H-3920R-L200F, stejná hodnota 0,2 mOhm, 12 W, pouzdro 3920) má jen 6 ks.
- Oprava: objednat brzy, těsně před objednávkou zkontrolovat sklad.

### B5-05 | P2 | RIZIKO | Schéma nenese LCSC čísla, příští export BOM bude neúplný
- Důkaz: v `*.kicad_sch` není ani jedno pole LCSC nebo MPN. Jediný zdroj čísel je ručně udělaný `Dron_ESC_BOM.csv`.
- Co se při novém exportu stane:
  - LCSC čísla budou chybět u všech řádků a někdo je bude dohledávat podle hodnoty. Stejný typ chyby (špatné číslo ke správné hodnotě) byl ve v4 u R8, R7 a R27.
  - V hodnotě chybí napětí u C1/C2 (4.7uF), C12/C13 (47uF), C26/C44/C62/C80 (10uF), takže se dá omylem vybrat 6,3 V nebo 10 V díl.
  - C14, J2, 12 motorových plošek a 23 testovacích bodů nemají příznak "exclude from BOM", takže se v exportu objeví.
- Pro tuto objednávku bez dopadu, BOM je správně.
- Oprava: přidat pole `LCSC` a `MPN` do schématu, nebo při příštím exportu CSV nepřepisovat a jen porovnat.

### P3
- **B5-06** Datasheet u symbolu Q1-Q24 (`ESC.kicad_sch`) odkazuje na BSC028N06**LS3**, hodnota je BSC028N06NS. LS3 zůstal i v `README.md:18` a `AUDIT_TODO.md:64` (dead-time pro 132 nC; NS má 37 nC typ., 49 nC max.).
- **B5-07** C2286 (červená D4): výrobce čísluje vývod 2 = katoda, na desce je katoda pad 1. Zapojení desky je správné, jen v náhledu JLCPCB zkontrolovat katodu na straně GND. U D5 (C965804) číslování souhlasí.
- **B5-08** Prokov sítě `Net-(D13-K)` (bootstrap ESC3) je 0,22 mm od plošek 16 a 17 čipu U4. Je krytý maskou. Při pájení maskou neškrábat: zkrat by přivedl napětí bootstrapu na MCU. Po zapájení změřit pin 17 proti pad 1 diody D13.

## BOM = schéma = PCB = CPL: PASS
- 39 řádků, 230 dílů, počty sedí s Quantity, žádný duplicitní. BOM a CPL mají shodnou množinu dílů.
- CPL proti novému exportu poloh z aktuální desky: 230 dílů, 0 rozdílů v poloze, straně i natočení. Posunuté díly jsou v CPL správně.
- Schéma 288 dílů, PCB 294 (navíc jen FID1-FID6). Hodnoty a footprinty schéma = PCB, footprinty BOM = PCB, vše bez rozdílu.
- 17 DNP (16x 1 nF + D3) není v BOM ani CPL a nemá pastu. C14 a J2 v BOM nejsou, správně.
- Rozdíly textu hodnoty, bez vlivu na výrobu: B340A/SS34, BAT46W/BAT46WS, NCP718xSN330/NCP718ASN330T1G, STM32G071KBUxN/KBU6N, 1k1, 4k7, 0.2m.
- Obsah BOM se od commitu 8fa855b nezměnil (jen konce řádků).

## Katalog: PASS pro 38 řádků
- U všech 39 čísel souhlasí MPN i třída (19 Basic, 20 Extended), hodnota, tolerance, napětí, dielektrikum a pouzdro.
- Kromě STM32 sklad pokrývá 5 desek včetně ztratovosti JLCPCB. Min. odběr je 1 ks (STM32 2 ks). Malé díly mají min. osazované množství 20 ks, účtují se tedy i kusy navíc.
- Nejnižší sklady: R4 17, R3 813, U3 1 324, D1 1 709, L1 1 753, D6 2 814, U5/U7/U10/U12 6 012, Q1-Q24 12 796 (potřeba 120).

## Varianty STM32G071 v UFQFPN32
Zdroj: ST DS12232 rev. 5, obr. 6 str. 39, objednací kódy str. 139.

| Pin | N (KxUxN) | bez N (KxUx) | Na desce |
|---|---|---|---|
| 17 | PB15 | PB2 | IN_WL, **rozhodující rozdíl** |
| 26-29 | PD0-PD3 | PA15, PB3, PB4, PB5 | nezapojené |

- Pinově shodné jsou všechny KxUx**N**: číslice 6/7/3 je jen teplota, TR jen balení, 8/B velikost flash (64/128 KB). Které kombinace se opravdu prodávají, jsem neověřil. K8U6N JLCPCB nevede.
- KBU6, K8U6, KBU3 bez N přímo nahradit **nejde**.
- **Nouzové řešení bez N:** PB1 (pin 16, na všech 4 čipech nezapojený) má také TIM1_CH3N (str. 50, AF2). Plošky 16 a 17 jsou od sebe v rohu 0,18 mm, stačí je propojit cínem. AM32 pak potřebuje vlastní target: skupina `G0_G`, ale `PHASE_A_GPIO_LOW` = `LL_GPIO_PIN_1` místo 15 (`targets.h:4260`). Nezkoušeno.
- STM32G0B1KxUxN: pinout ani firmware NEOVĚŘENO.

## Piny: PASS (skriptem ze sítí, všechny 4 ESC)
| Díl | Zdroj | Výsledek |
|---|---|---|
| U4/U6/U9/U11 | DS12232 obr. 6 | 18 zapojených pinů sedí na všech čtyřech |
| U5/U7/U10/U12 FD6288Q | V1.6 str. 7 | 18 pinů sedí; LIN/HIN, LO/HO, VS a VB patří u všech kanálů ke stejné fázi |
| D7-D18, C_BS | JSCJ BAT46WS str. 1 a 3 | katoda na VB, anoda +10V_DRV; 12x kondenzátor mezi správným VB a VS |
| Q1-Q24 | **Infineon BSC028N06NS rev. 2.6, str. 1** | S 1-3, G 4, D 5-8; liché horní, sudé dolní; každé hradlo má 10R a 10k |
| U1 INA139 | SBOS181F str. 3 | 1 OUT, 2 GND, 3 VIN+, 4 VIN-, 5 V+ |
| U2 TPS54331D | SLVS839 str. 3 | sedí |
| U3 NCP718 | NCP718/D tab. 1 | 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT |
| D1, D2, D4-D6 | pads.csv | katody správně |

BSC028N06NS přímo z PDF Infineon (str. 3 a 5): 60 V, VGS +-20 V, 2,3 typ./2,8 max. mOhm při 10 V, 4,2 mOhm max. při 6 V, Vth 2,1/2,8/3,3 V, Qg 37 typ./49 max. nC, Qgd 7 nC, 137 A při TC 25 st., Tj 175 st. Buzení 10 V vyhovuje.

## Footprinty: PASS
Všechny footprinty na desce jsou shodné s knihovnou (polohy, velikosti, vrstvy); jediný rozdíl je záměrně odebraná pasta u 17 DNP.

| Díl | Deska | Výrobce |
|---|---|---|
| Q (TDSON-8) | S/G 0,85 x 0,50 na 2,900; drain 4,55 x 4,41 | Infineon str. 12: 0,925 x 0,50 na 2,863; drain 4,455 |
| L1 C2847487 | plošky od 1,25 do 4,20 mm od osy, šířka 3,5 | vývody 1,95-3,55 mm, šířka 3,0 +-0,2: celé na ploškách; doporučeno 8,0 / 3,7 / 3,4 |
| J1 C42376901 | rozteč 1,25, řada 8,75, kotvy +-6,225, mezera 1,0 | 1,25 / 8,75 / +-6,175 / 1,0 |
| C12/C13 C6120020 | C_1210 HandSolder | 3,2 x 2,5 mm, výška 2,5 +-0,3 mm |
| D7-D18 | rozteč 2,10, vnější 2,70 | doporučeno 2,15; díl 2,50-2,75 mm |
| D5 C965804 | pad 1 = K = GND | str. 7: vývod 1 = katoda (zelená značka) |
| R4 | vnější 11,0, šířka plošky 2,7, výška 5,6 (4,2 + 0,4 + 1,0) | Bourns 11,0 / 2,7 / 6,2; díl 5,20 +-0,30 se vejde |
| C14 | D 12,5, rozteč 5,0, vrták 1,2 | vývod 0,6 mm (Nichicon UHW) |
| U4... | EP 3,45, ploška 0,875 x 0,25, vnější 5,75 | ST str. 122-124: EP 3,40-3,60, vnější 5,50, rozteč 0,5 |

## C14: takový kondenzátor existuje
| MPN | Rozměr / rozteč | Impedance 100 kHz | Zvlnění | Ověřeno |
|---|---|---|---|---|
| **Nichicon UHW1V102MHD** | 12,5 x 20 / 5,0 | 17 mOhm | 2,6 A | katalog Nichicon UHW |
| **Panasonic EEUFR1V102** | 12,5 x 20 / 5 | 18 mOhm | 2,6 A | katalog JLCPCB C128518, 882 ks |
| **Rubycon 35ZLH1000MEFC12.5X20** | 12,5 x 20 / 5 | 17 mOhm (jen prodejce) | 2,48 A (jen prodejce) | rozměry z LCSC C338194, 11 220 ks |

Všechny 1000 uF, 35 V, 105 st., 10 000 h. Výška 20 mm zasahuje pod desku FC (viz `kontrola_pred_objednanim.md`).

## Ruční pájení STM32
Naměřeno na desce, mezery jsou ploška-ploška:

| | U4 (F) | U6 (F) | U9 (B) | U11 (B) |
|---|---|---|---|---|
| Nejbližší soused | **C15 0,60 mm (pin 7)** | R48 0,73 (pin 9) | C51, R72, R73 0,78 | C69 0,76 (pin 7) |
| Posunutý kondenzátor v4 -> v5 | C17 0,64 -> 0,88 | C34 0,59 -> 0,90 | C52 0,62 -> 0,87 | C70 0,61 -> 0,80 |
| GND prokovy pod EP | 1 | **6** | 1 | 2 |

- Ploška přesahuje pouzdro o 0,375 mm (doporučení ST 0,25), hrot má kam dosáhnout. Mezera mezi ploškami 0,25 mm, ploška-EP 0,275 mm. Maska je bez rozšíření, můstky 0,25 mm zůstanou.
- Posun kondenzátorů pomohl u všech čtyř čipů. Nejbližší blokování pinu 4: 1,8 mm (U4, U6, U11), 2,1 mm (U9).
- **Hrotem jde:** 32 vývodů, tenký hrot do asi 1 mm, hodně tavidla, vývod po vývodu. Širší hrot se u C15 (U4) nevejde bez dotyku.
- **Hrotem nejde:** EP. Je pod čipem, prokovy mají 0,3 mm, jsou jen 1-6 a mají být zaplněné a zakryté, takže teplo ani cín zespodu neprojde. EP je plně spojený s GND plochou, u U6 odvádí teplo nejvíc.
- Zem čipu vede i pinem 5, takže čip může běžet i s nezapájeným EP. Spolehnout se na to nedoporučuji.
- **Doporučený postup:** horký vzduch s předehřevem zespodu. Tence pocínovat EP i plošky, tavidlo, čip podle tečky pinu 1, zahřát, dorovnat, můstky odsát hrotem s knotem.
- U4 a U9 leží proti sobě (středy 3,5 mm od sebe): při pájení jednoho se ohřívá druhý. Nejdřív jednu stranu, druhou až po vychladnutí, desku držet za okraje.
- STM32 zapájet před C14 a vodiči J2. Ještě před čipy změřit 10 V a 3,3 V: vstupy FD6288 mají vnitřní odpor asi 200 kOhm k zemi (V1.6 str. 11) a hradla 10k, takže tranzistory zůstanou zavřené.
- Po zapájení změřit zkraty 3,3 V-GND a mezi sousedními piny, pak připojit SWD.

## Stav nálezů v4
| v4 | Stav | Důkaz |
|---|---|---|
| B-01 R8 | OPRAVENO | C22783 = 0603WAF1153T5E, 115 kOhm |
| B-02 R27/R51/R75/R99 | OPRAVENO | C22764 = 0603WAF1101T5E, 1,1 kOhm |
| B-03 R7 | OPRAVENO | C23231 = 0603WAF6802T5E, 68 kOhm |
| B-04 D7-D18 | OPRAVENO | C2991954, 120 935 ks, pouzdro a polarita sedí |
| B-05 STM32 | OTEVŘENO | sklad 0; řeší se ručně, viz B5-01 a B5-02 |
| B-06 C12/C13 | OPRAVENO | C6120020, 27 195 ks |
| B-07 J1 | OPRAVENO | C42376901, 59 189 ks |
| B-08 L1 | OPRAVENO | C2847487, 1 753 ks |
| B-09 osaditelnost | ČÁSTEČNĚ | 38 z 39 řádků skladem |
| B-10 D5 | OPRAVENO | C965804, polarita ověřena z výkresu |
| B-11 C8 | OPRAVENO | C96090, 0603, 1,5 nF 50 V X7R |
| B-12 Q1-Q24 | OPRAVENO | hodnota i BOM = BSC028N06NS, ověřeno z PDF; zbytky textu viz B5-06 |
| B-13 R4 sklad | OTEVŘENO | stále 17 ks |
| B-14 C14 | OPRAVENO | hodnota "1000uF 35V Low-ESR", MPN výše |
| B-15 DC bias MLCC | OTEVŘENO | výrobce C6120020 křivku v PDF neuvádí |

Úpravy v5 v mé oblasti nic nerozbily.

## NEOVĚŘENO
- Sklad STM32 přímo na stránce Farnellu, u Mouseru a RS; zda Farnell prodá soukromé osobě.
- Prodávané kombinace N variant (K8U6N, KBU7N, KBU3N) a pinout STM32G0B1 N.
- Nouzové řešení s čipem bez N (propojka 16-17 a upravený target).
- Impedance a zvlnění Rubycon a Panasonic přímo z katalogu výrobce.
- Pokles kapacity MLCC s napětím (B-15).
- Číslování pinu 1 u J1 na výkresu výrobce (výkres ho neoznačuje), natočení dílů v náhledu JLCPCB (agent C).
