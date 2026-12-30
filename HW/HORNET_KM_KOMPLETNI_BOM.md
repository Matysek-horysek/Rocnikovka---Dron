# HORNET-KM — Kompletní BOM & Rozpočet (Matyáš & Jakub 50 / 50)

> **Excel verze se živými vzorci ke stažení:** [`HORNET_KM_KOMPLETNI_BOM.xlsx`](./HORNET_KM_KOMPLETNI_BOM.xlsx)  
> **Kurz banky:** `1 EUR = 24.53 CZK` | Všechny ceny jsou ověřené z košíků a faktur (včetně DPH a dopravy).

## 1. Přehled rozpočtu (dělení napůl 50 / 50)

| Obchod / Sekce | Obsah objednávky | Stav | Cena (EUR) | Celkem (Kč) | Matyáš (÷ 2) | Jakub (÷ 2) |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: |
| **JLCPCB** | 4× PCB (ESC 6L PCBA + FC, GPS, Ovladač HASL) + 3× šablona + doprava | Čeká na EDU | €436,52 | **10 707,84 Kč** | 5 353,92 Kč | 5 353,92 Kč |
| **LCSC.com** | 16 čipů vč. `ICM-42688-P` + doprava + EU Tariff (`€25`) | V košíku | €106,66 | **2 616,37 Kč** | 1 308,18 Kč | 1 308,18 Kč |
| **TME.eu** | 37 pasivek, diod, TVS, USB-C, bzučák, `C14` + doprava | V košíku | — | **1 171,29 Kč** | 585,65 Kč | 585,65 Kč |
| **FYFT.cz** | 4× `ECOII 2306 2400KV` + `4S 1800mAh 120C` + `u.FL` anténa + doprava | V košíku | — | **3 033,00 Kč** | 1 516,50 Kč | 1 516,50 Kč |
| **LaskaKit.cz** | 2× `FJ08K-S`, `1S 1000mAh`, Pigtail, anténa nRF24 + doprava − kupon | **KOUPENO** | — | **371,00 Kč** | 185,50 Kč | 185,50 Kč |
| **AliExpress (LoRa)** | 2× `E28-2G4M12SX` + clo (`88,36 Kč`) + poplatek (`58,90 Kč`) | **KOUPENO** | — | **426,76 Kč** | 213,38 Kč | 213,38 Kč |
| **CELKEM OVĚŘENÉ** | **Součet všech reálných košíků a faktur** | **OVĚŘENO** | **€543,18** | **18 326,26 Kč** | **9 163,13 Kč** | **9 163,13 Kč** |
| *Zbývá dokoupit (odhad)* | *`XT60` + 12AWG, `JST-GH` kabely 8P/6P, vrtule 5", rám* | *Odhad* | — | *320,00 Kč* | *160,00 Kč* | *160,00 Kč* |
| **CELKEM PROJEKT** | **Kompletní odhad projektu HORNET-KM** | | | **18 646,26 Kč** | **9 323,13 Kč** | **9 323,13 Kč** |

- **Již zaplaceno doma (LaskaKit + LoRa E28):** **797,76 Kč** → **398,88 Kč** na osobu.

## 2. Plošné spoje — JLCPCB (`€436,52` bez EDU slevy)

