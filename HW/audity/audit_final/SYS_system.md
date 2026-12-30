# SYS – sestava všech 4 desek (závěrečná kontrola, 29. 12. 2026)

## 1. Závěr
**Mezi deskami není žádná chyba, která by bránila objednávce.** Konektory, pořadí motorů, gyro, šipky, měřítka i otvory sedí. Před objednáním ESC je potřeba rozhodnout, kdo osadí STM32 (SYS-02). Návod na firmware ESC má chybu, kvůli které by motory neběžely (SYS-01), tu ale jde opravit až po objednání.

| Závažnost | Počet |
|---|---|
| P0 | 0 |
| P1 | 1 (jen firmware ESC, výrobu neblokuje) |
| P2 | 7 |
| P3 | 8 |

## 2. Nálezy

### SYS-01 | P1 | POTVRZENO čtením kódu, nepřeloženo | Návod na AM32 říká smazat `N_VARIANT`, tím se vypne komparátor fáze U
- **Místo:** `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md:88-90`.
- **Důkaz:** `N_VARIANT` v AM32 neznamená jen typ pouzdra. V `Mcu/g071/Src/peripherals.c` (main i v2.22) zapíná `MX_COMP1_Init()` a `LL_COMP_Enable(COMP1)`. V `comparator.c` (main) přepíná mezi COMP1 a COMP2. Bez něj běží všechny kroky přes COMP2.
- Deska má fázi U na PA0 a střed na PA1. To jsou vstupy COMP1 (DS12232, tab. 12), COMP2 je číst neumí.
- **Dopad:** při volné fázi U by se četl jiný pin, motor se nerozběhne nebo ztratí synchronizaci. Vypadalo by to jako vadná deska.
- **Pokus o vyvrácení:** `N_VARIANT` jinak mění jen nastavení PB3, a ten je na desce nezapojený. Přemapování PA11/PA12 na něm nezávisí. Nechat ho zapnutý tedy na K8U6 nic nerozbije.
- **Oprava:** ve skupině odvozené z `HARDWARE_GROUP_G0_G` změnit **jen** `PHASE_A_GPIO_LOW` na `LL_GPIO_PIN_1` a `N_VARIANT` **ponechat**. Hotový target použít nejde, přečtené skupiny se vstupem PA6 (G0_G, G0_H) mají dolní tranzistor fáze A na PB15.
- **Ověření:** po překladu osciloskopem IN_WL na PB1, pak jeden motor bez vrtule se zdrojem 2–3 A.

### P2

