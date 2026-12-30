# Audit FC v1, část C: výrobní data a vyrobitelnost

**Závěr: `HW/Dron/production` přesně odpovídá aktuální desce a holá deska je u JLCPCB vyrobitelná.** Žádné P0. Jedno P1 (riziko zkratu +5V pod šroubem H3), pět P2, deset P3.

Souřadnice jsou v mm podle KiCadu (Y dolů). Výpočty dělaly vlastní skripty nad Gerbery a kopií desky, `pcb-toolkit` není k dispozici.

Přílohy: `C_osazeni_checklist.csv`, `C_vrch_pin1.png`, `C_spodek_pin1.png` (kresleno z Gerberů v `production`, červená tečka = pin 1 nebo katoda), `C_mechanika.png`.

## 1. Odpovídá `production` aktuální desce? ANO

**Důkaz 1, text.** Nový export z aktuální desky (sha256 `767a258e...`) s volbami `--disable-aperture-macros --subtract-soldermask` má ve všech 11 vrstvách i v `gbrjob` **0 rozdílných řádků** proti `production/gerbers`. Vynechané jsou jen řádky s datem. `Dron.drl` je také textově shodný.

**Důkaz 2, geometrie.** Porovnání `production` s běžným exportem, který se textově lišil:

| Vrstva | Plocha v production [mm²] | Rozdíl ploch [mm²] | Největší souvislý rozdíl [mm²] |
|---|---|---|---|
| F_Cu | 2250,57 | 0,0405 | 0,000007 |
| B_Cu | 2209,68 | 0,0239 | 0,000007 |
| In1_Cu | 2775,96 | 0 | 0 |
| In2_Cu | 2540,96 | 0 | 0 |
| F_Mask | 274,13 | 0,0429 | 0,000007 |
| B_Mask | 205,09 | 0,0259 | 0,000007 |
| F_Paste | 204,15 | 0,0439 | 0,000007 |
| B_Paste | 134,87 | 0,0256 | 0,000007 |
| F/B_Silkscreen (se stejným odečtením masky) | 91,00 / 64,36 | 0 | 0 |
| Edge_Cuts | - | 0 | 0 |

- **Příčina:** `production` kreslí zaoblené pady jako oblasti (G36), běžný export jako makra apertur. Rozdíly jsou jen drobné úlomky na zaoblených rozích padů.
- **ZIP:** všech 14 souborů je bitově shodných se složkou `gerbers`.
- **TP9 až TP12:** v `F_Cu` jsou se sítěmi +5V, GND, TX2, RX2, mají otvor v masce i popisky.
- **Zkraty a přerušení:** na žádné ze 4 vrstev Gerberů nespojuje jeden ostrov mědi dvě sítě a žádný ostrov není bez sítě (porovnáno s `pads.csv` a `vias.csv`). Přerušení vylučuje shoda Gerberů s deskou, kde má DRC 0 nespojených položek.
- **BOM:** 87 součástek, hodnoty i pouzdra odpovídají desce. Chybí jen H1-H4, JP1 a TP1-TP12, což je správně.

Po každé úpravě desky (šipka, H3, U5, pull-down) je nutné `production` vyexportovat znovu.

## 2. Limity JLCPCB a skutečná minima