| Deska / Položka | Popis | Množství | Celkem (EUR) | Celkem (Kč) | Podíl ÷ 2 |
| :--- | :--- | :---: | ---: | ---: | ---: |
| Dron_ESC PCB | Dron_ESC_JLCPCB_Y13 — 6L PCB (1.6mm, ENIG, POFV) | 5 ks PCB | €68,59 | 1 682,51 Kč | 841,26 Kč |
| Dron_ESC PCBA | Dron_ESC_JLCPCB_Y13 — Standard PCBA Both Sides (osazení) | 2 ks osazené | €252,26 | 6 187,94 Kč | 3 093,97 Kč |
| Dron_GPS PCB | Dron_GPS_JLCPCB_Y12 — 4L PCB (1.6mm, HASL) | 5 ks PCB | €2,85 | 69,91 Kč | 34,96 Kč |
| Dron_GPS šablona | SMT Stencil 380×280 mm (Top+Bottom, No-Framework) | 1 ks šablona | €6,75 | 165,58 Kč | 82,79 Kč |
| Dron FC PCB | Dron_JLCPCB_Y10 — 4L PCB (1.6mm, HASL) | 5 ks PCB | €8,47 | 207,77 Kč | 103,88 Kč |
| Dron FC šablona | SMT Stencil 380×280 mm (Top, No-Framework) | 1 ks šablona | €6,75 | 165,58 Kč | 82,79 Kč |
| Ovladač PCB | Dron_Controler_JLCPCB_Y11 — 4L PCB (1.6mm, HASL) | 5 ks PCB | €29,42 | 721,67 Kč | 360,84 Kč |
| Ovladač šablona | SMT Stencil 380×280 mm (Bottom, No-Framework) | 1 ks šablona | €6,75 | 165,58 Kč | 82,79 Kč |
| Doprava + DPH | Doprava + IOSS DPH + poplatky JLCPCB (do celkových €436,52) | vč. DPH | €54,68 | 1 341,30 Kč | 670,65 Kč |
| **JLCPCB CELKEM** | **4× PCB + 2× PCBA ESC + 3× šablona + doprava/DPH** | | **€436,52** | **10 707,84 Kč** | **5 353,92 Kč** |

## 3. Elektronika — LCSC.com (16 položek, celkem `€106,66`)

| Deska | Ref | Součástka | Pouzdro | LCSC | Ks | Cena / ks | Celkem (EUR) | Celkem (Kč) | Podíl ÷ 2 | Poznámka |
| :--- | :--- | :--- | :--- | :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| Dron_FC | `U2` | STM32F405RGT6 (MCU) | LQFP-64 | `C15742` | 1 | €0.0000 | €0,00 | 0,00 Kč | 0,00 Kč | Sample ZDARMA! (pův. €6,88) — ST originál |
| Dron_FC | `U6` | DPS368XTSA1 (Barometr) | VLGA-8 | `C3232508` | 1 | €3.8494 | €3,85 | 94,44 Kč | 47,22 Kč | Pinově 100% náhrada za BMP280 |
| Dron_FC | `U3` | W25Q128JVSIQ (Flash 128Mbit) | SOIC-8 208mil | `C113767` | 1 | €0.0000 | €0,00 | 0,00 Kč | 0,00 Kč | Sample ZDARMA! (pův. €2,25) — Winbond |
| Dron_FC | `U1` | TPS54331DR (5V 3A Buck) | SOIC-8 | `C9865` | 5 | €0.2740 | €1,37 | 33,61 Kč | 16,80 Kč | 5 ks v košíku (rezerva) |
| Dron_FC + GPS | `IC1 (FC+GPS)` | RT9080-33GJ5 (3.3V LDO) | TSOT-23-5 | `C841192` | 5 | €0.1093 | €0,55 | 13,49 Kč | 6,75 Kč | NE RT9080N! Pokryje FC + GPS |
| Dron_FC | `Y1` | Krystal 8 MHz (CL = 12 pF) | SMD 5032-2P | `C2450805` | 2 | €1.7088 | €3,42 | 83,89 Kč | 41,95 Kč | 5032 2-pin, přesně CL = 12 pF |
| Dron_FC | `L1` | Cívka 6.8 uH (Isat 6 A) | SMD 7.1x6.6 | `C3224095` | 2 | €1.4083 | €2,82 | 69,17 Kč | 34,59 Kč | Bourns 6.8uH 6A |
| Dron_FC | `J1` | JST-GH 8-pin SMD (ESC) | JST-GH 1.25mm | `C265111` | 5 | €0.3879 | €1,94 | 47,59 Kč | 23,79 Kč | Originál JST (MOQ 5) |
| Dron_FC + GPS | `J2 (FC), J1 (GPS)` | JST-GH 6-pin SMD (GPS) | JST-GH 1.25mm | `C133065` | 5 | €0.2498 | €1,25 | 30,66 Kč | 15,33 Kč | Originál JST (MOQ 5), FC + GPS |
| Dron_GPS | `U1` | SAM-M10Q-00B (GNSS u-blox) | LGA-20 | `C5443880` | 1 | €18.6127 | €18,61 | 456,50 Kč | 228,25 Kč | u-blox M10 s integrovanou anténou |
| Dron_Controler | `U5` | STM32G431KBT6 (MCU) | LQFP-32 | `C529357` | 1 | €10.7102 | €10,71 | 262,72 Kč | 131,36 Kč | ST originál |
| Dron_Controler | `U1` | BQ24072RGTR (LiPo nabíječka) | VQFN-16 3x3 | `C140288` | 2 | €1.0028 | €2,01 | 49,31 Kč | 24,65 Kč | TI 1.5A nabíječka (1 ks + rezerva) |
| Dron_Controler | `U4` | TPS63021DSJT (3.3V Buck-Boost) | VSON-14 | `C2070616` | 2 | €5.3327 | €10,67 | 261,74 Kč | 130,87 Kč | TI Buck-Boost (1 ks + rezerva) |
| Dron_Controler | `L1` | Cívka 2.2 uH (Isat 3 A) | SMD 4x4mm | `C92959` | 5 | €0.0948 | €0,47 | 11,53 Kč | 5,76 Kč | Taiyo Yuden (MOQ 5) |
| Dron_Controler | `J3` | JST-SH 2-pin SMD (LiPo) | JST-SH 1.0mm | `C160402` | 5 | €0.1206 | €0,60 | 14,72 Kč | 7,36 Kč | Originál JST (MOQ 5) |
| Dron_FC | `U5` | ICM-42688-P (IMU 6-osa) | LGA-14 | `C1850418` | 1 | €21.2549 | €21,25 | 521,26 Kč | 260,63 Kč | TDK InvenSense originál |
| Doprava | — | Global Direct Standard Line (`€10,14 − €8,00` sleva) | — | — | 1 | — | €2,14 | 52,49 Kč | 26,25 Kč | 10–18 prac. dnů |
| EU Tariff | — | EU celní poplatky (`Duty €15 + UHF €10`) | — | — | 1 | — | €25,00 | 613,25 Kč | 306,62 Kč | Secure Checkout |
| **LCSC CELKEM** | | **Včetně `ICM-42688-P`, dopravy a EU Tariffu** | | | | | **€106,66** | **2 616,37 Kč** | **1 308,18 Kč** | |

