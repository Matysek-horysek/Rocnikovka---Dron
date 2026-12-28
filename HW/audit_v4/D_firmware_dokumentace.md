# Agent D – HW proti firmwaru a dokumentaci (audit v4)

Zdroje: `data\pads.csv` a `data\reexport\netlist.net` (deska sha256 b23e67e3…), AM32 `main` c2e7fd7 (11. 12. 2026) a tag `v2.22`, AM32-bootloader `master`, datasheety v `HW\Dron_ESC\datasheets`, kopie `HW\Dron\Dron.kicad_pcb`, lokální `SW\Betaflight`. Nic se nestavělo ani nenahrávalo; na hardwaru nic neběželo.

## Závěr
**Zapojení všech čtyř MCU je s AM32 použitelné beze změny HW.** Odpovídá skupině `HARDWARE_GROUP_G0_G`. Existují pro ni hotové targety, nejbližší je `AORC_PD_G071`. V mém rozsahu není nic, co by bránilo objednání desky. Jediná P1 je v konfiguraci Betaflightu a jde opravit i po výrobě. Před objednáním má smysl rozhodnout jen šipku FWD (D-04), protože je v potisku.

## Nálezy

### D-01 | P1 | POTVRZENO | Pořadí motorů v Betaflightu neodpovídá desce (neblokuje výrobu)
- **Místo:** `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h`, `MOTOR1_PIN`–`MOTOR4_PIN` (PC6, PC7, PC8, PC9) a komentář „DSH1..DSH4 -> ESC1..ESC4“; `HW\AUDIT_TODO.md:72`; `HW\kontrola_pred_objednanim.md:82`.
- **Důkaz:** FC J1.3 = `/DSH1` (PC6), J1.4 = `/DSH2` (PC7). ESC J1.3 = `/DSH2` → U6 → ESC2, J1.4 = `/DSH1` → U4 → ESC1. S kabelem 1:1 tedy PC6 → ESC2, PC7 → ESC1, PC8 → ESC3, PC9 → ESC4. Plošky na desce (pohled shora): ESC1 vlevo nahoře (155; 35), ESC2 vpravo nahoře (186; 35), ESC3 vlevo dole (155; 77,6), ESC4 vpravo dole (186; 77,6).
- Betaflight Quad X vyžaduje, aby motory 1 a 4 byly na úhlopříčce. V `config.h` vychází motor 1 = ESC2 a motor 4 = ESC4, což je stejná strana desky. **Konfigurace je proto špatně při jakémkoli natočení desky.**
- Dokumenty si odporují:

| Zdroj | M1 | M2 | M3 | M4 | Platí pro FWD podle FC? |
|---|---|---|---|---|---|
| `config.h` | PC6 | PC7 | PC8 | PC9 | ne |
| `AUDIT_TODO.md:72` (i v3) | PC7 | PC6 | PC8 | PC9 | ne |
| `kontrola_pred_objednanim.md:82` | – | PC6 | – | PC7 | ano, ale v repu to není |
| **správně** | **PC9** | **PC6** | **PC8** | **PC7** | ano |

- **Dopad:** dron se při vzletu převrátí.
- **Pokus o vyvrácení:** samotné prohození DSH1/DSH2 je záměr a s posledním řádkem tabulky funguje. Chyba je jen v konfiguraci. Platilo by to jinak, kdyby se motory zapojily křížem na jiná ramena nebo se ESC otočila.
- **Oprava:** v `config.h` M1 = PC9, M2 = PC6, M3 = PC8, M4 = PC7 (nebo CLI `resource MOTOR 1 C09`, `2 C06`, `3 C08`, `4 C07`). Sjednotit `AUDIT_TODO.md:72` a komentář v `config.h`.
- **Ověření:** záložka Motors bez vrtulí, každý motor zvlášť.

### D-02 | P2 | POTVRZENO | `ibata_scale` má být 200, firmware má 250
- **Výpočet:** R4 0,2 mΩ × INA139 1 mA/V × R5 100 kΩ = **20 mV/A**. Na FC je jen sériový R18 1k, BAT54S a C27 100 nF, žádný dělič.
- **Jednotky:** `current.c:118` uvádí mV/10 A, tedy 20 mV/A = **200**.
- **Dopad:** Betaflight ukáže 80 % skutečnosti (100 A → 80 A). Skutečná spotřeba v mAh je o 25 % vyšší než zobrazená, takže hrozí podvybití, pokud se létá podle mAh.
- **Rozsah:** 3,3 V odpovídá 165 A, špička 120 A = 2,4 V. Vyhovuje.
- **Offset:** INA139 má Vos ±0,2 mV typ. a ±1,5 mV max., tj. ±1 A typ. a ±7,5 A max. Je nutná kalibrace `ibata_offset`.
- **Zastaralé hodnoty:**
  - `SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h:142` (25 mV/A) a `:147` (250)
  - `SW\Betaflight\HORNET_KM.md:44`, `:54–55`
  - `SW\README.md:33`
  - `HW\AUDIT_TODO.md:29`, `:73`
  - `HW\kontrola_pred_objednanim.md:52`
  - `HW\problemy_HW_vs_dokumentace.md:97–99` (0,25 mΩ, 250), `:49` a `:65` (340 / 34 mV/A), `:19` (0,5 mΩ, 68k)
  - `HW\3D modely blender\build_pcb.py:320` (0,25m, jen 3D model)
  - Správně: `HW\Dron_ESC\production\Dron_ESC_BOM.csv:36` (200). Staré audity (`audit_v2`, `pcb-review\v2…`) neopravovat.
