# Audit v4 - agent B: součástky, BOM, footprinty

Deska: `HW\Dron_ESC\Dron_ESC.kicad_pcb`, sha256 `b23e67e3...` (shodné s BRIEF). Katalogové dotazy: 2026-12-28, 20:13:36-20:16:21 (BOM) a cca 20:17-20:21 (náhrady), jedním vláknem. Úplná tabulka 39 řádků s časy: `B_bom_lcsc.csv`.
Zdroj "sklad" = `stockCount` z JLCPCB. Nic mimo `HW\audit_v4` jsem neměnil.

**Výsledek: BOM v této podobě neobjednávat.** 2x P0, 6x P1. Zapojení pinů a footprinty jsou v pořádku, chyby jsou v LCSC číslech a skladu; stačí opravit CSV, desku měnit netřeba.

## P0

### B-01 | P0 | POTVRZENO | R8: 11,5 kOhm místo 115 kOhm
- Místo: `production\Dron_ESC_BOM.csv:27`, R8 (+10V_DRV -> U2.5 VSENSE), C25949.
- Důkaz: katalog C25949 = 0603WAF1152T5E, 11,5 kOhm 1 % (kód 1152 = 115 x 10^2).
- Dopad: Vout = 0,8 x (1 + R8/R9), R9 = 10k (rovnice 5 TPS54331, str. 15). Má být 10,0 V, bude 1,72 V. To je pod UVLO FD6288 (4,2-5,0 V) i pod min. vstupem NCP718 (2,5 V): nejde ani 3,3 V, deska je mrtvá.
- Oprava: **C22783** (0603WAF1153T5E, 115 kOhm 1 % 0603, sklad 56 625, Extended). Stejný footprint.
- Pokus o vyvrácení: hodnota ve schématu i na PCB je 115k; chybné je jen číslo a MPN. Nález platí.

### B-02 | P0 | POTVRZENO | R27, R51, R75, R99: 110 kOhm místo 1,1 kOhm
- Místo: `Dron_ESC_BOM.csv:29`, sítě `/ESC1..4/COMP_N` (U4/U6/U9/U11 piny 8 a 10, PA1/PA3), C25805.
- Důkaz: C25805 = 0603WAF1103T5E, 110 kOhm. MPN v BOM (0603WAF1101T5E) k číslu nepatří.
- Dopad: nulový bod tvoří 3x 33k (paralelně 11k) proti R27. Poměr má být 1,1/12,1 = 0,091 (stejný jako BEMF 3,3/36,3), bude 110/121 = 0,909. Při 16,8 V vychází bez omezení 5,1 / 7,6 / 10,2 V pro průměr fází 1/3, 1/2, 2/3 napájení (max. 15,3 V). STM32: pin FT_a v analogové funkci max. 4 V, jinak VDD + 4 V (DS12232 str. 55, tab. 18, pozn. 3). Detekce průchodu nulou nefunguje na žádném ze 4 motorů a hrozí zničení vstupů MCU.
- Oprava: **C22764** (0603WAF1101T5E, 1,1 kOhm 1 % 0603, sklad 103 078, Extended).
- Pokus o vyvrácení: s chybou B-01 by se MCU ani motory nerozběhly, takže by se tohle neprojevilo. Po opravě samotné B-01 se ale projeví. Nález platí.

## P1

### B-03 | P1 | POTVRZENO | R7: 432 kOhm místo 68 kOhm
- Místo: `Dron_ESC_BOM.csv:35`, kompenzace U2 COMP, C23171.
- Důkaz: C23171 = 0603WAF4323T5E, 432 kOhm. MPN 0603WAF6802T5E patří k jinému číslu.
- Dopad: vlastní výpočet smyčky (gm 92 uA/V, 12 A/V, C8 1,5 nF, C11 47 pF, L zanedbána kvůli proudovému řízení, Cout po DC bias odhadnuto 40-100 uF): fázová rezerva klesne z 63-70 st. na 14-21 st. Zdroj +10V_DRV bude kmitat nebo silně překmitávat.
- Oprava: **C23231** (0603WAF6802T5E, 68 kOhm 1 % 0603, sklad 661 617, Basic).
- Pokus o vyvrácení: rezerva zůstává kladná, trvalé kmitání není jisté. Proto P1, ne P0.

