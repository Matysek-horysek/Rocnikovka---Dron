# ESC-A: napájení, silové cesty a teplo (Dron_ESC), závěrečná kontrola 29. 12. 2026

**Závěr: v napájení a silových cestách není nic, co by bránilo objednávce (P0: 0, P1: 0). Úpravy po auditu v5 nic nezhoršily, slabý spoj Q6 je opravený. Podmínkou je ručně zvolit vnitřní měď 1 oz.**

Zdroj: `HW/Dron_ESC/Dron_ESC.kicad_pcb` (sha256 `6e8de7ba…`), porovnáno s deskou z auditu v5 (commit ce8b615). Úbytky počítá odporová síť 0,2 mm přes všech 6 vrstev (35 µm, 20 °C, pokovení 20 µm, R = ρl/A). Na staré desce vyšla stejná čísla jako ve v5, takže jsou srovnatelná. Teplo je model s přesností asi ±30 %, nic není měřené.

## 1. Nálezy

| ID | Záv. | Stav | Místo a důkaz | Dopad | Oprava a ověření |
|---|---|---|---|---|---|
| ESC-A-01 | P2 | RIZIKO | **Vnitřní měď 1 oz se musí zadat ručně** (výchozí bývá 0,5 oz). In1 a In2 nesou většinu GND, In4 celý +BATT pro ESC1 a ESC3. Přepočet s 15,2 µm uvnitř při 120 A: ztráty v mědi 18,7 → 31,4 W, úbytek k Q13 68 → 128 mV, od Q2 88 → 172 mV. | O 68 % víc tepla v mědi, trvalý proud klesne. | V objednávce Inner Copper = 1 oz, zkontrolovat v rekapitulaci (stejné jako v5 C-05). |
| ESC-A-02 | P2 | RIZIKO | **30–35 A na motor trvale deska neuchladí, pokud jedou všechny čtyři** (v5 A-03 trvá). Model, okolí 25 °C: v klidu 8 A (FET 83 °C, R4 85 °C), slabý ofuk 13 A (86/92 °C), proud od vrtulí 18 A (89/100 °C). Ze 40 °C při slabém ofuku dojde R4 na 130 °C asi za 21 s při 100 A, za 10 s při 120 A a za 5 s při 140 A. | Delší plný plyn přehřeje R4 a FETy. | Brát 30–35 A jako špičku do 5 s. Zapnout teplotní limit v AM32, zajistit ofuk, při oživení měřit R4 a FETy. |
| ESC-A-03 | P2 | RIZIKO | **U3 (3,3 V) je tepelně na hraně** (v5 A-05 trvá). U3.4 je stále nezapojený, U3.2 drží na GND jediným můstkem 0,5 mm (B.Cu 129,18; 60,13), prokov je 0,56 mm od padu. Odběr aspoň 36 mA (4 × 6,3–7,7 mA jádro podle DS12232 tab. 25, bez periferií, plus LED a pull-up). 6,7 V × 36–42 mA × 235 °C/W + 60 °C = 117–126 °C, limit 125 °C. | Horší životnost, v krajním případě tepelné vypnutí (165 °C) a ztráta všech 4 ESC. | Nepovinná úprava: plná měď z U3.2 k prokovu (129,15; 61,35) a U3.4 na GND (NCP718 to dovoluje). Model (síť 0,2 mm, 0,3 W): pad o 18 K chladnější. Jinak změřit teplotu U3 při oživení se 4 procesory. |
| ESC-A-04 | P2 | RIZIKO | **C14 nemá konkrétní typ** (v5 A-04 trvá). Hodnota `1000uF 35V Low-ESR`, v BOM není. Zvlnění při 15 A na motor vychází 6–7 A, běžný díl snese 2–3 A (v5, neměřeno). | Přehřívání C14 při dlouhém plynu. | Koupit 35 V, 105 °C, ø 12,5 mm, rozteč 5 mm, zvlnění aspoň 2,5 A. 25 V nestačí, TVS svírá na 29,2 V. `HW/kontrola_pred_objednanim.md:38` stále píše „aspoň 25 V“. |
| ESC-A-05 | P2 | POTVRZENO | **U R4 jde celý proud jen přes B.Cu** (v5 A-01 trvá). Řez x = 201 mm: 8,0 mm, 120 A, tj. 430 A/mm², místně 17,9 A/mm. | Nejteplejší místo desky, určuje délku špičky. Přetížené není, úsek je dlouhý asi 0,6 mm. | Pro prototyp nechat, hlídat teplotu R4. |
| ESC-A-06 | P2 | RIZIKO | **Napájení přes AUX 10 V (TP6/TP3) nabije zpětně +BATT, C14 i FC** (v5 A-07 trvá). `HW/kontrola_pred_objednanim.md:86` ho pořád nabízí. | Nečekané napětí na FC a velký proud do C14. | Napájet jen přes J2. Závěr je ze zapojení, neměřený. |
| ESC-A-07 | P2 | RIZIKO | **Měření malých proudů je nepřesné** (v5 A-08 trvá). Offset INA139 ±0,2 / ±1,5 mV dělá na 0,2 mΩ ±1 A typ. / ±7,5 A max. | Chybný proud naprázdno. | Zkalibrovat `ibata_offset`. |
| ESC-A-08 | P3 | POTVRZENO | **Na desce není pojistka.** Mezi J2 a FETy je jen R4 (`BATT_Fused` v názvu STEP znamená sloučené těleso). | Zkrat omezí až baterie a vodiče. | První připojení baterie přes smoke stopper (v5, kap. 8). |
| ESC-A-09 | P3 | RIZIKO | J2 i C14 jsou plnou mědí spojené se 3–4 vrstvami (J2.1: F, In2, In3, B po celém obvodu; GND: In1–In3). | Ruční pájka cín neprohřeje, hrozí studený spoj na 100 A. | Předehřev desky, silná pájka se širokým hrotem, zkontrolovat prosáknutí na druhou stranu. |
| ESC-A-10 | P3 | POTVRZENO | D3 (ochrana CURR_SENSE) je DNP. Nad 165 A překročí výstup INA139 3,3 V, nejvýš asi 8,8 V (V+ − 1,2 V). Mezi ním a PA0 jsou R6 1k a na FC R18 1k. | Jen při zkratu, proud do pinu řádu mA. | Nechat. |
| ESC-A-11 | P3 | POTVRZENO | V `datasheets/` je stále jen BSC028N06**LS3**, osazuje se BSC028N06**NS**; `kontrola_pred_objednanim.md:46` také (v5 A-19). | Jen dokumentace. | Doplnit správný datasheet. |