- **Oprava:** nastavit 200. R5 neměnit na 120k, jak navrhuje `problemy…:99`.

### D-03 | P2 | POTVRZENO | Návod k programování má neplatná čísla testpointů
- **Místo:** `HW\kontrola_pred_objednanim.md:86`.
- **Důkaz (`pads.csv`):**

| Funkce | Dokument | Aktuální deska |
|---|---|---|
| ESC1 SWDIO / SWCLK | TP7 / TP8 | **TP10 / TP11** (TP7 = GND, TP8 = NRST) |
| ESC2 SWDIO / SWCLK | TP14 / TP15 | TP14 / TP15 |
| ESC3 SWDIO / SWCLK | TP21 / TP22 | **TP18 / TP19** (TP21 = DSH4, TP22 = SWDIO ESC4) |
| ESC4 SWDIO / SWCLK | TP28 / TP29 | **TP22 / TP23** (TP28 a TP29 neexistují) |
| Přívod 10–12 V | TP9 | **TP6 (shora), TP3 (zdola)** |

- NRST: TP8, TP12, TP16, TP20. GND: TP7, TP2. 3V3: TP4.
- **Dopad:** TP9 je teď `/DSH1`. Kdo podle dokumentu přivede 10–12 V na TP9, zničí U4 a při připojeném kabelu i FC.
- **Proč ne P1:** potisk „+10V / AUX OUT“ je u TP6, takže záměna je méně pravděpodobná.
- **Oprava:** přepsat řádek 86 podle tabulky.

### D-04 | P2 | POTVRZENO | Šipka FWD na ESC je o 90° jinak než na FC
- **Důkaz:** ESC `F.Silkscreen`, šipka z (134,2; 50,8) do (129,2; 50,8) míří doleva. FC má šipku z (164,8; 46,7) do (164,8; 43,3), míří nahoru. Otvory jsou na obou deskách 56 × 42 mm, takže se dají složit jen o 0° nebo 180° a šipky se nikdy neshodnou.
- **Dopad:** špatná montáž nebo pořadí motorů. Elektricky nevadí.
- **Oprava:** rozhodnout směr letu. Platí-li FC (sedí s `GYRO_1_ALIGN CW90_DEG`), otočit šipku na ESC nahoru. **Po výrobě už potisk změnit nejde.** Uvedeno i v `kontrola_pred_objednanim.md:85`, nevyřešeno.

### D-05 | P2 | RIZIKO | Kabel J1 ↔ J1 musí být pin 1 na pin 1
- **Důkaz:** při otočeném kabelu jde +BATT (J1.1, až 16,8 V) na `/ESC_TLM_ALL` (J1.8), tj. na PB6 všech čtyř MCU a PB11 na FC.
- FC má J1 na spodní straně, ESC na horní. Ve složeném stacku jsou piny 1 na opačných koncích, takže vodiče se musí překřížit. Kupované kabely JST-GH existují v obou provedeních.
- **Oprava:** před prvním zapojením propípat 1–1, 2–2 až 8–8.

### D-06 | P3 | POTVRZENO | Zastaralá dokumentace
- `README.md:18` a `:36`: ESC „připraveno k routování“ a „WIP“.
- `README.md:15`: FC `57,5 × 50 mm`, obrys v souboru je 65,05 × 50,05 mm.
- `AUDIT_TODO.md:11`, `:12`, `:22`, `:23`: R83–R106 a R107–R110. Teď jsou pull-downy mj. R14–R95 a pull-up je jeden R1 4k7.
- `AUDIT_TODO.md:25`, `:29` a `problemy…:97`: bočník je R4 (ne R3), zátěžový odpor R5 (ne R4), sériový R6 (ne R5).
- `AUDIT_TODO.md` má nezaškrtnuté hotové věci: D3 DNP, `+`/`-` u J2, M1–M4, přejmenování plošek ESC2, umístění D7–D18 a pull-downů, složka `production`.
- `SW\README.md`, TODO: „Vytvořit config desky“ je hotové, ale nezaškrtnuté.