| ID | Stav | Nález a důkaz | Dopad | Oprava |
|---|---|---|---|---|
| **SYS-02** | POTVRZENO | **STM32 jsou v souborech pro osazení.** `Dron_ESC_BOM.csv` má řádek C724237 (4 ks) a CPL má U4, U6, U9, U11 (230 řádků). Zadání kontroly přitom počítá s ručním pájením. | JLCPCB je osadí a naúčtuje. Pokud si čipy koupíš i sám, zaplatíš je dvakrát. | **Doporučuji nechat je osadit** (skladem 766 ks, potřeba 20 na 5 desek) a zkontrolovat jejich rotaci v náhledu. Jinak smazat řádek z BOM a 4 řádky z CPL. |
| **SYS-03** | POTVRZENO | **Starší dokumenty odporují dnešní desce**, viz kapitola 5. Nejhorší: `HW/audit_v5/REPORT.md` říká, že čip musí končit na N, že U4/U6/U9/U11 v BOM nesmí být a že se má nahrát `AORC_PD_G071`. `HW/PLAN_OPRAV.md:16` radí koupit joystick COM-09032. | Nákup špatného joysticku, zbytečné shánění čipu s 0 ks, firmware bez dolní fáze W. | Řídit se kapitolou 5 a 6. |
| **SYS-04** | RIZIKO | **Kabel J1 se musí překřížit.** ESC J1 je nahoře a pin 1 má vpravo (x 180,0), FC J1 je dole a pin 1 má vlevo (x 183,5 v souřadnicích ESC). Rovný plochý kabel tak spojí 1–8. Žádný BOM neobsahuje protikus ani kabel pro J1 a J2. | Otočený kabel pustí až 16,8 V na PB11 procesoru FC a zničí ho. U J2 pustí 5 V na SCL kompasu. | Kabely 1:1, dokoupit GHR-08V-S a GHR-06V-S s kontakty nebo hotové vodiče. Propípat 1–1 až 8–8 a 1–1 až 6–6 **před** připojením. |
| **SYS-05** | POTVRZENO geometricky | **C14 nastojato brání USB kabelu.** C14 zabírá x 200,9–213,4 a y 50,1–62,6. Zástrčka USB (šířka asi 12,4 mm) potřebuje y 58,5–70,9. Pod FC už C14 nezasahuje, mezera k výřezu je 0,25 mm. **Naležato směrem dozadu** leží zase přes plošky J2 (překryv 3,2 mm na každé straně). | Složený dron nejde připojit k USB, nebo C14 tlačí na vodiče baterie. | Vodiče baterie zapájet zespodu a C14 položit nahoru s izolací, nebo ho připojit krátkými vodiči vedle. Vyzkoušet na výtisku 1:1. |
| **SYS-06** | POTVRZENO výpočtem | **Mezera mezi FC a ESC aspoň 12 mm, lépe 15 mm.** BZ1 má 9,5 mm a pod ním je na ESC kondenzátor 1206 C58 (C56 na okraji, výška asi 1,8 mm), celkem 11,3 mm. | S kratšími sloupky bzučák tlačí na kondenzátory ESC. | Koupit sloupky M3 15 mm. SWD (J3) míří dolů, FC naprogramovat před složením. |
| **SYS-07** | RIZIKO, výpočet | **Kompas daleko od vodičů baterie.** Pole dvojice vodičů 12 mm od sebe při 100 A: 24 µT v 10 cm, 6 µT ve 20 cm. Vodorovná složka pole Země je asi 20 µT. | V 10 cm je směr nepoužitelný, ve 20 cm chyba asi 17° při 100 A a 5° při 30 A. | GPS na stožárek aspoň 20 cm od J2, vodiče baterie zkroutit, šrouby z nylonu nebo mosazi. |
| **SYS-08** | POTVRZENO | **Rádiové spojení zatím nemá firmware.** FC umí SX1280 jen jako přijímač ExpressLRS, ovladač s G431 firmware nemá a protokol není rozhodnutý (`SW/README.md:50-60`). Hardware je na obou stranách stejný (E28, SPI, BUSY, DIO1, NRESET). | S hotovými deskami se dron nedá ovládat, dokud nevznikne firmware. | Desky neměnit. Záloha: koupený přijímač CRSF na plošky TX2/RX2/5V/GND na FC. |

### P3

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| SYS-09 | POTVRZENO | Náhradní LDO `AP2112K` je pořád v `HW/soucastky.md:14` a v BOM GPS i FC. Audit GPS (GA-01) ho pro SAM-M10Q nedoporučil kvůli rychlému náběhu. | Na GPS jen RT9080-33GJ5. |
| SYS-10 | POTVRZENO | `config.h` má GPS i telemetrii ESC přiřazené k UARTům, funkce ale nezapíná (`DEFAULT_FEATURES` = 0). Chybí i `MAG_ALIGN`. | V CLI `feature GPS`, `feature ESC_SENSOR`, `set align_mag = CW90FLIP`, `save`. |
| SYS-11 | RIZIKO | `+BATT` do FC (J1.1) nemá pojistku, vodič visí přímo na baterii. | Pojistka 1–1,5 A do vodiče 1. |
| SYS-12 | POTVRZENO | FC jde našroubovat i otočený o 180°, otvory 56 × 42 mm jsou souměrné. | Šipky FWD na FC i ESC musí mířit stejně, konektory J1 u stejné hrany. |
| SYS-13 | POTVRZENO | Potisk M1/M2/M3/M4 na ESC = motory 2/1/4/3 v Betaflightu. | Tabulka je v `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md`, kap. 1.2. |
| SYS-14 | POTVRZENO | Měření proudu je pomalé: 100 kΩ a dvakrát 100 nF dává časovou konstantu asi 20 ms. | Pro spotřebu stačí, na rychlou ochranu nespoléhat. |
| SYS-15 | RIZIKO | FC a ESC spojuje jediná zem, vodič J1.2 (otvory jsou bez mědi, smyčka přes šrouby tedy nevzniká). Uzemněný zdroj a uzemněný počítač na USB smyčku udělají. | Na stole notebook na baterii nebo izolovaný zdroj. |
| SYS-16 | POTVRZENO | Složky `audit_v1` jsou v pracovní kopii smazané, i s postupy osazení, na které odkazuje `HW/PLAN_OPRAV.md`. | Před pájením obnovit z gitu (commit 0505c3c). |

## 3. Kontroly PASS

**ESC J1 ↔ FC J1** (oba SM08B-GHS-TB, 8 pinů, 1,25 mm)

