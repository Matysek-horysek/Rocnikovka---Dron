# Audit GPS v1, část C: výrobní data a vyrobitelnost

Jen čtení, nic na desce se neměnilo. Souřadnice jsou z KiCadu v mm. „Pohled na B“ je zrcadlený.
Limity: [JLCPCB, PCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) (sloupec pro vícevrstvé desky). „IM“ = u-blox SAM-M10Q Integration manual [UBX-22020019 R02](https://content.u-blox.com/sites/default/files/documents/SAM-M10Q_IntegrationManual_UBX-22020019.pdf).

## Závěr
Holou desku JLCPCB vyrobí tak, jak je. P0 ani P1 v této oblasti není. Před objednáním rozhodnout dvě věci: čím se zapájí U1 a U2 (GC-01) a jak se deska upevní (GC-02).

## Nálezy

### GC-01, P2, POTVRZENO: U1 a U2 nejdou zapájet běžnou páječkou
- **Místo:** U1 (F, 117,0; 82,5), U2 (B, 110,225; 93,525).
- **Důkaz U1:** vnější hrana padů je 7,5 mm od středu, hrana modulu 7,75 mm (datasheet str. 16, rozměr A = 15,5). Pady končí 0,25 mm pod modulem. U-blox nedoporučuje horkovzdušnou pistoli (IM str. 70), pájení vzhůru nohama ani opakované přetavení (str. 70). Nedovoluje mytí vodou, rozpouštědlem ani ultrazvukem (str. 69).
- **Důkaz U2:** pady končí přesně na obrysu pouzdra 3 x 3 mm (1,5 mm od středu), rozteč 0,5 mm, takže není kam přiložit hrot. Datasheet QMC5883L str. 8: „Hand soldering is not recommended“, MSL 3.
- **Dopad:** bez šablony a pece nebo desky s řízenou teplotou hrozí studené spoje a zničený modul. Po osazení B už deska neleží rovně (J1 a další díly), takže druhá strana nejde udělat na holé vyhřívané desce.
- **Oprava:** k desce objednat šablonu pro obě strany, 0,12 mm (IM str. 64; pro U2 datasheet uvádí 0,1 mm, s 0,12 mm vychází poměr plochy otvoru 0,75, tedy nad obvyklou mezí 0,66). Použít bezoplachovou pastu. Pořadí je níže. Druhá možnost je nechat U1 a U2 osadit u výrobce, k tomu chybí CPL.
- **Ověření:** před objednáním potvrdit, že je k dispozici pec; po osazení změřit zkraty a sousední piny U2.
- **Pokus o vyvrácení P1:** návrh plošek je správný a postup existuje, proto jen P2.

### GC-02, P2, POTVRZENO: deska nemá žádné uchycení
- **Místo:** celá deska, NPTH soubor má 0 otvorů a na desce je jen 62 prokovů 0,3 mm.
- **Důkaz:** `production/gerbers/Dron_GPS-NPTH.drl` neobsahuje žádný nástroj ani souřadnici. Na spodku jsou díly a J1, takže deska nejde nalepit naplocho.
- **Dopad:** bez držáku ji ponese jen kabel J1; pootočení desky je zároveň chyba kompasu.
- **Oprava bez změny desky:** plastový rámeček s drážkou za hrany. Volný okraj od padů a těl dílů: J1 0,55 mm, C1 1,01, D2 1,10, R1 1,13, C4/C5 1,24, G1 1,25, C8 1,49, U2 2,42 mm. Drážku dělat do 0,8 mm a u J1 ji vynechat. Pro anténu má být plastový kryt aspoň 5 mm daleko (IM str. 60), nad modulem nesmí být kov. U kompasu nepoužít ocelové šrouby.
- **Oprava v desce (další verze):** 2 až 4 otvory M2 v rozích; dnes je volný jen roh vpravo dole (pohled na F), ostatní díly by se musely posunout.
- **Ověření:** 3D model rámečku proti STEP desky.

### GC-03, P3, POTVRZENO: šipka FWD míří na stranu konektoru J1
- **Místo:** F.Silkscreen, text `FWD ↑` na 129,7; 79,3, natočení 270°.
- **Důkaz:** znak šipky je v Gerberu skutečně nakreslený (viz `C_vrch_pin1.png`). Kvůli otočení textu ale ukazuje v KiCadu doprava (+X), k hraně s J1. Na FC je dopředu doleva.
- **Dopad:** dopředu tedy míří strana s kabelem. Při montáži „kabelem dozadu“ bude kompas o 180° jinak. Šipka je jen asi 1 mm velká.
- **Oprava:** řídit se šipkou, ne polohou kabelu; při další úpravě ji zvětšit. Soulad s osami U2 a nastavením FC posuzují ostatní části auditu.
- **Ověření:** po montáži otočit dron na sever a porovnat kurz.

### GC-04, P3, POTVRZENO: J1 nemá popis pinů
- **Místo:** J1 (B), pin 1 = +5V na 126,9; 78,4, v pohledu na B nahoře, blíž k D1.
- **Důkaz:** u pinu 1 je jen krátká čára 0,12 mm; na potisku chybí `1` i `+5V` (`data/texts.txt` a Gerber). Také G1 neříká, že jde o GND.
- **Dopad:** při vlastním kabelu snadná záměna směru; +5 V by přišlo na SCL.
- **Oprava:** doplnit `1 +5V`, případně `5V G RX TX SDA SCL`. Do té doby propípat kabel.
- **Ověření:** náhled B.Silkscreen.

### GC-05, P3, POTVRZENO: můstek masky u IC1 je pod limitem
- **Místo:** IC1 (B), mezi pady 1-2 a 2-3 (x = 126,55).
- **Důkaz:** v B.Mask zbývá 0,086 mm, JLCPCB chce 0,10 mm (zelená) nebo 0,13 mm (černá, bílá). Příčina je rozšíření masky 0,102 mm ve footprintu; ostatní mají 0. Mezi mědí padů je 0,29 mm.
- **Dopad:** výrobce může můstek vynechat. Při pájení pak snáz vznikne mostík +5V na GND, ale mezera 0,29 mm je pořád pohodlná.
- **Oprava:** rozšíření masky u IC1 nastavit na 0 až 0,05 mm. Kvůli tomu samotnému není nutné desku předělávat.
- **Ověření:** přeměřit B.Mask; po zapájení změřit odpor +5V proti GND.

### GC-06, P3, POTVRZENO: potisk pod doporučením výrobce
- **Důkaz:** čáry obrysů 0,10 mm (U2), 0,12 mm (většina) a 0,127 mm (U1), JLCPCB uvádí minimum 0,15 mm. Potisk k padu 0,115 mm (U2.1), 0,14 mm (testovací body) a 0,148 mm (IC1), limit je 0,15 mm. Čára u IC1.1 je 0,047 mm od otvoru masky.
- **Dopad:** slabší nebo oříznuté čáry. Texty jsou v pořádku: výška 1,0 mm, čára 0,15 mm, bez překryvů, žádný potisk na otvorech masky.
- **Oprava:** není nutná; případně čáry 0,15 mm.
- **Ověření:** náhled Gerberů v objednávce.

### GC-07, P3, POTVRZENO: zbytečné soubory v ZIPu
- **Důkaz:** `Dron_GPS-NPTH.drl` má jen hlavičku, bez děr. `*-drl_map.gbr` (2 ks) jsou výkresy vrtání s obrysem desky, ne výrobní vrstvy.
- **Dopad:** malé riziko dotazu výrobce nebo špatně rozpoznané vrstvy.
- **Oprava:** oba `drl_map` a prázdné NPTH ze ZIPu vynechat, nebo v náhledu zkontrolovat 4 vrstvy mědi, 62 děr a obrys 30 x 30 mm.
- **Ověření:** náhled výrobce před zaplacením.

### GC-08, P3, POTVRZENO: nastavení projektu skrývá některé kontroly
- **Důkaz:** v `.kicad_pro` jsou vypnuté mimo jiné `missing_courtyard`, `silk_over_copper`, `silk_overlap` a ERC `pin_to_pin`. IC1 nemá courtyard, takže KiCad u něj nehlídá kolize dílů. Pravidlo v `.kicad_dru` pro cesty (0,09 mm) je volnější než třída sítí (0,2 mm), proto projde mezera SCL-SDA 0,15 mm.
- **Dopad:** dnes žádný, ručně změřeno (viz tabulka). Mezera 0,15 mm je nad limitem 0,09 mm.
- **Oprava:** doplnit courtyard IC1 a kontroly zapnout.
- **Ověření:** `data/drc_vse_zapnuto.json`.

## Limity a skutečná minima
Cesty a vrtání jsou změřené v pcbnew, maska, pasta, potisk a okraj z odevzdaných Gerberů.

| Položka | Limit JLCPCB | Deska | Výsledek |
|---|---|---|---|
| Šířka cesty | 0,09 | 0,20 | PASS |
| Mezera cesta-cesta | 0,09 | 0,15 (SCL-SDA, B) | PASS |
| Mezera pad-cesta | 0,10 | 0,20 (U2) | PASS |
| Prokov, díra / průměr | 0,15 / 0,25 | 0,30 / 0,60, 62 ks | PASS |
| Prstenec prokovu | průměr aspoň o 0,10 větší než díra | o 0,30 větší | PASS |
| Díra prokovu k cestě | 0,20 | 0,35 | PASS |
| Díra-díra | 0,20 | 0,90 | PASS |
| Můstek masky U1 / U2 / IC1 | 0,10 | 0,30 / 0,20 / 0,086 | IC1 viz GC-05 |
| Otvor masky k cizí mědi | 0,09 | 0,0985 (IC1) | PASS, těsně |
| Měď k okraji | 0,20 (frézování) | 0,50, všechny 4 vrstvy | PASS |
| Text potisku výška / čára | 1,0 / 0,15 | 1,0 / 0,15 | PASS |
| Čáry potisku | 0,15 | 0,10 | GC-06 |

- Otvory masky: F 22 na 22 padů, B 59 na 59. Žádný nechybí, žádný neodkrývá cizí měď. U U1 jsou nakreslené jako grafika s přesahem 0,05 mm, přesně podle IM str. 64. Prokovy jsou zakryté maskou.
- Pasta U1: 80 okének 0,58 x 0,72 mm, shoda s IM str. 65. Pasta je na všech padech dílů, na testovacích bodech správně není.
- Obrys je uzavřený, 30,0 x 30,0 mm, zaoblené rohy.

## Shoda production s deskou
- Všech 16 souborů v ZIPu má stejný SHA-256 jako složka `production/gerbers`.
- Rozdíl plochy proti čerstvému exportu: In1, In2, potisk a obrys 0,000 mm²; F.Cu 0,0006 mm², B.Cu 0,0096 mm² z 748 mm². Zbytek je jiný zápis zaoblených padů (makro proti polygonu), největší kousek 0,000007 mm².
- Všech 62 vrtaných souřadnic je shodných.

## Varování DRC/ERC se vším zapnutým
- **DRC, 8 varování:** 7x potisk u padu (GC-06), 1x chybějící courtyard IC1 (GC-08). Nespojené: 0.
- **DRC, shoda se schématem:** 1 varování, název footprintu J1 neodpovídá filtru symbolu. Bez dopadu, 6 pinů sedí.
- **ERC, 8 varování:** 5x typ pinu bidirectional proti power output (značky PWR_FLAG u IC1 a U2.4), 1x symbol IC1 jiný než v knihovně, 1x čtyři vodiče v bodě, 1x filtr footprintu J1. Z pohledu výroby bez dopadu.

## Osazení
**Těsná místa:** D1-IC1 asi 0,45 mm mezi těly; C1-C2 a C4-C5 0,75 mm; D1-J1 0,80 mm; U2-C6 1,05 mm. IC1 osadit před D1. U okraje jsou J1 0,55 mm a C1 1,01 mm.

**Tepelné připojení:** pady na polygonech mají můstky 0,5 mm s mezerou 0,5 mm, GND tedy půjde zapájet i páječkou.

**Doporučené pořadí:**
1. Vysušit U2 (MSL 3) a U1 (MSL 4 podle datasheetu str. 17), pokud nebyly v suchém obalu.
2. Strana B: pasta přes šablonu, U2 podle trojúhelníku, IC1, D1, Q1, pasivní díly, J1, přetavit.
3. Změřit zkraty +5V-GND a +3V3-GND a sousední piny U2.
4. Strana F: pasta, U1 a D2, jedno přetavení v peci modulem nahoru, deska podepřená za hrany. Díly na B drží povrchové napětí; J1 raději zajistit nebo ho připájet ručně až po tomto kroku.
5. Nemýt. Znovu změřit zkraty a teprve pak připojit kabel.

Pin 1 a polarita: `C_osazeni_checklist.csv`, náhledy `C_vrch_pin1.png` a `C_spodek_pin1.png`. Pin 1 v U1 a U2 souhlasí s výkresy v datasheetech (str. 16, resp. str. 6).

## Mechanika
- Výška: U1 6,3 mm (max. 6,8) nad F, deska 1,6 mm. Anténa musí mířit k obloze, tedy strana F nahoru a J1 dolů.
- J1 má ústí k pravé hraně (pohled na F). Tělo podle footprintu končí 0,75 mm před hranou, kabelu nic nestojí v cestě.
- Deska 30 x 30 mm je pod 40 x 40 mm, kde u-blox varuje před výrazným zhoršením příjmu (IM str. 60). Posuzuje část auditu pro RF.

## Starší úkoly
| Úkol | Stav | Důkaz |
|---|---|---|
| Doplnit značku pinu 1 / +5V u J1 | OTEVŘENO | je jen krátká čára, GC-04 |
| „Dron_GPS může se objednat“ | PLATÍ pro holou desku | limity výše; předtím rozhodnout GC-01 a GC-02 |
| „Měď v Gerberech odpovídá aktuální desce“ | PLATÍ | porovnání výše |
| Kupovat QMC5883L, ne QMC5883P | OTEVŘENO | jde o nákup, kontrola označení je v CSV |

## NEOVĚŘENO
- Vybavení pro pájení (pec, šablona) a plánovaný držák: v projektu o tom nic není.
- Výška J1 a poloha vůči hraně podle výkresu JST: datasheet není ve složce.
- Značení katody LED LG-Q396.
- Náhled a případné námitky přímo v JLCPCB (nic se neodesílalo).
