# A – napájení, silové cesty, proudy a teplo (Dron_ESC, audit v4)

Zdroj: aktuální deska (kopie `esc_copy`), `data\reexport\netlist.net`, `data\pads.csv`, `data\vias.csv`, datasheety v `HW\Dron_ESC\datasheets`.
Výpočty se vzorci a vstupy: `A_vypocty.csv`. Mapa hustoty proudu: `A_hustota_proudu.png`.
`pcb-toolkit.exe` není k dispozici, vše je počítané vlastními skripty.

## Závěr

- **P0: žádný. P1: žádný.** Zapojení napájení, buzení i měření proudu je správné.
- **4× 30–35 A (120–140 A) deska trvale neunese.** Jako krátká špička ano, řádově do 5 s.
- **Trvale podle modelu:** asi 8 A na motor bez proudění vzduchu, asi 13 A se slabým ofukem, asi 18 A v proudu od vrtulí (4 motory zároveň, okolí 25 °C, plný plyn). Při částečném plynu je to méně kvůli spínacím ztrátám.
- Před objednáním se vyplatí opravit dvě úzká místa v mědi (A-01, A-02). Nejsou to chyby, které by desku znefunkčnily.

## Nálezy P2

### A-01 – P2, POTVRZENO (výpočtem): celý proud jde u bočníku R4 jen přes B.Cu
- **Místo:** R4.1 (`+BATT_IN`, x 200,65–201,5 mm, y 52–56) a R4.4 (`+BATT`, x 188,8–189,6 mm), B.Cu.
- **Důkaz:** řez x = 200,7 mm: B.Cu nese 120 A z 120 A, šířka 8,0 mm × 35 µm, tedy 430 A/mm². Místně 15–21 A/mm. V padech R4.1 a R4.4 není žádný prokov, do 1 mm od nich je 6 a 8. Nejzatíženější prokov u R4.4 (188,82; 55,90) vede 13,4 A, u R4.1 (201,50; 55,20) 7,7 A.
- **Dopad:** nejteplejší místo desky. Při 120 A z 40 °C dosáhne asi 130 °C za 8 s, při 100 A za 18 s, při 140 A za 4 s.
- **Pokus o vyvrácení:** samotné prokovy nevadí, krátký válec mezi B.Cu a In4 se při 13 A ohřeje o méně než 0,1 K. Bočník má 12 W při 70 °C na svorce a ztrácí 2,9 W. Problém je tedy jen ohřev při delším zatížení, proto ne P1.
- **Oprava:** prokovy posunout až k hraně padů a přidat je i nad a pod pad, tam kde jsou zóny. Další možností je vnější měď 2 oz (nabídku JLCPCB pro 6 vrstev jsem neověřoval) nebo odkrytá maska a pocínování pásu mezi padem a prokovy.
- **Ověření:** znovu spočítat řez, cíl pod 10 A/mm. Na desce termokamera.

### A-02 – P2, POTVRZENO: drainy Q7 a Q19 napájí jen úzký krček na F.Cu
- **Místo:** `+BATT`, F.Cu. Q7 (ESC2 U): krček 2,0 mm u (183,3; 48,2). Q19 (ESC4 U): krček 2,2 mm u (182,9; 66,4).
- **Důkaz:** krčkem jde celých 30 A, protože u drainu není žádný prokov `+BATT`. Q3, Q9, Q15 a Q21 mají v padu drainu 6 prokovů. Úbytek od R4 při 30 A do jednoho tranzistoru: Q7 44,5 mV, Q19 54,6 mV, ale Q9 11,5 mV a Q21 18,0 mV. Při 35 A je v krčku asi 500 A/mm².
- **Dopad:** ztráta navíc řádově 1 W při trvale sepnutém tranzistoru, nerovnoměrný ohřev. Funkci to neohrozí.
- **Oprava:** přidat ke Q7 a Q19 stejnou řadu 6 prokovů jako u Q9 a Q21. U Q9 leží na y = 44,05 mm, u Q7 by to bylo x asi 182,8–186,2 mm. Stejně pomůže u Q1, Q5, Q11, Q13, Q17 a Q23. Ověřit DRC, na In2/In3 tam mohou vést signály.
- **Poznámka:** prokovy v padu bez zaplnění mohou odsát pájku (oblast agentů B a C).

