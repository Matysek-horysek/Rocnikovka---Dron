# A – napájení, silové cesty, proudy a teplo (Dron_ESC, audit v5)

Zdroj: aktuální deska (sha256 `944dba62...`, kopie `esc_copy5`), `data\`, datasheety v `HW\Dron_ESC\datasheets`.
Datasheet nového tranzistoru: Infineon BSC028N06NS, Rev. 2.6, 2024-05-11, https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsc028n06ns-datasheet-en.pdf
Čísla: `A_vypocty.csv`. Obrázky: `A_hustota_proudu.png`, `A_Q6_krcek.png`.
`pcb-toolkit.exe` není k dispozici, vše počítají vlastní skripty. Desku v4 jsem stejnými skripty spočítal znovu, takže sloupce v4 a v5 jsou srovnatelné.

## Závěr

- **P0: žádný. P1: žádný.**
- Úpravy z v4 fungují a nic nerozbily. Q7 a Q19 jsou vyřešené, R4 a U3 se zlepšily jen mírně.
- **Před objednáním doporučuji opravit A-14:** source tranzistoru Q6 (ESC1, fáze W) visí na GND jediným můstkem 0,5 mm. Chyba byla už ve v4, audit v4 ji přehlédl.
- Trvalý proud se nezměnil: zhruba 8 / 13 / 18 A na motor podle chlazení. 30–35 A na motor je jen krátká špička, řádově 5 s.
- Zapnout desku bez zapájených procesorů je podle zapojení bezpečné, s osazeným C14 a zdrojem s omezením proudu.

## Nálezy P2

### A-14 – P2, POTVRZENO, nově nalezeno: source Q6 je na GND připojený jen můstkem 0,5 mm
- **Místo:** Q6 (ESC1, dolní FET fáze W), B.Cu, mezi padem Q6.2 a prokovem (165,75; 46,16), x 165,7–166,2, y 45,5–45,9 mm.
- **Důkaz 1, geometrie:** Q6.1 a Q6.3 vedou jen do Q6.2 (můstky 0,5 mm). Z Q6.2 vede ke GND jediný můstek 0,5 mm. Je to tepelný můstek zóny `GND_B`.
- **Důkaz 2, srovnání:** ostatních 11 dolních FETů má u padů source 4 až 15 ručně kreslených tras GND 0,75 mm. Q6 nemá žádnou.
- **Důkaz 3, výpočet (síť 0,1 mm, 35 A):** řez y = 45,55–45,75 mm má na B.Cu šířku 0,5 mm a nese celých 35 A, tedy 2000 A/mm². Úbytek source–J2 je 64 mV, u Q4 47 mV, u Q2 46 mV. Sousední prokov vede 13,5 A, u Q4 nejvíc 7,6 A.
- **Dopad:** ztráta navíc asi 0,6 W v sepnutém stavu a o 0,5 mΩ větší odpor větve. Leptání ubere z 0,5 mm poměrně hodně. Závada jediného můstku odpojí celou fázi.
- **Pokus o povýšení na P1:** můstek je dlouhý jen asi 0,35 mm a na obou koncích ho chladí pad a prokov. Vychází ohřev 3–8 K při 35 A a 22–66 K při 100 A. Nepřepálí se, proto P2.
- **Oprava:** přes Q6.1–Q6.3 a prokovy (165,1–165,75; 46,16) nakreslit GND stejně jako u Q4, nebo dát těmto třem padům připojení zóny „Solid". Pak přeplnit zóny, pustit DRC a znovu vyexportovat `production\`.
- **Ověření:** v Gerberu B.Cu musí být u Q6 souvislá měď přes všechny tři pady. Výpočet má dát jako u Q4.

### A-15 – P2, RIZIKO: nové prokovy v padech Q7 a Q19 potřebují zaplnění
- **Místo:** Q7.5, 6 prokovů na y = 44,05 mm; Q19.5, 4 prokovy na y = 68,55 mm, vše F.Cu.
- **Důkaz:** díra 0,3 mm, výplň ani zátka nejsou v souboru desky nastavené. Část prokovů leží přímo v otvorech pasty. Objem 6 děr je asi 0,68 mm³. Pájky z pasty na drainu je asi 0,63 mm³ (šablona 0,12 mm a 50 % kovu jsou předpoklad).
- **Dopad:** bez zaplnění může pájka odtéct do děr a pad drainu bude špatně připájený.
- **Pokus o vyvrácení:** `HW\AUDIT_TODO.md:26` volbu „Epoxy Filled & Capped" už předepisuje. Stejné prokovy mají i Q3, Q9, Q15 a Q21. Riziko platí, jen když se volba při objednávce zapomene.
- **Oprava:** v objednávce zvolit **Epoxy Filled & Capped**. JLCPCB ji u 6 vrstev uvádí zdarma (https://jlcpcb.com/news/free-via-in-pad-6-20-layer-pcbs-pofv), podmínky ověřit v kalkulaci.

### A-03 – P2, RIZIKO, trvá: trvalý proud omezuje teplo
Model: 4 motory, plný plyn, okolí 25 °C, Rds(on) typ. podle nového datasheetu (2,3 mΩ při 25 °C, 3,2 mΩ při 100 °C).

| Chlazení obou stran | Proud na motor | Pouzdro FET | R4 | v4 (FET / R4) |
|---|---|---|---|---|
| h = 10, klid | 8 A | 83 °C | 85 °C | 84 / 87 °C |
| h = 25, slabý ofuk | 13 A | 86 °C | 92 °C | 87 / 95 °C |
| h = 50, proud od vrtulí | 18 A | 88 °C | 99 °C | 90 / 103 °C |
| h = 50 | 25 A | asi 175 °C, nepřípustné | asi 198 °C | 185 / 213 °C |

- Start ze 40 °C, h = 25: R4 dosáhne 130 °C asi za 21 s při 100 A, za 10 s při 120 A a za 5 s při 140 A (v4: 18 / 8 / 4 s).
- Poslední řádek tabulky a tyto časy jsou ještě s Rds(on) starého typu, s novým budou o několik procent horší.
- Spínací ztráty klesly. Při 12 A na motor a h = 25 je pouzdro FET 92 °C na 24 kHz a 111 °C na 48 kHz (v4: 110 / 143 °C). 24 kHz zůstává lepší volba.
- **Oprava:** v dokumentaci uvést trvalý proud a špičku zvlášť, zapnout v AM32 teplotní limit, zajistit ofuk.

### A-01 – P2, ČÁSTEČNĚ: proud u R4 jde stále jen přes B.Cu
- **Důkaz:** řez x = 200,7–201 mm: B.Cu 8,0 mm nese 120 A ze 120 A, tedy 430 A/mm². To dává délka padu, prokovy vedle něj to změnit nemohou.
- Zlepšení: místní maximum u R4.1 20,6 -> 17,9 A/mm, u R4.4 18,4 -> 15,6 A/mm. Nejzatíženější prokov u R4.4 13,4 -> 9,8 A. Cíl z v4 (pod 10 A/mm) splněný není.
- **Doporučení:** pro prototyp nechat a hlídat teplotu R4. Další zlepšení by přinesla jen silnější vnější měď nebo pocínovaný pás mezi padem a prokovy.

### A-05 – P2, ČÁSTEČNĚ: LDO U3 je stále na hraně
- **Důkaz:** nejbližší GND prokov (129,15; 61,35) je teď 1,2 mm od středu U3.2, ve v4 nebyl žádný do 2,2 mm. Pad ale drží na GND jen můstek 0,5 mm. Pin 4 zůstal nezapojený.
- Model: pad U3.2 je o 5 K chladnější (např. 116 -> 111 °C při 13 A na motor, h = 25).
- Výpočet z datasheetu: 6,7 V × 42 mA × 235 °C/W + 60 °C = 126 °C, doporučený limit je 125 °C. Odběr 42 mA je odhad.
- **Oprava:** spojit U3.4 s GND (NCP718 to dovoluje, tabulka vývodů). Jinak změřit teplotu U3 při oživení se všemi čtyřmi procesory.

### A-07 – P2, OTEVŘENO: napájení přes AUX 10 V nabije celou desku i FC
- **Místo:** TP6 / TP3 (`+10V_DRV`) -> L1 -> U2.8 -> vnitřní dioda horního MOSFETu U2 -> `+BATT` -> R4 -> C14 a J1.1. Závěr je ze zapojení, neměřený.
- **Důkaz:** `HW\kontrola_pred_objednanim.md:86` tuto cestu stále nabízí a varuje jen před záměnou s TP9.
- **Oprava:** napájet přes J2. Do návodu doplnit: přes AUX jen s limitem 0,3–0,5 A a s odpojeným FC.

### A-04 – P2, ČÁSTEČNĚ: C14 má hodnotu, ale ne konkrétní typ
- Ve schématu, netlistu i na desce je teď `1000uF 35V Low-ESR`. Napětí je správné: 25 V nestačí, protože TVS svírá až na 29,2 V.
- Zvlnění na C14 od jednoho motoru: 3,5 A rms při 8 A, 6–7 A rms při 15 A, 14–16 A rms při 35 A (ESR 18–40 mΩ, baterie 15 mΩ + 400 nH jsou předpoklady). Běžný typ 12,5×20 mm má zhruba 2–3 A. Při delším tahu se bude přehřívat.
- Připojení baterie: špička řádu stovek ampér a jiskra na konektoru. První připojení proto přes laboratorní zdroj nebo odpor.
- `kontrola_pred_objednanim.md:38` stále uvádí „aspoň 25 V (lépe 35 V)".
- **Oprava:** vybrat typ 35 V, 105 °C, ESR do 25 mΩ, zvlnění aspoň 2,5 A, průměr 12,5 mm, rozteč 5 mm. Text v dokumentu opravit.

### A-08 – P2, trvá: měření malých proudů je nepřesné
- Offset INA139 ±0,2 mV typ. / ±1,5 mV max. dělá s 0,2 mΩ chybu ±1 A typ. / ±7,5 A max. Hardware se nezměnil, je to vlastnost zapojení. Kalibrovat `ibata_offset`.

## P3
- **A-16:** Q19 má 4 prokovy místo 6, mezeru vynucuje trasa `/ESC4/MOTOR_W` na In3. F.Cu ostrůvek Q19 už s ostatní +BATT na F.Cu spojený není, takže celý proud jde těmito prokovy. Při 35 A vedou 7,4–10,0 A (Q21 nejvíc 5,1 A). Ohřev prokovu vychází asi 1 K, to stačí.
- **A-17:** blokovací kondenzátory u VDD se posunuly o 0,2–0,3 mm dál (tabulka níže). Elektricky zanedbatelné. U U6, U9 a U11 je 100 nF dál než 4,7 µF, bylo to tak i ve v4.
- **A-18:** hradlo Q20 má 17,7 mm místo 11,0 mm a 2 prokovy. Odpor 10 Ω tuto indukčnost dobře tlumí.
- **A-19:** `kontrola_pred_objednanim.md:46` a složka `datasheets\` stále mluví o BSC028N06LS3. Doplnit datasheet BSC028N06NS.
- Beze změny z v4: A-09 (C1 a C2 dál od U2.2), A-10 (UVLO U2 nechrání baterii), A-11 (24× 10 µF je X5R), A-12 (málo prokovů pod EP), A-13 (konektor baterie). A-09 až A-13 jsem znovu podrobně nezkoumal.

## Nálezy v4 – stav

| Nález | Stav | v4 -> v5 (stejný výpočet) |
|---|---|---|
| A-01 R4 | ČÁSTEČNĚ | J2–R4 368 -> 349 µΩ, 5,3 -> 5,0 W; hustota u R4.1 −13 %, u R4.4 −15 % |
| A-02 Q7, Q19 | OPRAVENO | sám při 30 A: Q7 44,5 -> 12,2 mV, Q19 54,6 -> 22,5 mV; ztráta `+BATT` ve stavu U 8,1 -> 6,0 W |
| A-03 trvalý proud | OTEVŘENO | R4 o 2–4 K chladnější, meze stejné |
| A-04 C14 | ČÁSTEČNĚ | napětí a typ doplněné, konkrétní díl a zvlnění ne |
| A-05 U3 | ČÁSTEČNĚ | prokovy ano, pin 4 ne; pad o 5 K chladnější |
| A-06 dead-time | OPRAVENO výměnou FETu | vypnutí 84 ns typ. / asi 154 ns max. místo 330 / 440 ns |
| A-07 AUX | OTEVŘENO | návod se nezměnil |
| A-08 INA139 | OTEVŘENO | vlastnost zapojení, řeší kalibrace |

## Nerozbily úpravy něco?

- **Sítě nových prokovů:** zkontroloval jsem všech 115 na všech 6 vrstvách. Žádný neleží v mědi cizí sítě. +BATT prokovy jsou spojené na F/In3/In4, u R4 a Q19 i na B; +BATT_IN na F/In2/In3/B; GND na F/In1/In2/In3/B.
- **DRC:** 0 chyb a 0 nespojených v uložených i přeplněných zónách. S pravidly v4 jen 63 varování (46× trasa mimo střed prokovu, 17× odlišný footprint z knihovny).
- **Díry v zónách:** GND na In1 klesla o 11 mm², na In2 o 10 mm². Úbytek GND stoupl nejvýš o 1 mV, ztráta 8,99 -> 9,06 W ve stavu U.
- **Fázové zóny:** ESC4 U dolní FET–pad 315 -> 320 µΩ (+2 %). ESC2 U beze změny, 341 µΩ. Ostatní fáze stejné.
- **Výrobní data:** měděné Gerbery všech 6 vrstev v `production\` jsou shodné s novým exportem.

## Silová cesta (20 °C, 35 µm, 120 A)

| Úsek | Úbytek | Ztráta | v4 |
|---|---|---|---|
| J2 -> R4 | 42 mV | 5,0 W | 44 mV, 5,3 W |
| R4 | 24 mV | 2,9 W | stejné |
| R4 -> horní FETy | 15–68 mV | 4,8–6,0 W | 17–75 mV, 5,1–8,1 W |
| horní FET -> motorový pad (35 A) | 157–253 µΩ | 0,19–0,31 W | stejné |
| dolní FET -> motorový pad (35 A) | 312–387 µΩ | 0,38–0,47 W | stejné |
| dolní FETy -> J2 | 32–99 mV, nejvíc Q6 | 8,0–9,1 W | 32–98 mV, 7,9–9,0 W |

Nejzatíženější prokovy při 120 A: GND u Q6 13,4 A, GND (202,25; 73,25) 12,1 A, +BATT u R4.4 9,9 A.

## Přetrasované cesty

| Síť | v4 -> v5 | Poznámka |
|---|---|---|
| Net-(Q20-G) | 11,0 -> 17,7 mm, 0 -> 2 prokovy | souběh s MOTOR_U klesl 5,0 -> 1,1 mm; pod F.Cu je GND, pod B.Cu +BATT |
| GATE_UL ESC4 | 52,5 -> 51,1 mm, 5 prokovů | nejdelší z kontrolovaných hradlových cest, z toho 30 mm na In3 nad +BATT |
| GATE_WH ESC4 | 26,4 -> 26,6 mm | souběh jen s GATE_VH 6,4 mm |
| GATE_VH ESC4 | 27,5 mm, beze změny | více +BATT pod trasou |
| BEMF_W ESC1 | 8,6 -> 8,7 mm | celá nad GND, 4 mm vedle GATE_UH |
| BEMF_U ESC3 | 27,2 -> 26,9 mm | bez souběhu se spínanými uzly |
| BEMF_V ESC3 | 22,2 -> 22,7 mm | bez souběhu, In2 mezi GND vrstvami |

Zpětná cesta GATE_UL a B.Cu části hradla Q20 jde přes rovinu +BATT, kterou s GND spojují keramiky u FETů. Pro tyto rychlosti to stačí.

| VDD (pin 4) | 100 nF v4 -> v5 | 4,7 µF v4 -> v5 |
|---|---|---|
| U4 | C17 1,6 -> 1,8 mm | C16 3,1 -> 3,4 mm |
| U6 | C35 3,1 -> 3,4 mm | C34 1,5 -> 1,8 mm |
| U9 | C53 3,1 -> 3,1 mm | C52 1,9 -> 2,1 mm |
| U11 | C71 3,1 -> 3,3 mm | C70 1,6 -> 1,8 mm |

## Kontrola proti datasheetům

- **U2:** výstup 10,0 V (115k/10k). UVLO 7,0 V zapnutí, 6,0 V vypnutí. Přechod 16 kHz a fázová rezerva 67° při 60 µF; 24 kHz a 61° při 40 µF. Limit TI je 25 kHz. Maximální střída 91 % znamená, že pod asi 11 V na vstupu začne 10 V klesat, budičům to nevadí.
- **Odběr z 10 V:** hradla teď jen 7 mA při 24 kHz a 14 mA při 48 kHz (dřív 51 mA). Celkem asi 60 mA, L1 i D2 mají velkou rezervu.
- **U3:** stabilní s keramikou od 1 µF, na desce je C9 1 µF a 4× 4,7 µF. Tepelně viz A-05.
- **Bootstrap:** 470 nF, pokles 0,08 V na sepnutí (0,10 V max.). VBS asi 9,5 V, UVLO nejvýš 5,0 V.
- **VCC FD6288Q:** 10 V, rozsah 5–20 V. Práh BSC028N06NS je 2,1–3,3 V, 10 V ho plně otevře.
- **G–S odpory:** 10 kΩ u všech 24 FETů, hradlové 10 Ω také.
- **Dead-time:** budič má vlastní 100 ns min. / 200 ns typ. a blokuje současné sepnutí. Target `AORC_PD_G071` v AM32 má `DEAD_TIME 60`, tedy 0,94 µs při 64 MHz. Rezerva je velká. `DEAD_TIME` přesto nesnižovat bez měření.
- **TVS:** D1 a D6 svírají na 29,2 V. U2 má absolutní limit 30 V, rezerva jen 0,8 V. FET 60 V, MLCC 50 V a INA139 40 V jsou v pořádku.
- **INA139 + R4:** 20 mV/A, 2,4 V při 120 A. Polarita i Kelvinovo zapojení sedí.

## Zapnutí desky bez procesorů

**Podle zapojení a datasheetu je to bezpečné.**
- Všechny vstupy HIN a LIN mají uvnitř FD6288Q pull-down 140–260 kΩ (tabulka 3-3, RIN). Logika je neinvertovaná, takže volný vstup znamená LO = HO = 0.
- Na sítích `IN_xx` není nic jiného než procesor a budič, tedy žádný pull-up.
- Než naběhne 10 V, drží hradla zavřená odpory 10 kΩ.
- **Na motorových ploškách naměříš asi 3 V, nejvýš 5 V.** Není to závada, je to klidový proud budiče (180–270 µA) přes děliče BEMF.
- U3 je skoro bez zátěže, jeho teplota v tomto testu nic neříká.

**Postup:**
1. Zapájet J2 a C14 (pozor na polaritu). Bez C14 nezapínat.
2. Bez napětí změřit odpor +BATT, +10 V a +3,3 V proti GND, žádný zkrat.
3. Laboratorní zdroj 12–16 V, limit 0,2–0,3 A, do J2. FC a motory odpojené. Změřit 10 V a 3,3 V.
4. Odpojit a **počkat, až C14 klesne k 0 V**. Teprve pak pájet procesory.
5. Po zapájení znovu změřit zkraty, hlavně pin 4 (VDD) proti pinu 5 (GND) a sousední vývody 14–15, 17–18, 22–23, 23–24.

Sousední vývody procesoru nikdy nejsou horní a dolní vstup téže fáze, takže jeden můstek z cínu sám průraz větve nezpůsobí. Můstek 23–24 (`IN_WH`–SWDIO) by ale mohl při programování otevřít horní FET fáze W. Motory proto nech odpojené.

## Limity modelu
- Měď: síť 0,2 mm (Q6 ověřeno i na 0,1 mm), 6 vrstev po 35 µm, pokovení 20 µm, 20 °C. Hustoty jsou průměr v okně 1 mm.
- V modelu se sousední mezikruží prokovů na nezapojených vrstvách dotýkají, takže tudy teče zdánlivě do 3 A. Vliv na úbytky je malý.
- Teplo: síť 0,4 mm, stejné h na celé ploše, bez FC nad deskou. Odhad přesnosti ±30 %, měřením neověřeno.

## NEOVĚŘENO
- Skutečný odběr procesorů s AM32 a teplota U3: chybí měření.
- ESR a zvlnění C14: konkrétní typ není vybraný.
- Kapacita MLCC pod napětím: použil jsem odhad.
- Tloušťka mědi a pokovení u JLCPCB: záleží na výrobě.
- Překmity na fázích a na PH, skutečné vypínací časy: jen osciloskopem.
- Zpětné napájení přes AUX a napětí 3–5 V na fázích: odvozeno ze zapojení, neměřeno.
- Brzdění motorem s odpojenou baterií.