## 4. Elektronika — TME.eu (37 položek, ceny vč. 21 % DPH)

| Deska | Ref | Součástka | Pouzdro | TME symbol | Ks | Cena / ks | Celkem (Kč) | Podíl ÷ 2 |
| :--- | :--- | :--- | :--- | :--- | :---: | ---: | ---: | ---: |
| Dron_FC | `D1, D2, D3` | B340A-13-F (Schottky 40V 3A) | SMA (DO-214AC) | `B340A-13-F` | 5 | 14.432 Kč | 72,16 Kč | 36,08 Kč |
| Dron_FC + Ctrl | `U4 (FC), U2 (Ctrl)` | USBLC6-2SC6Y (USB ESD ST) | SOT-23-6 | `USBLC6-2SC6Y` | 5 | 11.226 Kč | 56,13 Kč | 28,07 Kč |
| Dron_FC | `D4` | SMF18A (TVS 18V) | SOD-123FL | `SMF18A-DIO` | 3 | 7.127 Kč | 21,38 Kč | 10,69 Kč |
| Dron_FC | `D7` | BAT54S (dvojitá Schottky) | SOT-23 | `BAT54SFILM` | 5 | 5.166 Kč | 25,83 Kč | 12,91 Kč |
| Dron_FC | `D10` | 1N4148W (spínací dioda) | SOD-123 | `1N4148W-DIO` | 10 | 2.554 Kč | 25,54 Kč | 12,77 Kč |
| Dron_FC | `Q1` | BC847B (NPN tranzistor) | SOT-23 | `BC847B-DIO` | 5 | 3.030 Kč | 15,15 Kč | 7,58 Kč |
| Dron_GPS | `Q1` | BSS138 (N-MOSFET) | SOT-23 | `BSS138-ONS` | 5 | 7.068 Kč | 35,34 Kč | 17,67 Kč |
| Dron_Controler | `J1, J2 (+ rezerva)` | USB4105-GF-A (USB-C 16P) | SMD 16P | `USB4105-GF-A` | 4 | 19.378 Kč | 77,51 Kč | 38,76 Kč |
| Dron_FC | `BZ1` | Aktivní 5V bzučák Ø12 mm | THT Ø12 RM7.6 | `LD-BZEG-1205` | 3 | 16.710 Kč | 50,13 Kč | 25,07 Kč |
| Dron_ESC | `C14` | 1000 uF / 35 V Low-ESR 105 °C | THT Ø12.5 RM5 | `GT1000/35` | 5 | 11.254 Kč | 56,27 Kč | 28,14 Kč |
| Dron_Controler | `C4, C5` | 2.2 nF / 2 kV X7R (USB shield) | 1206 | `1206GC222KAT1A` | 3 | 30.738 Kč | 92,21 Kč | 46,10 Kč |
| Dron_FC | `C1, C2` | 4.7 uF / 50 V X7R | 1206 | `CC1206KKX7R9BB475` | 5 | 15.444 Kč | 77,22 Kč | 38,61 Kč |
| Dron_FC | `C8, C9` | 47 uF / 16 V X5R (Murata) | 1206 | `GRM31CR61C476ME44L` | 3 | 48.770 Kč | 146,31 Kč | 73,16 Kč |
| Všechny 3 desky | `100nF (30×)` | 100 nF / 50 V X7R | 0603 | `0603B104K500CT` | 50 | 1.034 Kč | 51,70 Kč | 25,85 Kč |
| Dron_GPS | `C7` | 220 nF / 50 V X7R | 0603 | `CL10B224KB8NNNC` | 10 | 1.292 Kč | 12,92 Kč | 6,46 Kč |
| Dron_FC | `C20,C21,C26,C31` | 2.2 uF / 16 V X7R | 0603 | `EMK107BB7225KA-T` | 10 | 3.520 Kč | 35,20 Kč | 17,60 Kč |
| Dron_FC | `C25` | 47 nF / 50 V X7R | 0603 | `CL10B473KB8NNNC` | 10 | 1.826 Kč | 18,26 Kč | 9,13 Kč |
| Dron_FC | `C6` | 1 nF / 50 V X7R | 0603 | `CC0603KRX7R9BB102` | 10 | 0.594 Kč | 5,94 Kč | 2,97 Kč |
| Dron_FC | `C7` | 47 pF / 50 V C0G | 0603 | `CL10C470JB8NNNC` | 10 | 1.694 Kč | 16,94 Kč | 8,47 Kč |
| Dron_FC | `C22, C23` | 18 pF / 50 V C0G | 0603 | `CL10C180JB8NNNC` | 10 | 1.026 Kč | 10,26 Kč | 5,13 Kč |
| Dron_Controler | `R1` | 3.3 kΩ 1% | 0603 | `RC0603FR-073K3` | 10 | 0.357 Kč | 3,57 Kč | 1,78 Kč |
| Dron_Controler | `R2` | 2.7 kΩ 1% | 0603 | `WR06X2701FTL` | 10 | 0.327 Kč | 3,27 Kč | 1,64 Kč |
| Dron_Controler | `R7, R8` | 1.5 kΩ 1% | 0603 | `RC0603FR-071K5` | 10 | 0.445 Kč | 4,45 Kč | 2,23 Kč |
| Dron_Controler | `R10,R12-R14` | 0 Ω | 0603 | `RC0603FR-070RL` | 10 | 0.623 Kč | 6,23 Kč | 3,12 Kč |
| Dron_Controler | `R16,R18,R19` | 100 kΩ 1% | 0603 | `RC0603FR-07100K` | 10 | 0.535 Kč | 5,35 Kč | 2,67 Kč |
| Dron_Controler | `R17` | 150 kΩ 1% | 0603 | `RC0603FR-07150KL` | 10 | 0.208 Kč | 2,08 Kč | 1,04 Kč |
| Dron_FC | `R15, R16` | 22 Ω 1% | 0603 | `RC0603FR-0722RL` | 10 | 0.386 Kč | 3,86 Kč | 1,93 Kč |
| Dron_FC | `R9` | 680 Ω 1% | 0603 | `RC0603FR-07680RL` | 10 | 0.564 Kč | 5,64 Kč | 2,82 Kč |
| Dron_FC | `R4` | 10.2 kΩ 1% | 0603 | `RC0603FR-0710K2L` | 10 | 0.623 Kč | 6,23 Kč | 3,12 Kč |
| Dron_FC | `R5` | 1.96 kΩ 0.1% | 0603 | `ERA3AEB1961V` | 10 | 1.842 Kč | 18,42 Kč | 9,21 Kč |
| Dron_FC + GPS | `R8,18,20,21 + R1` | 1 kΩ 1% | 0603 | `RC0603FR-071K` | 20 | 0.401 Kč | 8,02 Kč | 4,01 Kč |
| Dron_FC | `R13, R14, R22` | 2.2 kΩ 1% | 0603 | `RC0603FR-072K2` | 10 | 0.357 Kč | 3,57 Kč | 1,78 Kč |
| Dron_FC | `R17` | 47 Ω 1% | 0603 | `WR06X47R0FTL` | 10 | 0.267 Kč | 2,67 Kč | 1,33 Kč |
| Dron_FC | `R6` | 56 kΩ 1% | 0603 | `RC0603FR-0756K` | 10 | 0.653 Kč | 6,53 Kč | 3,27 Kč |
| Dron_FC | `R1` | 332 kΩ 1% | 0603 | `RCA0603332KFKEA` | 10 | 0.653 Kč | 6,53 Kč | 3,27 Kč |
| Dron_FC | `R2` | 68.1 kΩ 1% | 0603 | `ERJ3EKF6812V` | 10 | 0.594 Kč | 5,94 Kč | 2,97 Kč |
| Dron_FC | `R3` | 30 kΩ 1% (náhrada 29.4k) | 0603 | `ERJ3EKF3002V` | 10 | 0.713 Kč | 7,13 Kč | 3,56 Kč |
| Doprava | — | Doprava TME (vč. 21 % DPH) | — | — | 1 | — | 169,40 Kč | 84,70 Kč |
| **TME CELKEM** | | **37 položek + doprava (vč. DPH)** | | | | | **1 171,29 Kč** | **585,65 Kč** |