### A-03 – P2, RIZIKO: trvalý proud omezuje teplo
- **Ztráty při 4× 30 A, plný plyn:** měď asi 22 W při 20 °C (`+BATT_IN` 5,3 W, `+BATT` 5–8 W, GND 8–9 W, fáze asi 2 W), bočník 2,9 W, tranzistory asi 22 W při 100 °C. Celkem asi 46 W na začátku a s teplotou roste.
- **Ustálený stav (model, okolí 25 °C, 4 motory, plný plyn):**

| Chlazení (obě strany) | Proud na motor | Celkem | Pouzdro FET | R4 |
|---|---|---|---|---|
| h = 10, klid | 8 A | 32 A | 84 °C | 87 °C |
| h = 25, slabý ofuk | 13 A | 52 A | 87 °C | 95 °C |
| h = 50, proud od vrtulí | 18 A | 72 A | 90 °C | 103 °C |
| h = 50 | 25 A | 100 A | 185 °C, nepřípustné | 213 °C |

- Spínací ztráty přidají při 15 A na motor asi 1,1 W při 24 kHz a 2,2 W při 48 kHz. Při 12 A na motor a h = 25 to zvedne pouzdro FET ze 77 na 110 °C (24 kHz) nebo 143 °C (48 kHz). **Používat 24 kHz.**
- **Oprava:** do dokumentace uvést trvalý proud a špičku zvlášť, zapnout v AM32 teplotní limit, zajistit ofuk.

### A-04 – P2, POTVRZENO: C14 nemá určené napětí ani typ
- **Důkaz:** ve schématu i v netlistu je jen `1000uF`, v BOM C14 není (pájí se ručně). Tedy nikde není napsané, co koupit.
- **Požadavek:** **35 V, low-ESR, 105 °C, průměr 12,5 mm, rozteč 5 mm.** TVS drží napětí až na 29,2 V, takže 25 V nestačí a 16 V typ by byl zničen už plnou baterií.
- **Zvlnění:** jeden motor s 15 A a střídou 50 % dá do C14 asi 6 A rms, 35 A asi 15 A rms. Běžný typ 12,5×20 mm má zhruba 2–3 A. Při dlouhém tahu se bude přehřívat.
- **Oprava:** doplnit hodnotu do schématu a seznamu ručně pájených dílů. Zvážit druhý kondenzátor 470–1000 µF / 35 V přímo na přívodu.
- Desku nikdy nepřipojovat k baterii bez C14.

### A-05 – P2, RIZIKO: LDO U3 je tepelně na hraně
- **Důkaz:** ztráta (10 − 3,3) V × asi 42 mA = 0,28 W. RthJA je 235 °C/W (NCP718, tab. 3), při 60 °C v okolí tedy Tj asi 126 °C. Doporučený limit je 125 °C, vypnutí 165 °C. U3.2 (GND) nemá prokov do 1 mm, pin 4 není na GND.
- **Dopad:** výpadek `+3V3_ESC` by vypnul všechny čtyři ESC najednou.
- **Oprava:** u U3.2 přidat 2–4 prokovy na GND a pin 4 spojit s GND (datasheet to dovoluje). Bez úpravy desky změřit teplotu U3 při prvním oživení.

### A-06 – P2, RIZIKO: vypínání FETů je delší než dead-time budiče
- **Důkaz:** vypnutí trvá asi 330 ns (Qg 132 nC, 10 Ω + budič + Rg), u kusu s Qg 175 nC asi 440 ns. FD6288Q má vlastní dead-time 200 ns typ., 100 ns min.
- **Dopad:** bez dead-time ve firmwaru hrozí průraz větve.
- **Stav:** target `AORC_PD_G071` má v AM32 `DEAD_TIME 60`, při 64 MHz 0,94 µs, a to stačí. Vlastní target v repozitáři zatím není.
- **Oprava:** `DEAD_TIME` nesnižovat pod 60. Ověřit osciloskopem na 1–2 A.

