# Agent D – hardware proti firmwaru a dokumentaci (audit v5)

Zdroje: `data\pads.csv`, `data\vias.csv`, `data\reexport\netlist.net` (deska sha256 944dba62…), `HW\Dron\Dron.kicad_pcb` (kopie shodná bajt po bajtu), zdrojáky `SW\Betaflight`, AM32 v2.22 a AM32-bootloader v20.0.0 z GitHubu, datasheety v repu. Nic se nepřekládalo (chybí `make` i ARM GCC) a na hardwaru nic neběželo.

## Závěr
- **Deska: v mém rozsahu nic nebrání objednání.** Piny všech čtyř MCU sedí a přetrasování nic neprohodilo.
- **Pořadí motorů, gyro i `ibata_scale` jsou nově správně.**
- **Firmware FC má jednu P1:** kolizi DMA. S výchozím nastavením se neinicializuje žádný motor. Je to starší chyba, v4 ji přehlédl. Oprava je v `config.h`, desky se netýká.

## Nálezy

### D5-01 | P1 | POTVRZENO čtením kódu | Kolize DMA: DShot se ve výchozím stavu nespustí (neblokuje výrobu)
- **Místo:** `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h:134-138`, `TIMER_PIN_MAP(…, 2, 0)` u všech motorů.
- **Důkaz:**
  - `platform\STM32\dma_reqmap_mcu.c`: TIM8 CH1, CH2 i CH3 mají na volbě 0 stejný stream DMA2 S2. Jen CH4 (PC9) má S7.
  - `pwm_output_dshot.c`: druhý motor (PC7) stream nedostane a funkce vrátí `false`. `dshot_dpwm.c` pak nastaví `dshotMotorCount = 0` a `motor.c` přejde na prázdný ovladač.
  - Výchozí hodnoty v `pg\motor.c`: DShot600, burst OFF, telemetrie OFF. Bitbang AUTO se na F4 zapne jen s obousměrným DShotem (`dshot_bitbang_shared.c:73-74`).
  - Oficiální konfigurace se stejnými piny (HGLRCF405V2, RADIOLINKF405, SIMPLIFLYF405) mají PC6/PC7/PC8 = volba **1**, PC9 = 0.
- **Dopad:** netočí se žádný motor. Nefunguje ani ESC passthrough, protože `esc4wayInit` hledá jen povolené motory. Passthrough je přitom potřeba pro první nastavení AM32 (D5-02).
- **Pokus o vyvrácení:** po `set dshot_bidir = ON` se použije bitbang, který tuto mapu nepotřebuje, a kolize zmizí. Výchozí stav po nahrání ale nefunguje. Chyba byla i před ce8b615, přehození pinů ji nezpůsobilo.
- **Oprava:**
```
#define DEFAULT_DSHOT_BURST DSHOT_DMAR_ON
TIMER_PIN_MAP( 0, MOTOR1_PIN, 2, 1)   // PC6 CH1
TIMER_PIN_MAP( 1, MOTOR2_PIN, 2, 1)   // PC7 CH2
TIMER_PIN_MAP( 2, MOTOR3_PIN, 2, 0)   // PC9 CH4 (jina volba neni)
TIMER_PIN_MAP( 3, MOTOR4_PIN, 2, 1)   // PC8 CH3
```
  S burstem jedou motory přes DMA2 S1, ADC přes S0 a SPI1 přes S2/S3, tedy bez kolize. Bez překladu stačí v CLI `set dshot_burst = ON` a `save`.
- **Ověření:** `dma show`, `resource show all`, záložka Motors bez vrtulí.

