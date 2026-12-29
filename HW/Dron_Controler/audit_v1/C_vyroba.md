# Audit ovladače v1, část C: výrobní data, osazení a mechanika

**Závěr: holou desku JLCPCB vyrobí, ale před objednáním opravit potisk u J4 a vyřešit joysticky.** P0: 0, P1: 2, P2: 4, P3: 9.

Souřadnice jsou v mm podle KiCadu (Y dolů). Měřeno vlastními skripty nad Gerbery z `production` a nad kopií desky, `pcb-toolkit` není k dispozici. Nic se neměnilo.

Přílohy: `C_osazeni_checklist.csv`, `C_vrch_pin1.png`, `C_spodek_pin1.png` (obrázky kreslené z Gerberů v `production` a zkontrolované pohledem).

## 1. Nálezy

### OC-01 | P1 | POTVRZENO | Objednané joysticky FJ08K-S nesedí do děr U7 a U8
- **Místo:** U7 (97,5; 48,1), U8 (187,5; 48,1), footprint `XDCR_COM-09032`. BOM: "COM-09032 (FJ08K-S)", odkaz na LaskaKit, "objednáno".
- **Důkaz:** [datasheet FJ08K](https://www.laskakit.cz/user/related_files/fj08k-2017-02-07-07-29-33.pdf), str. 75, a fotka na [stránce prodejce](https://www.laskakit.cz/fj08k-s-joystick-s-tlacitkem-10k/) ukazují plochý typ.

| | FJ08K-S | Deska |
|---|---|---|
| Rozteč vývodů potenciometru | 2,0 mm | 2,54 mm |
| Vzdálenost řady od středu | 8,6 mm | 10,16 mm |
| Tlačítko | 2 vývody v rohu | 4 vývody nad joystickem |
| Uchycení | 2 kolíky, díry 1,5 mm | 4 kotvy, díry 1,4 mm |

- **Dopad:** joysticky nejdou zapájet a bez nich ovladač neřídí.
- **Pokus o vyvrácení:** deska sama je v pořádku pro díl COM-09032, proto P1 a ne P0. Kdyby už doma ležel jiný joystick než ten z odkazu, nález odpadá.
- **Oprava:** koupit COM-09032 nebo prokazatelně stejný typ (desku neměnit), nebo předělat footprint na FJ08K-S a znovu exportovat.
- **Ověření:** vytisknout desku 1:1 a přiložit skutečný díl.
- Footprint proti dílu posuzuje i část B; počítat jako jeden nález.

### OC-02 | P1 | POTVRZENO | Potisk u programovacího konektoru J4 je posunutý o jeden pin
- **Místo:** J4 (112,2; 82,9 až 93,1), F.Silkscreen, texty vlevo a vpravo od lišty. Stejně je to v `production` (Gerber `F_Silkscreen.gto`).
- **Důkaz:**

| Pin | Y padu | Skutečná síť | Popisek vedle pinu (Y středu) |
|---|---|---|---|
| 1 (čtverec) | 82,92 | +3V3 | **SWCLK** (82,8) |
| 2 | 85,46 | SWCLK | **GND** (85,4) |
| 3 | 88,00 | GND | **SWDIO** (88,0) |
| 4 | 90,54 | SWDIO | **NRST** (90,7) |
| 5 | 93,08 | NRST | bez popisku |

  Text `3V3` je až u R25 (102,8; 79,9), 10 mm od pinu 1.
- **Dopad:** kdo zapojí ST-Link podle potisku, desku nenaprogramuje. Výstup SWCLK z ST-Linku přijde na +3V3 a jeho GND na SWCLK, takže se může poškodit programátor nebo vstup MCU.
- **Pokus o vyvrácení:** zapojení v mědi je správné a podle schématu programovat jde. Popisky ale sedí na špatné piny s odchylkou jen 0 až 0,2 mm, takže je nejde číst jinak.
- **Oprava:** posunout všech pět textů dolů o 2,54 mm (3V3 k pinu 1) a znovu exportovat. Bez opravy: řídit se jen `C_vrch_pin1.png`.
- **Ověření:** náhled F.Silkscreen proti síti padů J4.

### OC-03 | P2 | POTVRZENO | U1 a U4 nejdou spolehlivě zapájet jen páječkou
- **Místo:** U1 (168,05; 70,85) a U4 (149,3; 71,9), obě na straně B.
- **Důkaz:** pady vyčnívají zpod pouzdra jen 0,375 mm (U1) a 0,2 mm (U4), rozteč je 0,5 mm. Střední plochy jsou celé pod pouzdrem. U4 má výkonovou zem PGND jen na střední ploše (datasheet TPS63021 str. 4), bez jejího zapájení měnič 3,3 V nemá zem.
- **Dopad:** nefunkční nebo nestabilní napájení, chybu není vidět.
- **Pokus o vyvrácení P1:** footprinty jsou použitelné a obě pouzdra jsou na stejné straně, takže stačí jedna šablona a horká deska.
- **Oprava:** objednat šablonu pro stranu B (0,10 až 0,12 mm) a začít stranou B, dokud je F prázdná a deska leží rovně. Postup je v části 4.
- **Ověření:** před připojením baterie změřit zkraty na V_BUS, OUT, V_BAT a +3V3, pak 3,3 V se zdrojem s omezením proudu.

### OC-04 | P2 | RIZIKO | Otevřené prokovy pod U1 a U4 mohou odsát cín
- **Důkaz:** pasta leží přímo na dírách 0,3 mm. U1 má 4 díry, všechny celé pod pastou. U4 má 6 děr, 74 % jejich plochy je pod pastou. Kov v pastě při šabloně 0,12 mm je asi 0,11 mm³ (U1) a 0,19 mm³ (U4), objem děr 0,45 a 0,68 mm³. TI doporučuje pro U4 díry 0,2 mm (výkres 4210895-2/E).
- **Rozdíl:** U1 má prokovy na straně F zakryté maskou, U4 je má na F odkryté (otvor asi 1,65 x 2,65 mm).
- **Dopad:** dutiny pod čipem; u U4 slabá výkonová zem.
- **Pokus o vyvrácení:** maska na F u U1 odtok omezí a proud ovladače je malý.
- **Oprava bez změny desky:** U4 po přetavení dohřát z F přes odkryté prokovy a přidat cín. Pod desku dát kaptonovou pásku. Příště prokovy zaplněné a zakryté mědí, nebo díry 0,2 mm.
- **Ověření:** u U4 je po zapájení cín vidět v dírách ze strany F; teplota U4 při zátěži.

### OC-05 | P2 | RIZIKO | U konektoru baterie J3 chybí + a -
- **Místo:** J3 (204,4; 66,9), strana B. Pad 1 = BAT+ (202,4; 66,4), pad 2 = GND (202,4; 67,4).
- **Důkaz:** na B.Silkscreen je jen `J3` a krátká čára u pinu 1. Prodejce [baterie](https://www.laskakit.cz/laskakit-lipol-baterie-902545-1000mah-3-7v-jst-sh-1-0/) neuvádí, který vodič je na kterém pinu, a sám varuje před přepólováním.
- **Dopad:** přepólovaná LiPo může zničit U1.
- **Oprava:** doplnit `+` a `-` k J3. Před prvním připojením změřit kabel multimetrem.
- **Ověření:** náhled B.Silkscreen; na padu 1 proti GND musí být +3,0 až 4,2 V.

### OC-06 | P2 | RIZIKO | Baterie a krabička nejsou navržené, místo i kabel vycházejí těsně
- **Důkaz:** v repu není krabička ani držák baterie. Baterie má 45 x 25 x 9 mm a kabel jen 5 cm.
  - Na B se vejde jediné rozumné místo: nad řadou L1/U1, tedy x od 107 do 175, y od 30,5 do 62. Od vývodů a dílů tam zbývá nejvýš 4 mm.
  - J3 ústí k pravé hraně. Zasunutý konektor je dlouhý 6,25 mm ([JST SH](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf), str. 1), takže přečnívá hranu asi o 1 mm a kabel se musí otočit zpět. Z nejlepší polohy je to k J3 asi 39 mm vzdušnou čarou plus ohyb.
  - Vývody joysticků, tlačítek a J4 trčí na B.
- **Dopad:** napnutý kabel nebo ostrý vývod proti obalu LiPo.
- **Oprava:** vývody na B zastřihnout, pod baterii dát pěnovou nebo plastovou podložku, v krabičce nechat vpravo aspoň 5 mm a baterii mechanicky zajistit. Případně kabel prodloužit.
- **Ověření:** papírová maketa 1:1 se skutečnou baterií.

### Kosmetika a doporučení (P3)
- **OC-07, chybějící popisky, POTVRZENO:** J1 = DATA a J2 = NABÍJENÍ nejsou rozlišené, U3 nemá ON/OFF, SW1 až SW4 nemají funkci, LED nemají význam. Chybí název desky, verze a datum, v `gbrjob` je `rev?`. Na desce je jen pět textů, všechny u J4. Záměna J1 a J2 nic nezničí, jen se nenabíjí. U3: podle výkresu dílu je zapnuto s páčkou vlevo (pohled na F, dolní hrana k sobě).
- **OC-08, mezera 0,09 mm, POTVRZENO:** B.Cu, VBUS_DATA proti CC2 u (137,7; 87,0), přesně na limitu. Je to jedno místo; další nejmenší je 0,127 mm. Roztáhnout na 0,15 mm, při objednávce nechat elektrický test.
- **OC-09, hodnoty na hraně, POTVRZENO:** prstenec 0,15 mm mají prokovy v H1 až H4 a pod U1 (minimum 0,15, doporučeno 0,20). NPTH u J1/J2 mají k rohu GND padu 0,194 mm (limit 0,20, rozměry podle výkresu GCT). Díra prokovu (178,0; 94,5) je 0,035 mm od otvoru masky C4.1, může odsát cín; oba jsou GND.
- **OC-10, maska a potisk, POTVRZENO:** u U4 je můstek masky 0,11 mm (12 míst). Pro zelenou stačí 0,10, pro černou a bílou je potřeba 0,13 mm, proto objednat **zelenou**. Čáry obrysů jsou 0,10 až 0,127 mm (doporučeno 0,15), mohou být slabší.
- **OC-11, prvky u hrany, POTVRZENO:** J1 a J2 končí přesně na hraně desky a mezi konektorem a tělem zástrčky zbývá jen 1,85 mm ([výkres USB4105](https://gct.co/files/drawings/usb4105.pdf)). Páčka U3 přečnívá hranu o 1,9 mm (délka 4 mm). Stěna krabičky tedy musí být tenká, nebo mít zahloubení pro zástrčku i prst. LED D1 a D3 svítí dolů, na straně B; bude potřeba okénko nebo světlovod.
- **OC-12, výšky na straně F, RIZIKO:** výška tlačítek není určená ("máš doma"). S vyšším joystickem COM-09032 krátká tlačítka nemusí dosáhnout nad víko. Lišta J4 je 9 mm od SW2, nasadit víko přes ni nebo ji neosazovat a pájet kabel.
- **OC-13, vypnuté kontroly, POTVRZENO:** U3 a U6 nemají courtyard, kontrola je vypnutá, `min_clearance` je 0 a pravidlo v `.kicad_dru` pouští cesty na 0,09 mm. Ručně změřeno, kolize není (část 5). Doplnit courtyardy, kontroly zapnout, minimum nastavit na 0,127 mm.
- **OC-14, nastavení objednávky, POTVRZENO:** povrch není určený, kvůli U1 a U4 zvolit ENIG. Skladba v projektu má 3x 0,48 mm, výchozí 4vrstvá JLCPCB má jiný prepreg; deska nemá řízené impedance, takže stačí 4 vrstvy a 1,6 mm. Rohy jsou ostré, pro držení v ruce je lepší poloměr 3 mm nebo krabička. Pro osazení u JLCPCB chybí CPL a fiducialy.
- **OC-15, matoucí označení, POTVRZENO:** text `U2` leží hned u R3, `R3` je nad ním a `R6R4` splývá. Pin 1 u U6 není označený. Při osazení používat obrázky.

## 2. Limity JLCPCB a skutečná minima

Limity: [JLCPCB, PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities), vícevrstvá deska, 1 oz, čteno 29. 12. 2026.

| Položka | Limit | Deska | Výsledek |
|---|---|---|---|
| Šířka cesty | 0,09 | 0,20 | PASS |
| Mezera cesta-cesta | 0,09 | **0,090** | na limitu, OC-08 |
| Mezera pad-cesta | 0,10 | 0,196 (U1.6) | PASS |
| Mezera SMD pad-pad | 0,15 | 0,20 (J1) | PASS |
| Prokov, díra / průměr | 0,15 / 0,25 | 0,30 / 0,60 (58 ks) a 0,33 / 0,686 (110 ks) | PASS |
| Prstenec PTH | 0,15 (dop. 0,20) | 0,15 (H1-H4, U1), 0,175 (U4), 0,20 (J1, J2) | na limitu, OC-09 |
| Díra prokovu k cizí mědi | 0,20 | 0,305 vnější, 0,35 vnitřní | PASS |
| Díra PTH k cestě | 0,28 | 0,497 | PASS |
| Díra PTH k cizí mědi uvnitř | 0,30 | 0,945 | PASS |
| NPTH k mědi | 0,20 | 0,25 k cestě, 0,194 k padu | OC-09 |
| Díra-díra prokovů | 0,20 | 0,45 | PASS |
| Díra-díra padů | 0,45 | 0,50 (U1) | PASS |
| Sloty v PTH (8 ks), šířka | 0,35 | 0,60 | PASS |
| Sloty, délka aspoň 2x šířka | 1,20 | 4x 1,40 a 4x 1,70 | PASS |
| NPTH průměr | 0,50 | 0,65 (4 ks) | PASS |
| Měď k okraji | 0,20 | 0,50, všechny vrstvy | PASS |
| Můstek masky, zelená / černá | 0,10 / 0,13 | 0,11 (U4), jinde od 0,16 | OC-10 |
| Otvor masky k cizí mědi | 0,09 | žádné místo pod limitem | PASS |
| Text potisku, výška / čára | 1,0 / 0,15 | 1,0 / 0,15 | PASS |
| Potisk k otvoru masky | 0,15 | 0,18 | PASS |

- Můstky masky jsou počítané z Gerberů, tedy i z grafických otvorů u U4. Žádný otvor neodkrývá dvě sítě, potisk nezasahuje na plošky.
- V Gerberech žádný ostrov mědi nespojuje dvě sítě.
- Prokovy jsou zakryté maskou (všech 168); odkryté jsou jen díry uvnitř padů.

## 3. Obsah ZIPu: PASS

- 14 souborů, všechny shodné se složkou `production/gerbers`: 4x měď, 2x maska, 2x potisk, 2x pasta, obrys, PTH, NPTH, gbrjob.
- Pořadí vrstev podle hlaviček: Front = L1, In1 = L2 (GND), In2 = L3 (+3V3 a V_BUS), Back = L4.
- Obrys je uzavřený, 131,0 x 66,0 mm. NPTH obsahuje 4 díry 0,65 mm (kolíky J1/J2), H1 až H4 jsou správně v PTH.
- V náhledu JLCPCB zkontrolovat 4 vrstvy, 8 slotů a pořadí L2/L3.

## 4. Osazení

**Pasta:** U1 má 4 okénka, 70 % střední plochy. U4 má 4 okénka, asi 75 % (výkres TI uvádí 81 %). Pasta U1 tedy nechybí. Díly THT pastu nemají, to je správně.

| Čím | Díly |
|---|---|
| Jen šablona a horká deska nebo horký vzduch | U1, U4 (B) |
| Páječkou, opatrně | J1, J2 (rozteč 0,5 mm, za konektorem je volných asi 0,5 mm padu), U5 (0,8 mm), U2, J3 |
| Páječkou, bez potíží | U6 (pad přesahuje modul o 0,95 mm), L1, D1-D3, všechny 0603, 0805, 1206 |
| Páječkou, THT | U3, U7, U8, SW1-SW4, J4 |

**Pořadí:**
1. Strana B: pasta přes šablonu, U1, U4, drobné díly, L1, J1, J2, J3, přetavit na horké desce. F je prázdná, deska leží rovně.
2. Dohřát U4 z F, změřit zkraty, oživit 3,3 V se zdrojem s omezením proudu místo baterie.
3. Strana F páječkou: U5, drobné díly, U6.
4. THT nakonec: U3, J4, SW1-SW4, U7, U8. Vývody na B zastřihnout.
5. Připojit anténu, změřit polaritu baterie, teprve pak baterii.

- Nejmenší mezera mezi díly je 0,61 mm (U2-R5) na B a 0,75 mm (R14-R15) na F, páječkou zvládnutelné.
- C6, C7, C10, C13, C17, C18 a L1 mají některé pady na plné mědi, použít větší hrot.

**Pin 1 a polarita (PASS proti výkresům):** U1, U2, U4, U5 mají značku u správného padu. D1, D2, D3 mají uzavřený konec rámečku u katody; D2 má katodu na V_BUS, správně pro jednosměrnou TVS. J4 viz OC-02, J3 viz OC-05, U6 viz OC-15.

## 5. Mechanika

- **Otvory H1-H4: PASS.** Díra 3,2 mm, pokovená, na GND, pad 6,4 mm na obou stranách. Hlava M3 (5,5 až 6 mm) se vejde na pad. Cizí měď je na vnějších vrstvách nejblíž 11,2 mm od středu; na In2 začíná +3V3 3,7 mm od středu, tedy mimo hlavu i šroub. Zkrat nehrozí. Rozteč 123 x 58 mm.
- **Nejbližší díly k otvorům:** U7 je 1,9 mm od padu H3, ostatní přes 3,8 mm.
- **Kolize dílů bez courtyardu:** U3 má k nejbližšímu dílu 15,5 mm, U6 2,75 mm (C21), U7 3,9 mm (C23), U8 3,8 mm (C24). Kolize nejsou.
- **Joystick COM-09032:** kruh vychýlení ve footprintu má poloměr asi 13,5 mm, nezasahuje do šroubů ani tlačítek; C23 a C24 jsou těsně mimo.
- **Výšky F:** U6 2,85 mm, U3 4,7 mm, J4 asi 11 mm, tlačítka a joystick podle dílu. **Výšky B:** J1/J2 3,3 mm, J3 2,95 mm, baterie 9 mm.
- **Pigtail:** IPEX modulu U6 je vpravo dole u pinu 8, nad výřezem v mědi. Kolem je volno, k horní hraně zbývá asi 23 mm. Pro SMA není na desce otvor, patří do krabičky.
- **Ergonomie:** osy joysticků jsou 90 mm od sebe, tlačítka 27 a 42 mm pod nimi, rozložení je souměrné. Vypínač a obě USB jsou na dolní hraně; J1 a J2 jsou 26,6 mm od sebe, dvě zástrčky se vejdou.

## 6. Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| AUDIT_TODO: doplnit pastu na EP U1 | NEPLATÍ | 4 okénka, 70 % |
| AUDIT_TODO / CTRL-09: popisky J3, J1/J2, U3, tlačítka, revize | OTEVŘENO | OC-05, OC-07 |
| CTRL-09: na desce je 5 textů | PLATÍ, ale | jsou posunuté o pin, OC-02 |
| AUDIT_TODO / CTRL-08: smazat lockfile | NEPLATÍ | soubor `.lck` ve složce není |
| AUDIT_TODO: znovu exportovat `production` | NEPLATÍ teď, PLATÍ po opravě OC-02 | část 3 |
| CTRL-01: Gerbery zastaralé, výroba NO-GO | NEPLATÍ pro holou desku | 0 rozdílů geometrie; u C4/C5 nesouhlasí jen hodnota, ne měď |
| CTRL-03: pasta nad otevřenými prokovy U1 a U4 | PLATÍ částečně | U1 má prokovy na F zakryté, U4 ne, OC-04 |
| CTRL-04: riziko přepólování J3 | PLATÍ | OC-05 |
| CTRL-05: skladba neodpovídá JLCPCB | PLATÍ, bez dopadu | OC-14 |
| CTRL-10: chybí courtyard U3, U6 | PLATÍ, kolize není | OC-13, část 5 |
| CTRL-11: H1-H4 PTH na GND, bez fiducialů | PLATÍ, bez rizika zkratu | část 5 |
| CTRL-12: jemná pouzdra na obou stranách | NEPLATÍ v dopadu | U1 i U4 jsou na B, F jde páječkou; stačí šablona pro B |
| AUDIT_TODO:70: změřit polaritu LiPo | OTEVŘENO | úkol při oživení |

## 7. NEOVĚŘENO

- Jaké joysticky a tlačítka jsou skutečně doma, jejich výška a rozměr vývodů: díly nemám k dispozici.
- Poloha zapnuto u U3: odvozeno z výkresu SK12D07VG4, ověřit multimetrem.
- Polarita kabelu koupené baterie: prodejce ji neuvádí.
- Objem a dutiny cínu pod U1 a U4: jen odhad z rozměrů, skutečnost ukáže osazení.
- Vybavení (horká deska, horký vzduch, šablona) a krabička: v projektu o nich nic není.
- Náhled a případné námitky JLCPCB: nic se nenahrávalo.