Limity: [JLCPCB, možnosti výroby](https://jlcpcb.com/capabilities/pcb-capabilities), 4 vrstvy, 1 oz.

| Položka | Limit | Deska | Výsledek |
|---|---|---|---|
| Šířka cesty | 0,09 | 0,127 | OK |
| Mezera cesta-cesta | 0,09 | **0,090** | přesně na limitu, FC-02 |
| Mezera pad-cesta | 0,10 | 0,20 | OK |
| Mezera SMD pad-pad | 0,15 | 0,15 (U5) | na limitu |
| Prokov, vrták / průměr | 0,15 / 0,25 | 0,3 / 0,6 (178 ks) | OK |
| Prstenec padu | 0,15 (doporučeno 0,20) | 0,20 (J4 SH) | OK |
| Díra prokovu k cizí mědi | 0,20 | 0,277 | OK |
| Díra-díra prokovů | 0,20 | 0,407 | OK |
| NPTH k mědi | 0,20 | 0,20 (H1-H4) | na limitu |
| Drážka v J4, šířka a poměr | 0,35, délka min. 2x šířka | 0,6 x 1,4 a 0,6 x 1,7 | OK |
| NPTH průměr | 0,50 | 0,65 | OK |
| Můstek masky, zelená | 0,10 | **0,05** (U5), 0,086 (IC1) | FC-03 |
| Otvor masky k cizí mědi | 0,09 | 0,069 (U1) | FC-08 |
| Měď k okraji | 0,20 | 0,50 | OK |
| Potisk, výška a tloušťka textu | 1,0 / 0,15 | 1,0 / 0,15 | OK |
| Potisk k padu | 0,15 | 0,07 (F) | jen kosmetika |

## 3. Nálezy

### FC-01 | P1 | RIZIKO | +5V pod hlavou šroubu u otvoru H3
- **Místo:** H3 (141,5; 88,0). Prokovy +5V na (144,4; 87,7), (144,4; 88,6) a (144,4; 89,5), k tomu cesta +5V na F.Cu.
- **Důkaz:** měď +5V začíná 2,62 mm od středu otvoru, na F.Cu i B.Cu. Hlava válcového šroubu M3 má poloměr asi 2,75 mm, křížová hlava asi 3,0 mm, šestihranný sloupek 5,5 mm má roh na 3,18 mm. Pod stejnou hlavou je i GND, který začíná 1,8 mm od středu.
- **Dopad:** kov šroubu nebo sloupku odděluje od +5V a GND jen nepájivá maska. Když se prodře utažením nebo vibracemi, zkratuje se +5V na GND a FC ztratí napájení.
- **Proč by to nemuselo platit:** maska za normálních okolností izoluje a s nylonovým sloupkem a podložkou riziko zmizí. Typ šroubů není v projektu určený, proto RIZIKO.
- **Oprava:** posunout tři prokovy a cestu +5V aspoň na 3,6 mm od středu H3. Lepší je zákaz mědi o průměru 6,5 mm u H1-H4, jaký už má ESC. Bez úpravy desky: nylonové sloupky a podložky.
- **Ověření:** změřit vzdálenost všech sítí kromě GND od středu H1-H4 na F.Cu a B.Cu, musí být aspoň 3,3 mm.
- U H1, H2 a H4 je na vnějších vrstvách pod hlavou jen GND.

### FC-02 | P2 | POTVRZENO | Mezery 0,09 mm jsou přesně na limitu
- **Místo:** B.Cu SPI3_SCK/MOSI/MISO (151,5; 71,7) a (152,3; 67,6), B.Cu IMU_INT/BUZZER (154,6; 64,1), F.Cu NRST/GND (152,9; 60,8), F.Cu VDDA/GND 0,098 mm (152,7; 61,5).
- **Důkaz:** nejmenší naměřená mezera v Gerberech je 0,090 mm. Třída sítí má 0,2 mm, ale pravidlo "JLCPCB: Trace Spacing" v `Dron.kicad_dru` ji pro dvojice cest snižuje na 0,09 mm, takže DRC nic nehlásí.
- **Dopad:** vyrobit to jde, ale bez rezervy. Roste riziko mikrozkratu a přeslechu.
- **Oprava:** roztáhnout na 0,127 mm a víc, v pravidle nastavit 0,127 mm. Při objednávce nechat zapnutý elektrický test.
- **Ověření:** DRC s upraveným pravidlem.

### FC-03 | P2 | POTVRZENO | U5 (IMU) má mezi pady jen 0,05 mm masky
- **Místo:** U5 (160,21; 72,21), F.Mask.
- **Důkaz:** pady 0,59 x 0,35 mm mají mezeru 0,15 mm. Otvory masky jsou ve footprintu nakreslené zvlášť, 0,69 x 0,45 mm, takže zbývá 0,05 mm (10 míst) a 0,095 mm (4 místa). Limit je 0,10 mm.
- **Dopad:** JLCPCB můstky nejspíš vynechá. Pod pouzdrem LGA pak snáz vzniknou cínové mostíky, které nejsou vidět.
- **Oprava:** zmenšit otvory masky na velikost padu, můstek pak bude 0,15 mm.
- **Ověření:** nový export F.Mask, nejmenší můstek u U5 aspoň 0,10 mm.

### FC-04 | P2 | POTVRZENO (geometrie) | C14 na ESC brání zástrčce USB-C ve složeném stavu
- **Místo:** J4 ústí na x = 194,5, střed y = 75,4. Kondenzátor C14 z ESC v souřadnicích FC: střed (201,0; 67,1), průměr 12,5 mm, tedy x od 194,75 a y do 73,3.
- **Důkaz:** otvory obou desek se kryjí přesně (posun -6,1; +10,7). Zástrčka široká asi 12 mm potřebuje y od 69 do 82, překryv s C14 je asi 4 mm. Mezera C14 k hraně FC je jen 0,25 mm. Viz `C_mechanika.png`.
- **Dopad:** s C14 nastojato a běžnými sloupky 12 až 15 mm nejde USB-C zasunout. Kondenzátor 1000 µF / 35 V bývá vysoký [20 mm](https://uk.rs-online.com/web/p/aluminium-capacitors/7083841) až 25 mm. Kondenzátor se navíc může o hranu FC odírat.
- **Předpoklad:** FC je nad ESC, strana B dolů. Výška sloupků není nikde určená.
- **Oprava:** C14 položit naležato směrem od FC nebo ho dát na vodiče. Jinak sloupky vyšší než C14, nebo USB používat jen před složením. Objednávku FC to neblokuje.
- **Ověření:** vytisknout obě desky 1:1 a zkusit skutečný kabel a kondenzátor.

### FC-05 | P2 | POTVRZENO | Šipka FWD míří nahoru, rozhodnutý směr je doleva
- **Místo:** F.Silkscreen, šipka na (164,8; 43,3 až 46,7), text FWD (169,3; 44,2). V Gerberu je také.
- **Důkaz:** známý úkol. `config.h:52` má `GYRO_1_ALIGN CW180_DEG` pro směr doleva, správnost zarovnání tady nebyla ověřena.
- **Dopad:** podle šipky by se FC namontoval o 90° jinak a dron by po startu nešel řídit.
- **Oprava:** otočit šipku doleva a znovu vyexportovat `production`.
- **Ověření:** náhled F.Silkscreen a test náklonu v Betaflight Configuratoru bez vrtulí.

### FC-06 | P2 | RIZIKO | U5 a U6 nejdou zapájet páječkou
- **Důkaz:** LGA-14 (U5, strana F) a LGA-8 (U6, strana B) mají pady pod pouzdrem. Leží na opačných stranách, takže jedna horká deska nestačí.
- **Dopad:** skrytý mostík nebo studený spoj. Bez U5 dron nepoletí.
- **Oprava:** objednat šablonu aspoň pro F, použít pastu a horkou desku nebo horký vzduch. Postup je v části 5.
- **Ověření:** po osazení změřit zkraty +3V3-GND, pak číst WHO_AM_I obou čidel.

### Kosmetika a doporučení (P3, POTVRZENO)
- **FC-07, vrtání:** `Dron.drl` obsahuje PTH i NPTH dohromady. [Návod JLCPCB pro KiCad 9](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-9) doporučuje volbu nechat vypnutou, [starší návod pro KiCad 4](https://jlcpcb.com/help/article/How-to-generate-Gerber-and-Drill-files-in-KiCad-4) naopak zapnutou. Nahrání to nebrání. Při dalším exportu oddělit jako u ESC a v náhledu zkontrolovat, že H1-H4 a dvě díry 0,65 mm u J4 jsou NPTH. Drážky jsou zapsané jako G85, tedy "alternate drill mode", jak JLCPCB chce.
- **FC-08, U1:** otvory masky jsou o 0,102 mm větší než pady, k ploše GND zbývá 0,069 mm (8 míst, limit 0,09). Při posunu masky se odkryje kousek GND vedle padu. Zmenšit rozšíření na 0,05 mm. Totéž u IC1, kde je můstek 0,086 mm.
- **FC-09, `Dron-drl_map.gbr` v ZIPu:** pro výrobu není potřeba a může se zobrazit jako neznámá vrstva. Ze ZIPu vynechat.
- **FC-10, skladba vrstev:** deska počítá s prepregem 0,1 mm, výchozí skladba JLCPCB (7628) má [0,21 mm](https://jlcpcb.com/impedance). Nejblíž je JLC04161H-3313 (0,099 mm, jádro 1,265 mm). Vnitřní měď je v projektu 35 µm, výchozí u JLCPCB je 0,5 oz.
- **FC-11, potisk R19:** popisek R19 (167,1; 51,2) překrývá texty "5V" a "GND" u TP9 a TP10. Posunout.
- **FC-12, chybějící popisky:** J1, J2 a J3 nemají názvy pinů, J3 na straně F nemá žádný popis. TP1-TP8 mají jen číslo. Doplnit aspoň +BATT, GND, +5V, SWCLK, SWDIO, NRST.
- **FC-13, verze:** na desce je jen "FC F405", chybí verze a datum. V `gbrjob` je `rev?`.
- **FC-14, značky orientace:** U7 nemá značku pinu 1 a znak "+" u BZ1 zmizí pod tělem bzučáku.
- **FC-15, mikromezery GND:** plocha GND na F.Cu má sama k sobě mezery 0,011 mm (174,26; 70,95) a 0,036 mm (171,83; 71,22). Je to stejná síť, takže bez vlivu na funkci. JLCPCB se může zeptat.
- **FC-16, povrch:** v projektu není určený. Kvůli LGA a rozteči 0,5 mm zvolit ENIG.

## 4. DRC, ERC a pravidla

- DRC a ERC s nastavením projektu: 0 nálezů. Výjimky (`drc_exclusions`, `erc_exclusions`): žádné.
- **Ignorované DRC kontroly (8):** po zapnutí 24 varování, 0 chyb. 11x odlišnost footprintu od knihovny, 5x potisk u padu (0,13 až 0,14 mm), 2x překryv potisku (FC-11), 2x chybějící obrys courtyard (IC1, U7), 2x konec cesty mimo střed prokovu (spojení existuje), 2x filtr footprintu J1/J2. Nic z toho nebrání výrobě.
- **Courtyard u U7 a IC1:** kolize se bez něj nehlásí. Ručně změřeno: nejbližší pady U7.1-C33.1 mají 0,61 mm, kolize není.
- **Ignorované ERC kontroly:** 18 varování o typech pinů, křížení vodičů a odlišnosti od knihovny. Elektrický význam patří do jiné části auditu.
- **Pravidla:** `.kicad_dru` odpovídá limitům JLCPCB pro 4 vrstvy 1 oz. Slabé místo je jen snížení mezery cest na 0,09 mm (FC-02).

## 5. Ruční osazení

104 položek na desce = 87 v BOM (R23 se neosazuje) + 4 otvory + JP1 + 12 testovacích bodů.

| Díl | Obtížnost | Poznámka |
|---|---|---|
| U5 (F), U6 (B) | vysoká | jen pasta a horký vzduch nebo horká deska; U6 nezalít tavidlem |
| J4 USB-C (F) | střední | mezera padů 0,2 mm; tavidlo, knot, kontrola lupou; kotvy zapájet z obou stran |
| U2 LQFP-64 (F) | střední | rozteč 0,5 mm, tažením s tavidlem |
| U7 E28 (F) | nízká | půlkruhové vývody jsou přístupné; C33 je jen 0,64 mm od padů, osadit ho dřív |
| L1, D1-D3, C8, C9 (B/F) | nízká | velká měď, větší hrot |
| ostatní 0603, 1206, SOT, SOIC | nízká | footprinty většinou ve verzi HandSolder |

- **Rozestupy:** nejmenší mezi těly je 0,45 mm (U1-C5), běžně 0,9 mm. Páječkou zvládnutelné.
- **GND pady:** většina má tepelné můstky 0,5 mm. J3.3 se bude prohřívat hůř.
- **Šablona:** F.Paste a B.Paste sedí na mědi a testovací body ani JP1 pastu nemají. Pro tloušťku 0,12 mm je nejmenší poměr ploch 0,86, tisk projde.
- **Fiducialy:** žádné. Pro ruční osazení nevadí.

**Pořadí:**
1. Strana F se šablonou na horké desce: U5, U2, J4, U4, IC1 a drobné díly. U7 zatím ne.
2. Strana B: U6 horkým vzduchem, potom U1, U3, L1, diody a drobné díly páječkou.
3. Změřit zkraty na +BATT, +5V a +3V3, oživit napájení ze zdroje s omezením proudu.
4. U7, J1, J2, J3 a nakonec BZ1.

**Kdyby osazovala JLCPCB:** chybí CPL, čísla LCSC a BOM ve formátu JLCPCB. Osazení je oboustranné, E28 by se nejspíš pájel ručně. Bylo by nutné zkontrolovat rotace v náhledu a případně doplnit fiducialy.

## 6. Mechanika

- Deska 65,0 x 50,0 mm s výřezem vpravo (x > 194,5; y 50,5 až 83,5). Otvory 3,2 mm s roztečí 56 x 42 mm se s ESC kryjí přesně.
- Na straně B je nejvyšší BZ1 (9,5 mm podle názvu footprintu) a lišta J3. Sloupky musí mít aspoň asi 12 mm. Kvůli C14 viz FC-04.
- J4 ústí přesně na hranu výřezu (194,5). Od rohů výřezu má zástrčka dost místa.
- J1 a J2 mají kabel ven přes horní a dolní hranu, nic jim nepřekáží. Těla J1 na FC a na ESC se v půdorysu překrývají o 1,1 mm, při rozestupu nad 9 mm se nepotkají.
- Zákaz mědi na F.Cu (187,5 až 194,5; 47,0 až 52,5) leží pod konektorem IPEX u pinu 8, což odpovídá výkresu E28 na str. 5. Konektor je na horní straně modulu, kabel má volnou cestu do výřezu.

## 7. Starší tvrzení

| Tvrzení | Stav | Důkaz |
|---|---|---|
| Znovu vyexportovat `production` (AUDIT_TODO.md:37) | NEPLATÍ teď, PLATÍ po každé úpravě | část 1 |
| Gerbery jsou ze stejné desky, jen s jiným nastavením (kontrola_pred_objednanim.md:63) | PLATÍ | 0 rozdílných řádků |
| Aktualizovat `Dron_BOM.csv` | NEPLATÍ teď | 87 z 87 položek odpovídá |
| Pady USART2 a popisky jsou v Gerberech | PLATÍ | TP9-TP12 v F_Cu, F_Mask i potisku |
| Otočit šipku FWD | OTEVŘENO | FC-05 |
| C14 zasahuje asi 7 mm pod FC (kontrola_pred_objednanim.md:39) | NEPLATÍ | výřez desky, mezera 0,25 mm; nově překáží USB, FC-04 |
| Rozteč otvorů 56 x 42 sedí s ESC | PLATÍ | posun všech 4 otvorů stejný |

## 8. Neověřeno

- Náhled a kontrola v systému JLCPCB: nic se nenahrávalo.
- Skutečná výška C14, BZ1 a J3, šířka USB kabelu a typ šroubů: konkrétní díly nejsou vybrané.
- Doporučené pady USB4105 a JST GH proti výkresům výrobců: datasheety nejsou ve složce.
- Doporučená plocha padů U5: přiložený datasheet uvádí jen rozměry pouzdra. Rozteče a středy padů s ním sedí.
- Vliv cest pod modulem E28 na rádio.