## 5. Pohon, Baterie & RF — FYFT.cz, LaskaKit.cz, AliExpress

### FYFT.cz (v košíku)
| Kategorie | Produkt | Ks | Cena / ks | Celkem (Kč) | Podíl ÷ 2 | Poznámka |
| :--- | :--- | :---: | ---: | ---: | ---: | :--- |
| Pohon dronu | Motor ECOII 2306 2400KV (EMAX) | 4 | 529,00 Kč | 2 116,00 Kč | 1 058,00 Kč | Ideální KV přesně pro 4S LiPo! |
| Baterie dronu | Baterie MiniStar 1800mAh 4S (CNHL) - 120C | 1 | 699,00 Kč | 699,00 Kč | 349,50 Kč | Hlavní letová baterie pro dron |
| RF dronu (FC) | 868M/2.4G Dualband T Antenna (Radiomaster) – u.FL | 1 | 149,00 Kč | 149,00 Kč | 74,50 Kč | Pro modul E28-2G4M12SX na FC |
| Doprava | Doprava FYFT.cz | 1 | 69,00 Kč | 69,00 Kč | 34,50 Kč | Potvrzeno 69 Kč |
| **FYFT CELKEM** | **Motory 2400KV + 4S LiPo + anténa + doprava** | | | **3 033,00 Kč** | **1 516,50 Kč** | |