### B-04 | P1 | POTVRZENO | D7-D18: LCSC číslo C84852 neexistuje
- Místo: `Dron_ESC_BOM.csv:17`, 12 bootstrap diod.
- Důkaz: JLCPCB vrací na C84852 0 výsledků, `jlcpcb.com/partdetail/C84852` má titulek "null | null", LCSC vrací Page Not Found.
- Dopad: diody se neosadí, bez nich nenabíjí bootstrap a horní tranzistory nesepnou.
- Oprava: **C2991954** (BAT46WS, JSCJ, SOD-323, 100 V / 150 mA, sklad 120 935, Extended). Vývody 2,50-2,75 mm, plošky na desce mají vnější rozměr 2,70 mm a rozteč 2,10 mm (výrobce 2,15 mm): sedí. Proužek = katoda = pad 1.

### B-05 | P1 | POTVRZENO | U4, U6, U9, U11 STM32G071KBU6N: sklad 0
- Místo: `Dron_ESC_BOM.csv:22`, C529351. Součástka je správná, JLCPCB i LCSC mají 0 ks, potřeba 20.
- **Nenahrazovat verzí bez N** (např. C724237 STM32G071K8U6, sklad 771): pin 17 je u N PB15, bez N PB2 (DS12232 str. 39), a na pinu 17 je IN_WL.
- Skladovou náhradu se shodným pinoutem jsem v katalogu JLCPCB nenašel (STM32G0B1KBU6N a KEU6N mají také 0).
- Oprava: objednat přes JLCPCB Global Sourcing / Parts Pre-order před zadáním desky, nebo 20 ks koupit jinde a připájet ručně (QFN, horký vzduch). DigiKey díl vede jako 10326761; výsledky hledání uváděly kolem 2 000 ks, živý stav NEOVĚŘEN.

### B-06 | P1 | POTVRZENO | C12, C13 47 uF/25 V 1210: sklad 0
- `Dron_ESC_BOM.csv:13`, C2835516, potřeba 10. Výstupní kapacita měniče 10 V.
- Oprava: **C6120020** (HRE CGA1210X5R476M250RT, 47 uF 25 V X5R 20 % 1210, sklad 27 195, Extended).

### B-07 | P1 | POTVRZENO | J1 JST-GH 8P: sklad 0
- `Dron_ESC_BOM.csv:18`, C265111 (`canPresaleNumber` -492).
- Oprava: **C42376901** (SHOU HAN SH-SM08B-GHS-TB(LF)(SN), sklad 59 189, Extended). Výkres: rozteč 1,25, B 8,75, kotvy ve vzdálenosti 12,35 mm (deska 12,45), mezera plošek 1,0 mm (deska 1,0): sedí. Alternativa: originál JST připájet ručně.

### B-08 | P1 | POTVRZENO | L1 SRP7028A-220M: sklad 0
- `Dron_ESC_BOM.csv:21`, C1330991. Bez L1 není 10 V ani 3,3 V.
- Oprava: **C2847487** (KOHERelec MDA7030-220M, 22 uH 20 %, sklad 1 253, Extended). Oteplovací proud 2,5 A typ./2,0 A max. údaj, saturace 3,0/2,5 A, DCR 150/190 mOhm (originál 2,0 A, 3,5 A, 165/190 mOhm). Vývody 1,6 x 3,0 mm na délce 7,1 mm leží celé na ploškách desky (2,95 x 3,5 mm, vnější 8,4 mm, mezera 2,5 mm).

### B-09 | souhrn, ne samostatný nález | BOM nejde osadit ze skladu
- Nulový sklad nebo neexistující číslo má 6 řádků (B-04 až B-08 a B-10). Čísla skladu platí jen k času dotazu; těsně před objednávkou je zkontrolovat znovu.