### D5-02 | P2 | POTVRZENO | Po nahrání přes SWD bude ESC vypadat mrtvě
- **Důkaz:** bootloader skočí do aplikace, jen když je první bajt EEPROM (0x0800F800) roven 0x01 (`bl_main.c`, `CHECK_EEPROM_BEFORE_JUMP 1`). Stažené `AM32_AORC_PD_G071_2.22.hex` ani bootloader tuto adresu neobsahují, zůstane tam 0xFF.
- **Dopad:** žádné pípnutí ani reakce na DShot. Snadno se to zamění za vadně zapájený QFN.
- **Oprava:** po SWD připojit FC, v AM32 konfigurátoru přes passthrough odeslat a uložit výchozí nastavení ([návod](https://oscarliang.com/flash-am32-blheli32-esc/)). Doplnit do `SW\README.md:64-67`. Nejdřív opravit D5-01.

### D5-03 | P2 | POTVRZENO | Šipka FWD na FC pořád míří jinam než konfigurace
- **Důkaz:** FC má šipku (164,8; 46,7) → (164,8; 43,3), tedy nahoru. ESC (134,2; 50,8) → (129,2; 50,8), doleva. `config.h` počítá s letem doleva.
- `kontrola_pred_objednanim.md:85` chce šipku na FC otočit, ale `:16` říká „FC se může objednat“ a v `AUDIT_TODO.md` (kapitola 2) ten úkol není.
- **Dopad:** kdo namontuje FC podle jeho šipky, má gyro i pořadí motorů o 90° vedle a dron se převrátí.
- **Oprava:** otočit šipku před objednáním FC a přidat úkol do `AUDIT_TODO.md`. Pokud už je FC vyrobený, přelepit ji.

### D5-04 | P2 | RIZIKO | Napájení 3,3 V do TP4 je mimo mezní hodnoty LDO
- **Důkaz:** NCP718, tabulka 2: VOUT max. VIN + 0,3 V. Při napájení jen z TP4 je VIN (`+10V_DRV`) bez napětí. FD6288 má navíc vstupy povolené do VCC + 0,3 V (str. 10).
- **Dopad:** SWD tak nejspíš půjde, ale proud poteče zpětně přes U3 do `+10V_DRV` (přes 130 µF) a může U3 poškodit.
- **Oprava:** programovat z J2, zdroj 12 V s limitem 0,2 A. Baterie není potřeba. TP4 používat jen k měření a jako VTref pro ST-Link.
- Při 10 V na TP6 počítat s tím, že přes L1 a U2 se zpětně nabije i `+BATT` včetně J1.1 (odvozeno ze zapojení, neměřeno). Kabel k FC musí být odpojený.

### D5-05 | P2 | POTVRZENO | M1–M4 na potisku ESC nejsou čísla motorů v Betaflightu
| Potisk ESC | MCU | Poloha při letu doleva | Motor v Betaflightu | Pin FC |
|---|---|---|---|---|
| M1 | U4 | vpředu vpravo | **2** | PC7 |
| M2 | U6 | vzadu vpravo | **1** | PC6 |
| M3 | U9 | vpředu vlevo | **4** | PC8 |
| M4 | U11 | vzadu vlevo | **3** | PC9 |

- **Dopad:** záměna při testu motorů nebo nastavování AM32 (ESC č. 1 v konfigurátoru = potisk M2).
- **Oprava:** tabulku dát do `HORNET_KM.md`. Potisk měnit není nutné.

### D5-06 | P3 | POTVRZENO | Většina testpointů nemá na desce popisek
Číslo je vidět jen u TP1, 2, 3, 4, 5, 6, 7, 12, 15, 16, 18, 22. Chybí u TP8, 9, 10, 11, 13, 14, 17, 19, 20, 21, 23. Hledat podle souřadnic v kapitole Oživení.

### D5-07 | P3 | POTVRZENO | Telemetrie ESC je ve FC vypnutá
`DEFAULT_FEATURES` je 0, takže je nutné zapnout `feature ESC_SENSOR`. UART a rychlost 115200 Bd sedí.

## Stav nálezů v4

| v4 | Stav | Důkaz |
|---|---|---|
| D-01 pořadí motorů | **OPRAVENO** | `config.h:129-132`, vlastní odvození níže. Tabulka „správně PC9/PC6/PC8/PC7“ ve v4 platila pro FWD nahoru, **už ji nepoužívat** |
| D-02 `ibata_scale` | **ČÁSTEČNĚ** | firmware 200 (`config.h:148`), README i HORNET_KM opravené. Zbývá `problemy_HW_vs_dokumentace.md:19, 49, 65, 97-99` |
| D-03 testpointy | **OPRAVENO** | `kontrola_pred_objednanim.md:86`: všech 12 SWD/NRST bodů i TP6, TP3 a TP9 sedí s `pads.csv` |
| D-04 šipka FWD | **ČÁSTEČNĚ** | směr rozhodnutý, ESC a `config.h` sedí, šipka na FC ne (D5-03) |
| D-05 kabel J1 | **OTEVŘENO** (postup) | varování je v `kontrola…:82` a `AUDIT_TODO.md:69`, propípat se musí až hotový kabel |

## 1. Piny MCU: PASS
- 33 pinů × 4 MCU, 0 neshod s `HARDWARE_GROUP_G0_G` (`D_piny_mcu.csv`). HIN/LIN ověřené až na piny FD6288Q.
- Přetrasování: mezi v4 a v5 se nezměnila síť žádného padu na desce. Všech 825 pinů netlistu sedí s deskou, nezapojených spojů je 0.
- Skupina G0_G je v AM32 v2.22 i v `main` stejná.

## 2. Orientace a motory: PASS
- **Motory:** let doleva znamená, že KiCad „nahoře“ je pravá strana dronu.
  - ESC2 = vzadu vpravo → DSH2 → J1.3 → PC6 = **M1**
  - ESC1 = vpředu vpravo → DSH1 → J1.4 → PC7 = **M2**
  - ESC4 = vzadu vlevo → DSH4 → J1.6 → PC9 = **M3**
  - ESC3 = vpředu vlevo → DSH3 → J1.5 → PC8 = **M4**
- **Gyro CW180: potvrzeno.** ICM-42688-P (obr. 16, str. 54): při pinu 1 vlevo nahoře je +X doprava a +Y nahoru. U5 je na F.Cu s rotací 0°, takže +X míří dozadu a +Y doprava. Betaflight má X dopředu a Y doleva, obě osy se obrací.
- **Magnetometr a barometr:** v configu align nemají. Barometr ho nepotřebuje. `align_mag` se nastaví podle montáže GPS desky.
- **Montáž jde:** otvory jsou na obou deskách 56 × 42 mm. Obě desky F.Cu nahoru a bez vzájemného otočení, konektory J1 jsou pak u stejné hrany (pravý bok dronu), posunuté o 12,2 mm. FC otočený o 180° by také pasoval, ale gyro by muselo být CW0.
- **Kabel:** pořadí pinů je na deskách zrcadlové, vodiče 1–1 až 8–8 se proto musí překřížit.
- **Časovače:** index 2 je u PC6–PC9 opravdu TIM8. Mapa používá `MOTORx_PIN`, takže se přehodila s piny. Bitbang používá jen port C a jeden stream (DMA2 S2), pořadí pinů mu nevadí.

## 3. Měření a telemetrie: PASS
| Věc | Výsledek |
|---|---|
| Proud | 0,2 mΩ × 1 mA/V × 100 kΩ = 20 mV/A → 200 (jednotka mV/10 A, `current.c`). 120 A = 2,4 V, rozsah 165 A |
| Napětí FC | 56k/10k → ×6,6 → 66; 16,8 V = 2,55 V |
| Napětí ESC | 33k/3,3k → ×11 → 110, což je i výchozí hodnota AM32; 16,8 V = 1,53 V |
| Telemetrie | PB6 open-drain, R1 4k7 na 3V3, PB11 = USART3 RX, 115200 Bd |
| Obousměrný DShot | PA6 vede přímo na J1, bez sériového odporu a filtru. Zapojení ho umožňuje, neměřeno |

## 4. Dokumentace

**Nebezpečné rady (zničení HW):** v aktuálních dokumentech jsem žádnou nenašel. TP9 je opravený a má výstrahu.

**Zavádějící, opravit:**
| Místo | Problém |
|---|---|
| `kontrola_pred_objednanim.md:19, 25-36` | pořád „ESC zatím ne“, chybí diody, prokovy a výroba. Vše je hotové a odporuje to `AUDIT_TODO.md` |
| `kontrola_pred_objednanim.md:16` proti `:85` | FC „může se objednat“, ale má se otočit šipka (D5-03) |
| `problemy_HW_vs_dokumentace.md:97-99` | bočník „R3 0,25 mΩ“, „R4 = 100k“, 250 a rada změnit R4 na 120k. **R4 je dnes hlavní bočník**, zátěžový odpor je R5 a zůstává 100k |
| `problemy_HW_vs_dokumentace.md:19, 49, 65` | 0,5 mΩ, 68k, 34 mV/A, 340 |
| `AUDIT_TODO.md:63` proti `SW\README.md:10, 66` | vzor targetu BLITZ_N (`DEAD_TIME` 40) proti AORC_PD (60). Použít AORC_PD |
| `AUDIT_TODO.md:28`, BOM a CPL | nikde není, že U4, U6, U9 a U11 se pájí ručně. V BOM i CPL jsou |

**Kosmetika:** BSC028N06LS3 v `AUDIT_TODO.md:64`, `kontrola…:46`, `README.md:18`, `HW\3d\index.html:428`, v odkazu na datasheet v `ESC.kicad_sch` a v názvu PDF; `README.md:18, 36` „připraveno k routování“ a „WIP“; `SW\README.md:83` hotový úkol; `build_pcb.py:320` 0,25m.

**Tvrzení v `AUDIT_TODO.md`:**
| Tvrzení | Skutečnost |
|---|---|
| 915 prokovů, 60× GND u vstupu | sedí (60 ks s vrtákem 0,4 mm, všechny GND) |
| 21 prokovů na motorový pad | sedí u všech 12 |
| 6× Q3/Q7/Q9/Q15/Q21, 4× Q19, 4× U3.2 | sedí |
| 14/17 prokovů kolem R4 | záleží na okruhu: do 1,5 mm od padu 14/18, do 4 mm 42/44 |
| `+BATT` na In3 733,7 mm² | teď 742,08 mm² |
| DRC = 0 | platí jen s ignorovanými pravidly. S pravidly v4 je 63 varování (46× cesta mimo střed prokovu, 17× odlišný footprint) a 1 neshoda se schématem. Chyb je 0, nic z toho nevadí |
| ERC = 0 | 0 chyb, 1 varování `lib_symbol_mismatch` |

## 5. Oživení s ručně pájenými STM32

**Soubory:** `AM32_G071_BOOTLOADER_PA6_64K_V20.hex` (0x08000000) a `AM32_AORC_PD_G071_2.22.hex` (0x08001000). Oba jsou v releasech a adresy jsem ověřil z obsahu. Varianty PA2, PB4 a bez „64K“ nesedí.

**Testpointy (x; y v KiCadu):**
| | SWDIO | SWCLK | NRST | DShot | Strana |
|---|---|---|---|---|---|
| ESC1 U4 | TP10 (160,8; 51,0) | TP11 (158,6; 51,0) | TP8 (150,6; 56,5) | TP9 (175,9; 39,2) | F |
| ESC2 U6 | TP14 (170,3; 61,2) | TP15 (170,1; 63,5) | TP12 (176,6; 71,6) | TP13 (178,0; 39,2) | F |
| ESC3 U9 | TP18 (159,7; 61,2) | TP19 (157,8; 62,2) | TP16 (148,2; 59,1) | TP17 (173,9; 39,2), F | B |
| ESC4 U11 | TP22 (179,1; 66,3) | TP23 (180,6; 67,7) | TP20 (175,5; 79,1) | TP21 (171,5; 39,7), F | B |

GND: TP7 (F), TP2 (B). 3V3: TP4 (B). 10 V: TP6 (F), TP3 (B).

**A. Bez napájení, FC odpojený**
1. Zkraty proti GND: J2+, TP6, TP4 a všech 12 motorových plošek. Sousední piny QFN mezi sebou.
2. Diodový test: červená na GND, černá na bod. Čekej zhruba 0,5–0,7 V. Rozhoduje hlavně porovnání všech čtyř kanálů.

| Pin | Kde měřit (ESC1 / 2 / 3 / 4) | Co znamená OL nebo výrazně víc |
|---|---|---|
| 13 PA6 | TP9 / 13 / 17 / 21 | vadný spoj, na síti je jen MCU |
| 24, 25 | TP SWDIO, SWCLK | totéž |
| 6 NRST | TP8 / 12 / 16 / 20 | totéž |
| 7 PA0 | R29 / R53 / R77 / R101, pad 1 | vadný spoj; samotný odpor (asi 3,2 kΩ) ukáže přes 2 V |
| 9 PA2 | R31 / R55 / R79 / R103, pad 1 | totéž |
| 31 PB7 | R33 / R57 / R81 / R105, pad 1 | totéž |
| 12 PA5 | R35 / R59 / R83 / R107, pad 1 | totéž |
| 8+10 | R27 / R51 / R75 / R99, pad 1 | jen když jsou vadné oba. Každý pin zkontrolovat lupou |
| 14, 15, 17, 18, 22, 23 | FD6288Q piny 3, 2, 1, 24, 23, 22 | neprůkazné, paralelně je vstup budiče. Ověřit v kroku B4 |
| 30 PB6 | TP1 | neprůkazné, síť sdílí 4 MCU. Ověřit v B4 |
| 4, 5, EP | – | ověří až SWD |

**B. Zdroj 12 V, limit 0,2 A na J2; bez motorů, bez FC, C14 osazený**
1. TP6 = 10 V, TP4 = 3,3 V. Když zdroj po nabití C14 zůstane v limitu, vypnout.
2. ST-Link: SWDIO, SWCLK, GND, NRST, VTref na TP4. Připojit „under reset“. Připojení ověří VDD, VSS a SWD.
3. Nahrát bootloader a pak firmware do každého MCU. **Option bytes neměnit.**
4. Přes debugger přepínat po jednom piny HIN/LIN a měřit na FD6288Q. PB6 stáhnout k nule a měřit TP1. Nikdy nedávat HIN a LIN stejné fáze do 1 současně.

**C. Další kroky**
1. Propípat kabel J1 (1–1 až 8–8), připojit FC s opraveným D5-01.
2. AM32 konfigurátor: uložit výchozí nastavení (D5-02), vypnout 30ms telemetrii a proudový limit (PA4 je nezapojený).
3. Osciloskopem ověřit gate a mrtvou dobu.
4. Jeden motor bez vrtule s proudovým limitem, pak ostatní podle tabulky D5-05.
5. Teprve potom baterie, poprvé přes smoke stopper.

## 6. Bezpečnost a boot: nic nebrání prvnímu zapnutí
- PA14-BOOT0 je na desce jen na SWCLK testpointu a má vnitřní pull-down po resetu (DS12232, pozn. 6), takže pin sám bootloader v ROM nevyvolá.
- Z výroby má být `nBOOT_SEL = 1`, tedy BOOT0 pin ignorovaný ([fórum ST](https://community.st.com/t5/stm32-mcus-products/default-values-of-stm32g071-option-bytes/td-p/52010); v RM0444 neověřeno).
- Prázdný čip nabíhá do bootloaderu v ROM (DS12232, kap. 3.5). Proto FC připojovat až po naprogramování.
- AM32 v prověřených souborech option bytes nemění.
- Po resetu může být na PA8 a PB15 pull-down z UCPD (pozn. 4). Drží vstupy budiče v nule, což je bezpečné.

## NEOVĚŘENO
- Překlad `config.h` a oprava D5-01: chybí překladač. README uvádí „build ověřený“, ale to bylo před poslední změnou.
- Běh AM32, skutečná mrtvá doba a obousměrný DShot: potřebují hotovou desku.
- Výchozí `nBOOT_SEL` v oficiálním RM0444: vím to jen z fóra.
- Hodnoty diodového testu jsou odhad z principu, ne z měření.
- Gerbery FC jsem nekontroloval, šipka je ověřená jen v `Dron.kicad_pcb`.