## 2. Změny od auditu v5

| Commit | Co se změnilo | Výsledek |
|---|---|---|
| b7fa1e2 (Q6) | 24 tras GND 0,75 mm na B.Cu | **A-14 OPRAVENO.** Při 35 A 64,2 → 43,8 mV, největší hustota 69,9 → 16,8 A/mm, nejzatíženější prokov 13,5 → 8,2 A (síť 0,1 mm). Q6 je teď stejný jako Q2 a Q4. |
| b7fb3f5 (MCU) | IN_WL z pinu 17 na 16 u 4 čipů, posun D13, 2 prokovů a několika signálových tras | **PASS.** Silová měď beze změny. STM32G071K8U6 (GP) má VDD na pinu 4, VSS na 5 a středové ploše, NRST na 6; stejně jako verze N (DS12232 Rev 5, str. 39). PB1 na pinu 16 má TIM1_CH3N (str. 45). |
| 62dc92c (H1–H4) | měď odsunutá na 3,25 mm od středu otvoru (ø 6,5 mm) | **PASS.** Zmizelo 80–97 mm² GND na vrstvu a 93 mm² +BATT na In4, vše v rozích mimo hlavní proud. Úbytek +BATT stejný (do 0,2 mV), GND nejvýš +1,3 mV, ztráta GND +0,1 W při 120 A. MOTOR_W u H2 je 3,97 mm od středu. Podložka nejvýš ø 6,5 mm. |

**Otevřené z v5 v mé oblasti:** A-01, A-03, A-04, A-05, A-07, A-08, A-19 (viz výše) a A-15: výplň prokovů Epoxy Filled & Capped (viz `ESC-C_vyroba.md`). A-09 až A-13 a A-16 až A-18 jsou beze změny a nevadí. Zavřené: A-14.

## 3. Silová cesta (20 °C, 1 oz všude)

| Úsek | Nejužší místo podle vrstev | Úbytek | Ztráta |
|---|---|---|---|
| J2 → R4, 120 A | běžně F 9,6 + In2 10 + In3 10 + B 6,8–9,8 mm; u R4 jen B 8,0 mm | 42 mV | 5,0 W |
| R4 0,2 mΩ, 120 A | – | 24 mV | 2,9 W |
| R4 → horní FETy, 4 × 30 A | k ESC1 a ESC3 jen In4, 41–45 mm, 60 A | 15–68 mV, nejvíc Q13 | 4,8–6,0 W |
| Horní FET → motor, 35 A | 23–25 prokovů na fázi | 157–253 µΩ, 5–9 mV | 0,19–0,31 W |
| Dolní FET → motor, 35 A | nejvýš 4,7 A na prokov | 312–387 µΩ, 11–14 mV | 0,38–0,47 W |
| Dolní FETy → J2, 4 × 30 A | x = 197 mm: In1 36 mm (79 A), In2 35 mm (40 A) | 33–88 mV, nejvíc Q2 | 7,3–9,2 W |