## P2
- **B-10 POTVRZENO D5** zelená LED C72043: sklad 0, výroba ukončena, v BOM chybně Basic. Náhrada **C965804** (XL-1608UGC-04, 0603, sklad 3 879 159, Extended). Vf 3,3 V při 20 mA, z 3,3 V přes 1k bude svítit slabě. Deska funguje i bez ní.
- **B-11 POTVRZENO C8** C1717 je 1,5 nF 50 V X7R, ale v pouzdru **0805** (FH 0805B152K500NT), footprint je 0603. Elektricky správné, na plošky (vnější 2,8 mm) by se připájet dal a okolí je volné (nejbližší ploška R7 1,27 mm od osy), JLCPCB ale nejspíš ohlásí neshodu pouzdra. Náhrada **C96090** (CC0603KRX7R9BB152, 0603, sklad 182 918).
- **B-12 POTVRZENO Q1-Q24** C148250 je **BSC028N06NS**, ne LS3 G. Pinout stejný (S 1-3, G 4, D 5-8; pro NS podle výsledku hledání datasheetu Infineon, PDF z JLC bylo poškozené), 60 V, 2,8 mOhm při 10 V, sklad 12 809. Při buzení 10 V vyhovuje a má menší Qg (49 nC proti 132 typ./175 max. u LS3, str. 3). Není logic-level (Vth v katalogu 3,3 V proti 2,2 V). Buď vědomě ponechat a opravit text BOM, nebo vzít **C534316** (BSC028N06LS3 G, sklad 4 642, potřeba 120). Nezaměnit za BSC028N06NS**SC**: má jiný pinout.
- **B-13 RIZIKO R4** C4126121 je správně, ale sklad jen 17 ks (potřeba 5 + ztráty). Objednat brzy.
- **B-14 RIZIKO C14** ve schématu ani na PCB není napětí, jen "1000uF". Koupit low-ESR >= 25 V, raději 35 V, průměr 12,5 mm, rozteč 5 mm. Kus na 16 V by byl na 16,8 V nebezpečný.
- **B-15 RIZIKO C12/C13, C18-C78, C26/C44/C62/C80** X5R ztrácí kapacitu s DC napětím; skutečnou hodnotu na 10 V a 16,8 V jsem z křivek výrobce neověřil.

## P3
- B-16: třída v BOM nesedí i u R7 (C23171 je Extended, ne Basic).
- B-17: PCB hodnoty jsou obecné (`BAT46W`, `B340A`, `NCP718xSN330`), BOM je přesnější; bez dopadu na výrobu.
- B-18: D1 C52148407 sklad 1 709, na LCSC veden jako sold_out. Záloha C123787 (MDD SMF18A, SOD-123FL, sklad 33 491).

## BOM proti schématu, desce a CPL: PASS
- 39 řádků, 230 designátorů, všechny počty sedí s Quantity, žádný duplicitní. BOM a CPL mají stejnou množinu 230 designátorů.
- Schéma 288 dílů, PCB 294 (navíc jen FID1-FID6). Hodnoty a footprinty schéma = PCB bez rozdílu; footprinty BOM = PCB.
- Mimo BOM: DNP D3 a 16x 1 nF (C23 C25 C28 C31 C41 C43 C46 C49 C59 C61 C64 C67 C77 C79 C82 C85), ručně pájené J2 a C14, motorové plošky, TP, H, FID. Nic nechybí ani nepřebývá.

## Piny: PASS (pin -> síť -> funkce)
| IC | Zapojení | Zdroj | Stav |
|---|---|---|---|
| U1 INA139 | 1 R5/R6 OUT; 2 GND; 3 R4.2 (strana +BATT_IN) VIN+; 4 R4.3 (strana +BATT) VIN-; 5 +10V_DRV V+ | SBOS181F str. 3-4; V+ i vstupy do 40 V | OK |
| U2 TPS54331D | 1 BOOT (C4); 2 +BATT VIN; 3 EN; 4 SS (C5); 5 VSENSE; 6 COMP; 7 GND; 8 PH (D2.K, L1) | SLVS839H str. 3; VIN do 28 V, abs. 30 V | OK |
| U3 NCP718ASN330T1G | 1 IN +10V; 2 GND; 3 EN +10V; 4 NC; 5 OUT +3V3 | NCP718/D rev. 11, tab. 1; abs. max VIN 24 V, EN VIN+0,3 V | OK |
| U4/U6/U9/U11 STM32 (N) | 4 +3V3 VDD; 5 GND VSS; 6 NRST (C15/C33/C51/C69); 24 SWDIO PA13; 25 SWCLK PA14-BOOT0; 33 GND EP; 17 IN_WL PB15; 26-29 PD0-PD3 volné | DS12232 rev. 5 str. 39, varianta KxUxN | OK |
| U5/U7/U10/U12 FD6288Q | 1/2/3 LIN1-3 = IN_WL/VL/UL; 4 VCC +10V; 5, 7, 8, 21 NC; 6 COM GND; 9/10/11 LO3-1 = UL/VL/WL; 12/15/18 VS3-1 = U/V/W; 13/16/19 HO3-1 = UH/VH/WH; 14/17/20 VB3-1; 22/23/24 HIN1-3 = WH/VH/UH; 25 GND | FD6288 V1.6 str. 7 | OK, kanály vstup-výstup-fáze sedí na všech 4 |
| Q1-Q24 | 1-3 S, 4 G, 5 D; liché = horní (+BATT -> MOTOR), sudé = dolní (MOTOR -> GND) | BSC028N06LS3 rev. 2.2 str. 1 | OK |
| D1, D6 | pad 1 (K) +BATT / +BATT_IN, pad 2 GND | YTL SMF str. 1; KiCad pad 1 = K | OK |
| D2 | K = PH, A = GND | | OK |
| D7-D18 | K = VBx, A = +10V_DRV | JSCJ BAT46WS str. 1 | OK |
| D4, D5 | K = GND, A = rezistor | | OK |
| J1 | 1 +BATT, 2 GND, 3 DSH2, 4 DSH1, 5 DSH3, 6 DSH4, 7 CURR_SENSE, 8 ESC_TLM_ALL | pads.csv | OK (3/4 záměr) |
| J2 | 1 +BATT_IN, 2 GND, vrtání 3,75 mm, rozteč 12 mm | pads.csv | OK |