### LaskaKit.cz (koupeno — doma)
| Kategorie | Produkt | Ks | Cena / ks | Celkem (Kč) | Podíl ÷ 2 |
| :--- | :--- | :---: | ---: | ---: | ---: |
| RF ovladače | Bezdrátový modul nRF24L01p+ PA+LNA 2.4GHz (použita anténa) | 1 | 78,00 Kč | 78,00 Kč | 39,00 Kč |
| Ovladač U7, U8 | FJ08K-S Joystick s tlačítkem 10K | 2 | 38,00 Kč | 76,00 Kč | 38,00 Kč |
| RF ovladače | Pigtail U.FL/IPEX1 - SMA Female, kabel 1,15mm, 15cm | 1 | 38,00 Kč | 38,00 Kč | 19,00 Kč |
| Baterie ovladače | LaskaKit LiPol Baterie 902545 1000mAh 3.7V JST-SH 1.0 | 1 | 148,00 Kč | 148,00 Kč | 74,00 Kč |
| Doprava | Zásilkovna Z-BOX Stříbro | 1 | 68,00 Kč | 68,00 Kč | 34,00 Kč |
| Sleva | Slevový kupon H7789H9H1P (−37,23 Kč + 0,23 Kč zaokr.) | 1 | -37,00 Kč | -37,00 Kč | -18,50 Kč |
| **LASKAKIT CELKEM** | **Dle faktury (vč. dopravy 68 Kč a kuponu -37 Kč)** | | | **371,00 Kč** | **185,50 Kč** |