### A-07 – P2, RIZIKO: napájení přes AUX_+10V zpětně nabije celou desku
- **Místo:** TP6 (`+10V_DRV`) → L1 → U2.8 (PH) → vnitřní tranzistor U2 → `+BATT`.
- **Důkaz:** `HW\kontrola_pred_objednanim.md` doporučuje programovat s 10–12 V do AUX. Horní MOSFET v TPS54331 má diodu z PH do VIN, takže se nabíjí C14 (1000 µF) a napětí je i na J1 pin 1, tedy na FC. Závěr je ze zapojení, neměřený.
- **Oprava:** napájet přes J2. Pokud přes AUX, tak ze zdroje s omezením na 0,3–0,5 A a s odpojeným FC.

### A-08 – P2, POTVRZENO: měření malých proudů je nepřesné
- **Důkaz:** offset INA139 je ±0,2 mV typ. a ±1,5 mV max. (str. 6). S 0,2 mΩ to dělá ±1 A typ. a ±7,5 A max.
- **Oprava:** v Betaflightu zkalibrovat `ibata_offset` bez zátěže a měřítko podle klešťového ampérmetru.

## P3
- **A-09:** C1 a C2 jsou od U2.2 vzdálené asi 7,6 a 4,9 mm, u pinu je blíž jen C3 10 nF (2,6 mm). Zkontrolovat překmit na PH, limit je 30 V.
- **A-10:** UVLO U2 zapíná při 7,0 V a vypíná při 6,0 V. Baterii 4S nechrání, to musí hlídat FC nebo AM32.
- **A-11:** 24× 10 µF je X5R (do 85 °C) hned vedle FETů. Další důvod držet desku pod 85 °C.
- **A-12:** EP pad U4, U9 a U10 má 1 prokov na GND, U11, U5 a U7 mají 2, U12 má 3 a U6 má 6. Při těchto ztrátách to stačí.
- **A-13:** J2 má otvor 3,0 mm. Pro 100 A použít co nejkratší vodič. Zatížitelnost konektoru baterie ověřit u výrobce, XT60 je pro 100–120 A pravděpodobně málo (neověřeno).

## PASS s důkazem

**Zdroje**
- U2: Vout 10,00 V (9,65–10,35 V), soft-start 4 ms, EN 5,2 V při 29,2 V (limit 6 V).
- Kompenzace: přechod 10–24 kHz, fázová rezerva 61–70° pro Cout 94–40 µF. Limit TI je 25 kHz.
- L1: odběr asi 0,1 A, zvlnění 0,32 A, Isat 3,5 A, Irms 2 A. D2: 40 V, 3 A.
- U3: vstup 10 V, limit 24 V.

**Ochrany**
- D6 a D1: 18 V pracovních, clamp 29,2 V při 51,4 A a 6,8 A. FET 60 V, MLCC 50 V a INA139 40 V mají rezervu. U2 má absolutní limit 30 V, rezerva je jen 0,8 V.

**Měření proudu**
- U1.3 (VIN+) jde na R4.2 (strana baterie), U1.4 (VIN−) na R4.3. Polarita sedí.
- Měřicí trasy začínají na samostatných padech R4.2 a R4.3 a nevedou silový proud, Kelvin je tedy v pořádku.
- 20 mV/A: 2,00 V při 100 A, 2,40 V při 120 A, plný rozsah FC 165 A.
- D3 je DNP a není v BOM, takže svod TVS výstup 100 kΩ nekazí.