## Co je PASS
| Kontrola | Důkaz |
|---|---|
| Shoda 4 kanálů | 33/33 pinů stejně na U4, U6, U9, U11 (`D_piny_mcu.csv`) |
| PWM | PA7/PB0/PB15 = TIM1_CH1N/2N/3N, PA8/PA9/PA10 = TIM1_CH1/2/3, vše AF2 (DS12232 tab. 13 a 14). U = fáze C, V = B, W = A |
| HIN/LIN | Každý pár vede na správný kanál FD6288Q. LIN je neinvertovaný s pull-downem (datasheet str. 5 a 13), AM32 G0_G budí obě strany aktivně v 1 |
| Piny 22 a 23 | Potřebují remap PA11→PA9 a PA12→PA10. AM32 ho zapíná sám; vypíná ho jen `NO_PA11_PA12_REMAP`, který G0_G nepoužívá |
| Komparátory | U: COMP1 PA0/PA1, V: COMP2 PA2/PA3, W: COMP2 PB7/PA3. `COMP_N` je na PA1 i PA3 |
| DShot vstup | PA6 = TIM3_CH1 (AF1) |
| Telemetrie | PB6 = USART1_TX, open-drain. Pull-up 4k7 plus 4 interní dá asi 3,2 kΩ, tedy asi 1 mA |
| Napětí na ESC | PA5, 33k/3k3 → ×11 → `TARGET_VOLTAGE_DIVIDER 110` (výchozí). 16,8 V = 1,53 V |
| Napětí na FC | 56k/10k → ×6,6 → `vbat_scale = 66` |
| Dead-time | Odhad vypnutí BSC028N06LS3 s 10 Ω: asi 340 ns typ., 450 ns max. `DEAD_TIME 60` = 937 ns, `40` = 625 ns při 64 MHz |
| J1 ↔ J1 | Piny 1, 2, 5, 6, 7, 8 sedí; 3 a 4 jsou záměrně prohozené |
| ESC telemetrie na FC | PB11 = USART3_RX, `ESC_SENSOR_UART SERIAL_PORT_USART3` |
| `UCPD1_STROBE` (požadavek z v3) | Není nutný. AM32 ho nikde nenastavuje a targety G0_G používají stejné piny |

## AM32: co nahrát
- **Target:** `AORC_PD_G071` (G0_G, `DEAD_TIME 60`, dělič 110). Hotový `AM32_AORC_PD_G071_2.22.hex` je v releasu v2.22; definice targetu i skupiny je ve v2.22 a `main` shodná.
- **Vlastní target** je volitelný: `HARDWARE_GROUP_G0_G`, `DEAD_TIME 60`, `TARGET_VOLTAGE_DIVIDER 110`, `USE_SERIAL_TELEMETRY`, bez `USE_LED_STRIP`. `N_VARIANT` definuje skupina sama.
- **Nepoužít** targety skupin A, F, I, J, K, N (vstup PB4) ani L (vstup PC6).
- **Bootloader:** `AM32_G071_BOOTLOADER_PA6_64K_V20.hex`. Verze PB4 a PA2 nesedí.
- PA4 je nezapojený, proud z ESC je nesmysl: v AM32 nezapínat proudový limit, v Betaflightu nechat zdroj proudu ADC.
- Vypnout „30ms telemetry“, čtyři ESC sdílejí jeden vodič.

## Pořadí prvního zapnutí
1. Bez baterie změřit zkraty: +BATT, +10V_DRV, +3V3_ESC a všechny fáze proti GND.
2. Laboratorní zdroj 12 V s limitem asi 0,2 A na J2. Bez motorů a bez FC. Zkontrolovat 10 V (TP6) a 3,3 V (TP4).
3. Přes SWD nahrát do každého MCU bootloader PA6_64K a pak firmware. Testpointy podle D-03.
4. Osciloskopem ověřit HIN/LIN a gate obou tranzistorů, mrtvou dobu a že se nepřekrývají.
5. Propípat kabel J1 (D-05), nastavit `ibata_scale = 200` a pořadí motorů (D-01).
6. Jeden motor bez vrtule s proudovým limitem, pak ostatní. Ověřit pořadí a směr.
7. Baterii poprvé připojit přes smoke stopper. Zkalibrovat `ibata_offset` a `ibata_scale` klešťovým ampérmetrem.

## NEOVĚŘENO
- Běh AM32 na skutečné desce, překlad targetu a chování obousměrného DShotu (nic se nestavělo, HW neexistuje).
- DMA kolize TIM8/SPI/ADC na FC: vyžaduje `dma show` na hotovém FC.
- Výchozí hodnoty EEPROM v AM32 (proudový limit, 30ms telemetrie): zkontrolovat v konfigurátoru.
- Skutečná mrtvá doba: hodnoty výše jsou vlastní odhad z Qg a odporu, ne měření.
- Směr letu: tabulka v D-01 platí pro FWD podle FC a ESC stranou `F.Cu` nahoru.