### AliExpress — LoRa E28 (koupeno — doma)
| Kategorie | Položka | Celkem (Kč) | Podíl ÷ 2 |
| :--- | :--- | ---: | ---: |
| FC U7 + Ctrl U6 | EBYTE E28-2G4M12SX (2× 2.4 GHz SX1280 modul) | 279,50 Kč | 139,75 Kč |
| Clo + poplatek | Duty (88,36 Kč) + Handling fee (58,90 Kč) | 147,26 Kč | 73,63 Kč |
| **LORA CELKEM** | **2× `E28-2G4M12SX` vč. cla a poplatku** | **426,76 Kč** | **213,38 Kč** |

### Zbývá dokoupit (orientační odhady)
| Kategorie | Položka | Ks | Odhad celkem (Kč) | Podíl ÷ 2 | Poznámka |
| :--- | :--- | :---: | ---: | ---: | :--- |
| ESC napájení | XT60 Male konektor + 12AWG silikonový kabel | 1 | 60,00 Kč | 30,00 Kč | Napájecí pigtail pro 4S LiPo na ESC |
| Kabeláž | Propojovací kabely JST-GH 8P (ESC↔FC) + JST-GH 6P (FC↔GPS) | 2 | 80,00 Kč | 40,00 Kč | Krimpované kabely s protikusy |
| Pohon dronu | Vrtule 5" (sada CW + CCW + náhradní) | 2 | 180,00 Kč | 90,00 Kč | Pro motory 2306 2400KV |
| Ostatní | Rám dronu + šrouby M3 + volitelný kompas QMC5883L/P | 1 | 0,00 Kč | 0,00 Kč | Doplň žlutou buňku až budeš vědět cenu |
| **ZBÝVÁ CELKEM** | | | **320,00 Kč** | **160,00 Kč** | |

## 6. Součástky z domácích zásob (0 Kč)

| Deska | Reference | Součástka / Hodnota | Pouzdro | Potřeba (ks) | Poznámka |
| :--- | :--- | :--- | :--- | :---: | :--- |
| Dron_FC | `J4` | USB4105-GF-A (USB-C 16P) | SMD 16P | 1 | 1 ks doma pro FC (další 4 ks bereš na TME) |
| Dron_FC + Ctrl | `FB1, FB2 (FC), FB1 (Ctrl)` | Ferit 600 Ω @ 100 MHz (BLM18AG601SN1D) | 0603 | 3 |  |
| Dron_GPS + Ctrl | `D1 (GPS), D2 (Ctrl)` | SMF5V0A-E3-08 (TVS 5V) | DO-219AB | 2 |  |
| Všechny 3 desky | `LEDky` | LED 0603 (barvy dle výběru) | 0603 | 7 | FC (4×), GPS (1× zelená), Ctrl (2× R+G) |
| Dron_FC + Ctrl | `J3 (FC), J4 (Ctrl)` | Kolíková lišta 1×5 (SWD) | 2.54 mm THT | 2 |  |
| Dron_Controler | `SW1–SW4` | Mikrospínače SW_Push_Dual | 6.5×4.5 mm | 4 |  |
| Dron_Controler | `U3` | Posuvný přepínač ON/OFF (SK12D07VG4) | THT | 1 |  |
| Dron_Controler | `C10, C13, C17, C18` | 22 uF / 25 V X5R | 0805 | 4 | Ověřit napětí min. 10–25 V X5R |
| Všechny 3 desky | `1uF / 4.7uF / 10uF / 10nF` | Základní MLCC 0603 kondenzátory | 0603 | 20 | 1uF (5×), 4.7uF (7×), 10uF (4×), 10nF (4×) |
| Všechny 3 desky | `10k / 5k1 / 1M` | Základní 0603 rezistory | 0603 | 24 | 10k (14×), 5k1 (6×), 1M (4×) |
| Dron_FC | `R23` | 0 Ω (DNP — NEOSAZOVAT) | 0603 | 1 | Neosazuje se! |