- **Jeden motor 35 A:** +BATT k hornímu FETu 13–44 mV, GND od dolního FETu 24–51 mV.
- **Celkem při 4 × 30 A:** měď a R4 asi 24 W, FETy 17 W studené (2,3 mΩ) až 23 W při 100 °C (3,2 mΩ). Dohromady 40–53 W.
- **Prokovy:** nejvíc 11,8 A při 120 A, jediný GND prokov 0,3 mm u (202,25; 73,25). Vlastní ohřev vychází do 5 K. Další: +BATT u R4.4 9,9 A, Q19 10,0 A při 35 A.
- **Souvislost:** GND, +BATT, +BATT_IN, +10V_DRV, +3V3_ESC i 12 fází tvoří každá jeden celek (vlastní kontrola nad mědí, 0 ostrůvků).
- **Zpětná cesta GND:** zem J1.2 je o 19–23 mV výš než zem R5 (120 A). FC naměří asi o 1 % méně, opraví to kalibrace měřítka. Mezi zemí procesoru a budiče je do 6 mV.

## 4. Kontroly PASS

| Kontrola | Důkaz |
|---|---|
| U2 10 V | 0,8 × (1 + 115k/10k) = 10,0 V. Start 7,0 V, stop 6,0 V. EN při 29,2 V má 5,0 V (max. 6 V). |
| U2 stabilita a kapacita pod napětím | Pro výstupní kapacitu 30–134 µF vychází přechod 32–7 kHz a rezerva 55–70°. Vyhoví i při velkém poklesu MLCC. |
| U3 3,3 V | Piny 1/3 na +10 V, 2 GND, 5 výstup; vstup i výstup 1 µF jako v datasheetu. Teplo viz ESC-A-03. |
| INA139 | 0,2 mΩ × 1 mA/V × 100 kΩ = 20 mV/A, 2,4 V při 120 A, 3,3 V při 165 A. Kelvin přes R4.2 a R4.3. |
| TVS | SMCJ18A (vstup) a SMF18A (J1) mají pracovní napětí 18 V > 16,8 V a svírají na 29,2 V. FET 60 V, MLCC 50 V, C14 35 V a INA139 40 V vyhoví. U2 má limit 30 V, rezerva jen 0,8 V. |
| Napětí kondenzátorů | +BATT 50 V; +10 V 25 V a 50 V; +3,3 V 16 V a 50 V (BOM). |
| FD6288Q zapojení | Všechny 4 kusy: kanál 1 = W, 2 = V, 3 = U; HIN, LIN, VS, HO, VB i LO sedí s datasheetem (str. 7). VCC 10 V je v rozsahu 5–20 V. |
| Bootstrap | 470 nF: pokles 0,10 V na náboj hradla. Odpor 10 kΩ G–S a budič berou 1,27 mA, tj. 2,7 V/ms. Do UVLO (4,7 V) zbývá asi 1,7 ms, s 300 nF pod napětím 1,1 ms. Horní FET je při plných otáčkách sepnutý řádově 0,1–0,2 ms. |
| Hradla | 24× 10 Ω a 24× 10 kΩ, VGS 10 V, limit FETu 20 V. |
| Mrtvá doba | Budič sám 100/200/300 ns (str. 12), AM32 0,94 µs s `DEAD_TIME 60`. Vypnutí FETu nejvýš asi 154 ns (v5). Bez osciloskopu nesnižovat. |
| Vybíjení | U2 vybije C14 na 6 V pod 1 s. Zbytek jde přes děliče (asi 9 kΩ), pod 0,5 V za dalších asi 30 s. Před pájením vždy změřit. |
| Sklad JLCPCB (29. 12., 20:11) | STM32G071K8U6 766 ks, BSC028N06NS 12 257, FD6288Q 21 900, NCP718 1 304, TPS54331 421 955. **R4 jen 17 ks.** |

## 5. První zapnutí

Platí postup a podmínky STOP z `HW/audit_v5/REPORT.md`, kap. 7 a 8, s jednou změnou: **krok 2 v kap. 8 už neplatí.** Hotový `AM32_AORC_PD_G071_2.22.hex` budí fázi W z PB15, který nový čip nemá. Je potřeba vlastní firmware s PB1 podle `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md`, kap. 2.

Bez procesorů i s volnými vstupy zůstanou FETy zavřené: vstupy budiče mají vnitřní pull-down 140–260 kΩ (str. 11) a hradla 10 kΩ.

## 6. Neověřeno

- Teploty, překmity, skutečná mrtvá doba a odběr 3,3 V: jen měřením na desce.
- Skutečná kapacita MLCC pod napětím: výrobce křivky v podkladech není.
- ESR a zvlnění C14: díl není vybraný.
- Tloušťka mědi a pokovení od JLCPCB; vnitřní 1 oz bývá po leptání o něco tenčí.
- Chování nenaprogramovaných procesorů, pokud je osadí JLCPCB: do nahrání firmwaru jen zdroj s limitem 0,2 A a bez motorů.