| Pin | ESC | FC | Výsledek |
|---|---|---|---|
| 1 | +BATT | +BATT | PASS |
| 2 | GND | GND | PASS |
| 3 | /DSH2 → U6 PA6 | /DSH1 ← PC6 | PASS, záměrné prohození |
| 4 | /DSH1 → U4 PA6 | /DSH2 ← PC7 | PASS, záměrné prohození |
| 5 | /DSH3 → U9 PA6 | /DSH3 ← PC8 | PASS |
| 6 | /DSH4 → U11 PA6 | /DSH4 ← PC9 | PASS |
| 7 | /CURR_SENSE | /CURR_SENSE → R18 → PA0 | PASS |
| 8 | /ESC_TLM_ALL | /ESC_TLM_ALL → PB11 | PASS |

**FC J2 ↔ GPS J1** (oba SM06B-GHS-TB, 6 pinů): 1 +5V, 2 GND, 3 PA9 → RXD, 4 TXD → PA10, 5 SDA, 6 SCL. PASS, vysílač jde vždy na přijímač.

**Motory při FWD doleva**

| Betaflight | Pozice | `config.h` | J1 | ESC | Plošky |
|---|---|---|---|---|---|
| 1 | vzadu vpravo | PC6 | 3 | U6 / ESC2 | M2 (186–196; 35) |
| 2 | vpředu vpravo | PC7 | 4 | U4 / ESC1 | M1 (155–165; 35) |
| 3 | vzadu vlevo | PC9 | 6 | U11 / ESC4 | M4 (186–196; 77,6) |
| 4 | vpředu vlevo | PC8 | 5 | U9 / ESC3 | M3 (155–165; 77,6) |

- **Šipky:** ESC, FC i GPS míří doleva. Baterie, USB i konektor GPS jsou vzadu. PASS.
- **Gyro:** U5 nahoře, rotace 0°, `CW180_DEG` odpovídá letu doleva (osy převzaté z auditu v5). PASS.
- **Kompas:** U2 a J1 na GPS se nepohnuly, otočila se jen šipka. Pro konektor dozadu platí `CW90FLIP` (osy převzaté z auditu GPS v1). PASS.
- **Otvory:** H1–H4 FC a ESC se po posunu (+6,1; −10,7) kryjí přesně, 4× 3,2 mm bez mědi, 56 × 42 mm. PASS.
- **Proud:** 0,20 mΩ × 1 mA/V × 100 kΩ = 20 mV/A. 120 A = 2,4 V, rozsah 165 A. Betaflight počítá v mV na 10 A, tedy 200. PASS.
- **Napětí:** 56k/10k = ×6,6, 16,8 V = 2,55 V, `vbat_scale` 66. PASS.
- **Makra ve firmwaru FC:** BUSY, RESET, `I2C1_CLOCKSPEED 400` a DShot burst odpovídají názvům ve zdrojácích. PASS.
- **Pin 1 konektoru J1:** odhad odběru FC je pod 0,2 A z baterie, kontakt GH má 1 A. PASS.
- **Rušení do kabelu J1:** CURR_SENSE má 100 nF na obou koncích, DShot budí procesor přímo. PASS odhadem.
- **Procesor ESC:** pin 16 je PB1 u verze s N i bez N (DS12232, obr. 6), na desku sedí obě. Flash 64 kB stačí, vzorový target `AORC_PD_G071` je také pro 64 kB. PASS.
- **BOM proti desce:** ESC 230 dílů (chybí jen C14, J2 a 17 neosazovaných), FC 87/87, GPS 17/17, ovladač 77/77. PASS.
- **Sklad JLCPCB 29. 12.:** C724237 766 ks, C148250 12 257 ks, C328453 21 900 ks, bočník C4126121 jen 17 ks (na 5 desek stačí).

## 4. Rušení v sestavě
- Mezi výkonovou částí ESC a gyrem je vzduchová mezera a zemní vrstva In1 desky FC. Magnetické pole MEMS gyru nevadí, hlavní riziko jsou vibrace. Uložit FC na gumové průchodky.
- Kabel J1 vede na FC nad ploškami motoru M2 a kabel GPS nad ploškami M4. Vodiče motorů vést od nich pryč, kabel GPS co nejkratší cestou ke stožárku.
- Rádio FC a ovladače pracují ve stejném pásmu a nejde o dvě nezávislé linky, navzájem se neruší. Anténu dát aspoň 10 cm od GPS a mimo karbon.

## 5. Co v dokumentech už neplatí