## Rozměry footprintů: PASS
| Díl | Deska | Výkres |
|---|---|---|
| U3 | SOT-23-5, rozteč 0,95, plošky 0,475-1,80 mm od osy | TSOT-23-5 419AE: e 0,95, E 2,80, L 0,40 |
| U4... | EP 3,45, rozteč 0,5 | EP 3,40-3,60, ST str. 122 |
| U5... | EP 2,70, plošky 0,27 x 0,83 | EP 2,55-2,80, L 0,3-0,5, str. 9; mezera ploška-EP 0,175 mm |
| Q | plošky 0,85 x 0,50, drain 4,55 x 4,41 | b 0,34-0,54, e 1,27, D2 4,20-4,40, str. 8 |
| U2 | 0,60 x 1,97, střed 2,47 | TI 0,60 x 1,55, střed 2,7 |
| L1 | 2,95 x 3,5, vnější 8,4, mezera 2,5 | Bourns: 3,5 / 8,4 / 2,5 |
| R4 | vnější 11,0, šířka 2,7, výška 5,6 (proud 4,2 + mezera 0,4 + sense 1,0) | Bourns 11,0 / 2,7 / 6,2; díl 5,2 +-0,3 leží celý na ploškách |
| D1 | vnější 4,2, mezera 1,6 | HE 3,5-3,8 |

Pasta pod EP u FD6288Q: samotný pad 25 vrstvu Paste nemá, pasta je ale nakreslena 4 polygony a v produkčních gerberech je u U5, U7, U10 i U12. Není to nález.

## Dimenzování pasivů: PASS
- Na +BATT (16,8 V, svod TVS 29,2 V): C1, C2, C3, C18-C78 všechny 50 V.
- +10V_DRV: C12/C13 a C26/C44/C62/C80 25 V, C6, C7 50 V. Bootstrap 470 nF 50 V. 3,3 V: 16 V a 50 V.
- R10 1,7 mA / 14 mW, R11 méně než 2 mW, BEMF 33k 8,6 mW při plném napětí, G-S 10k 10 mW; všechny 100 mW. EN U2: 16,8 x 68,1/400,1 = 2,86 V (max. 6 V).
- R4: 120 A = 2,9 W z 12 W. R5 100k: 20 mV/A, 120 A = 2,4 V.

## NEOVĚŘENO
- Živý sklad STM32G071KBU6N mimo JLCPCB/LCSC.
- Orientace pinu 1 J1 proti výkresu JST (PDF se nevykreslilo); vychází z knihovny KiCad. Zkontrolovat v náhledu JLCPCB.
- Elektrické tabulky BSC028N06NS přímo z datasheetu Infineon (hodnoty jsou z katalogu JLCPCB).
- Křivky kapacity proti DC napětí u MLCC; polarita LED proti výkresu výrobce; rotace v pásce (agent C).
- Oteplení U3 (235 st.C/W) a gate rezistorů patří agentovi A.

## Jak ověřit po opravě
Znovu dotázat všech 39 čísel a porovnat hodnotu, pouzdro a MPN s BOM; v JLCPCB BOM matcheru zkontrolovat u R7, R8, R27, R51, R75, R99, C8 zobrazenou hodnotu, ne jen zelené potvrzení.