**Buzení**
- 12 bootstrap diod je zapojeno správně (anoda `+10V_DRV`, katoda VB).
- C_BS 470 nF: pokles 0,28 V na sepnutí (0,37 V max), VBS asi 9,5 V, UVLO max. 5,0 V při náběhu a 4,7 V při poklesu.
- Při 100 % střídě klesá VBS asi 3 V/ms, hlavně kvůli 10 kΩ mezi G a S. Do UVLO zbývá asi 1,5 ms. Při 100 000 eRPM je horní FET sepnutý jen 0,2 ms. Stojící motor na 100 % nenapájet.
- Všech 24 FETů má gate rezistor 10 Ω a pull-down 10 kΩ.

**Silová měď (20 °C, 35 µm)**

| Úsek | Odpor / úbytek | Ztráta |
|---|---|---|
| J2 → R4 (F + In2 + In3 + B, 4× asi 10 mm) | 368 µΩ, 44 mV při 120 A | 5,3 W |
| R4 → horní FETy | 17–75 mV při 120 A | 5,1–8,1 W |
| dolní FETy → J2 | 32–98 mV při 120 A | 7,9–9,0 W |
| horní FET → motorový pad | 157–253 µΩ | 0,19–0,31 W při 35 A |
| dolní FET → motorový pad (23–25 prokovů) | 312–387 µΩ | 0,38–0,47 W při 35 A |

- Nejvíc zatížený prokov fáze vede 4,6 A. Dřívější výtka „málo prokovů na fázích“ už neplatí.
- `+BATT` pro ESC1 a ESC3 vede jen In4, šířka asi 42 mm (řez x = 175), 60 A. To je v pořádku.

## Doporučení pro první test
1. Laboratorní zdroj 12–16 V s omezením 0,5–1 A do J2, s osazeným C14, bez motorů. Změřit 10 V, 3,3 V a teplotu U3.
2. Jeden motor bez vrtule, limit 2–3 A. Osciloskopem zkontrolovat dead-time a překmity na fázi.
3. Jeden motor s vrtulí do **10 A, 30 s**, s ofukem a termokamerou na R4, Q7 a Q19.
4. Čtyři motory do **40 A celkem**, s ofukem. Pokračovat, jen když FET i R4 zůstanou pod 90 °C.
5. Špičky 100–120 A až potom, nejvýš **5 s**, s chladnutím mezi pokusy.

## Limity modelu
- Měď: odporová síť 0,2 mm, 6 vrstev po 35 µm, pokovení prokovů 20 µm, 20 °C. Při mřížce 0,1 mm vyšlo `+BATT_IN` 381 µΩ místo 368 µΩ. Pady FETů, bočníku a motorů jsou brané jako ekvipotenciální. Při 80 °C je odpor mědi o 23 % vyšší.
- Teplo: síť 0,4 mm, stejné h na celé ploše, bez krytí FC a bez chlazení přes vodiče. Rds(on) typické podle obr. 9. Odhaduji přesnost asi ±30 %, model nebyl ověřen měřením.
- Rozložení proudu: v každém ESC vede vždy jeden horní a jeden dolní FET.

## NEOVĚŘENO
- Skutečné DC bias křivky MLCC. Použil jsem odhad 4,3 µF na kus 10 µF a rozsah 40–94 µF pro C12 + C13.
- Skutečný odběr čtyř MCU s AM32. Datasheet dává 6,3–7,7 mA pro jádro, periferie jsou odhad.
- Skutečná tloušťka mědi a pokovení u JLCPCB.
- ESR konkrétního C14 a impedance baterie a přívodů (25 mΩ, 15 mΩ a 400 nH jsou předpoklady).
- Překmity na fázích a PH, vypínací časy FETů. Lze ověřit jen osciloskopem.
- Průběh při regenerativním brzdění s odpojenou baterií.

## Poznámka pro agenta D
`SW\Betaflight\src\config\configs\HORNET_KM_F405\config.h`, řádek 147: `DEFAULT_CURRENT_METER_SCALE 250` platí pro starý bočník 0,25 mΩ. Pro 0,2 mΩ má být **200**. S hodnotou 250 bude FC ukazovat jen 80 % skutečného proudu.