| Místo | Píše | Platí |
|---|---|---|
| `HW/audit_v5/REPORT.md` (kap. 1, 3, 6, 8) | čip musí mít N, U4/U6/U9/U11 vyřadit, nahrát `AORC_PD_G071` | K8U6 bez N, soubory mají 230 dílů, vlastní target |
| `HW/AUDIT_TODO.md:28, 63, 64` | sehnat KBU6N C529351, čistá skupina G0_G, BSC028N06LS3 | C724237, G0_G s PB1, BSC028N06NS |
| `HW/AUDIT_TODO.md`, kap. 2–4 | úkoly FC, GPS a ovladače otevřené | většina hotová, viz commity z 29. 12. |
| `HW/kontrola_pred_objednanim.md:19, 25-37` | ESC zatím ne, chybí diody, prokovy a výroba | vše doplněné |
| `HW/PLAN_OPRAV.md:16` | koupit COM-09032, deska se nemění | deska má footprint **FJ08K-S** |
| `HW/PLAN_OPRAV.md`, krok 2 | nic neopraveno | opraveno |
| BOM ovladače, řádek U7, U8 | COM-09032 (FJ08K-S), starý footprint | koupit **FJ08K-S** (odkaz v BOM vede správně na něj) |
| `HW/problemy_HW_vs_dokumentace.md:19, 49, 65, 97-99` | 34 nebo 25 mV/A, při jiném bočníku měnit R4 | 20 mV/A; **R4 je bočník, neměnit**, odpor 100k je R5 |
| `SW/README.md:10, 65-66` | KBU6N, vychází z `AORC_PD_G071` | K8U6, PB1, `N_VARIANT` ponechat |
| `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md:88-90` | smazat `N_VARIANT` | ponechat (SYS-01) |
| `README.md:18` | ESC připraveno k routování, KBU6N, LS3 | hotové, K8U6, NS |

## 6. Co objednat

| Deska | Gerbery (`HW/<deska>/production/`) | Osazení | Volby |
|---|---|---|---|
| ESC | `Dron_ESC_JLCPCB.zip` | `Dron_ESC_BOM.csv` + `Dron_ESC_CPL.csv` | 6 vrstev, 1,6 mm, vnější i **vnitřní měď 1 oz**, ENIG, zelená, **prokovy Epoxy Filled & Capped**, Standard PCBA obě strany, okraje a fiducialy od JLCPCB, *Confirm Production File*, *Confirm Parts Placement* |
| FC | `Dron_JLCPCB.zip` | ne | 4 vrstvy, 1,6 mm, 1 oz, ENIG, zelená, šablona horní strany (spodní jen s barometrem) |
| GPS | `Dron_GPS_JLCPCB.zip` | ne | 4 vrstvy, 1,6 mm, 1 oz, ENIG, zelená, šablona na obě strany |
| Ovladač | `Dron_Controler_JLCPCB.zip` | ne | 4 vrstvy, 1,6 mm, 1 oz, ENIG, zelená, šablona spodní strany |

- U všech desek nechat zapnutý elektrický test. BOM z FC, GPS a ovladače jsou nákupní seznamy, do JLCPCB se nenahrávají.
- V náhledu zkontrolovat rozměry: ESC 103,1 × 50,0 mm, FC 65,1 × 50,1 mm, GPS 40,1 × 40,1 mm, ovladač 131,1 × 66,1 mm.
- Rotace ESC projít podle `HW/audit_v5/C_rotace_checklist.csv`. Řádky U4, U6, U9 a U11 v něm říkají „nesmí tam být", to při osazení od JLCPCB neplatí. Pin 1: U4 vlevo nahoře, U6 vlevo dole (shora), U9 vpravo dole, U11 vlevo dole (zespodu).
- Ovladač objednat, až bude FJ08K-S v ruce a sedne na výtisk 1:1.
- Mimo BOM dokoupit: C14 (1000 µF 35 V low-ESR), protikusy a vodiče JST-GH, sloupky M3 15 mm, anténu s IPEX pro FC, pojistku.

## 7. Neověřeno
- Překlad firmwaru FC i AM32 (na PC chybí překladač) a běh na hardwaru.
- Kód AM32 je čtený přes web po částech, hotový target pro tuto desku neexistuje.
- Skutečné rozměry C14, bzučáku, USB zástrčky a výšky pájených vodičů. Výšky 1206 a zástrčky jsou typické hodnoty.
- Rušení GPS a rádia, skutečné pole u kompasu, chování ESC při vytržení kabelu za letu.
- Náhled a cena v systému JLCPCB, nic se nenahrávalo.
