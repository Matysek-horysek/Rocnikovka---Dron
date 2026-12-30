# Dron_Controler – kontrola před objednáním (audit v1)

**Datum:** 29. 12. 2026 | **Deska:** `HW\Dron_Controler\Dron_Controler.kicad_pcb`, uložena 5. 12. 2026 16:17, sha256 `e78ba1db…` | **Repo:** commit `a5444f9` | **KiCad:** 10.0.1
**Účel:** školní prototyp, ruční dálkový ovladač (STM32G431, rádio E28 2,4 GHz, 1S LiPo), JLCPCB 4 vrstvy, 131 × 66 mm. BOM odkazuje na TME, LaskaKit a AliExpress a CPL neexistuje, proto počítám s **ručním osazením**. Neplatí pro sériovou výrobu.

Kontrola byla jen čtením, nic se neměnilo. Na skutečném hardwaru nic neběželo.

## 1. Verdikt: NEVYRÁBĚT, dokud nejsou vyřešené dva P1

Elektrické zapojení je správně a `production\` přesně odpovídá desce. Problém je v joysticku, který do desky nesedí, a v potisku u programovacího konektoru. Obojí jde opravit snadno.

**Před objednáním:**
1. **Vyřeš joystick** (OV-01). Nejjednodušší je koupit COM-09032, pak se deska kvůli němu nemění. Kus měj v ruce a přeměř ho dřív, než desku objednáš.
2. **Posuň popisky u J4 o 2,54 mm dolů** (OV-02).
3. **Při stejné úpravě doplň `+` a `-` k J3** (OV-03) a zvaž přepojení EN2 (OV-04).
4. **Znovu vyexportuj `production\`** a spusť DRC. Po úpravě dnešní export přestane platit.

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 0 | – |
| P1 | 2 | joystick, popisky J4 |
| P2 | 7 | kapitola 4, po sloučení duplicit |
| P3 | – | v souborech agentů A–D |

## 2. Odpovědi na stejné body jako u ESC, FC a GPS

| # | Otázka | Odpověď |
|---|---|---|
| 1 | Co zbylo ze starších úkolů? | Kapitola 5. Tvrzení „ovladač se může objednat“ **neplatí**. |
| 2 | Součástky v BOM | Všech **81 součástek** má ve schématu i na desce stejnou hodnotu a footprint. Proti BOM se liší C4/C5 (nevadí). Joystick v BOM nesedí do desky. |
| 3 | Odpovídá `production\` desce? | **Ano, všechny soubory.** ZIP je shodný se složkou `gerbers`. |
| 4 | Rotace a polarity | CPL není. Místo něj je `C_osazeni_checklist.csv` a obrázky `C_vrch_pin1.png` a `C_spodek_pin1.png`. |
| 5 | HW proti firmwaru | Všech 32 pinů procesoru sedí s plánem. Firmware ovladače zatím neexistuje, požadavky na něj jsou v kapitole 4. |
| 6 | Napájení a footprinty | Napájení bez P0 a P1. Z footprintů nesedí jen joystick. |

**ERC a DRC:** 0 chyb, 0 nezapojených spojů, schéma odpovídá desce. V nastavení projektu hlásí ERC 2 varování. Po zapnutí všech ignorovaných kontrol jsou to 4 varování DRC a 2 ERC, žádná chyba.

## 3. P1

**OV-01, POTVRZENO: joystick FJ08K-S nesedí do otvorů U7 a U8** (OB-01, OC-01, OD-02)
- **Místo:** `production\Dron_Controler_BOM.csv`, řádek `U7,U8` „COM-09032 (FJ08K-S)“, odkaz na LaskaKit.
- **Důkaz:** výkres výrobce Favor Union, str. 75, proti ploškám na desce:

| | FJ08K-S | Deska (COM-09032) |
|---|---|---|
| Rozteč vývodů | 2,0 mm | 2,54 mm |
| Řada vývodů od středu | 8,6 mm | 10,16 mm |
| Tlačítko | 2 vývody v rohu | 4 vývody nahoře |
| Uchycení | 2 kolíky | 4 kolíky |

- **Dopad:** joystick nejde zapájet. FJ08K-S je plochý posuvný typ, COM-09032 vysoký typ jako na PlayStation.
- **Oprava, vyber jednu:**
  - koupit COM-09032 nebo rozměrově shodný typ, deska beze změny,
  - nechat FJ08K-S a předělat footprint i cesty kolem.
- **Ověření:** přiložit skutečný kus na výtisk desky 1:1. Datasheet COM-09032 rozměrový výkres nemá, footprint je porovnaný jen s knihovnou SparkFun.

**OV-02, POTVRZENO: popisky programovacího konektoru J4 jsou posunuté o jeden pin** (OB-11, OC-02, OD-01)
- **Důkaz:** souřadnice textů a plošek na desce, stejně je to i v `production\`:

| Pin J4 | Skutečný signál | Popisek vedle něj |
|---|---|---|
| 1 | +3V3 | SWCLK |
| 2 | SWCLK | GND |
| 3 | GND | SWDIO |
| 4 | SWDIO | NRST |
| 5 | NRST | nic |

- **Dopad:** zapojení podle potisku nebude fungovat a může poškodit programátor nebo procesor. Měděné spoje jsou správně.
- **Oprava:** posunout všech pět textů o 2,54 mm dolů, „3V3“ navíc přisunout k pinu 1.
- **Bez opravy:** zapojovat jen podle tabulky výše.

## 4. P2

### Deska a osazení

**OV-03, RIZIKO: baterie nemá ochranu proti přepólování ani popisek** (OA-02, OB-03, OC-05)
- J3 pin 1 (+) vede přímo na nabíječku U1. Opačná polarita ji nejspíš zničí.
- Podle fotky baterie LaskaKit a výkresu konektoru polarita sedí, prodejce ji ale nepíše.
- **Oprava:** doplnit `+` a `-` do potisku. Před prvním připojením vždy změřit multimetrem.

**OV-04, RIZIKO: pin EN2 nabíječky snese míň než vstup** (OA-01)
- U1.5 je přímo na `V_BUS`. Snese 7 V, samotný vstup 28 V. Ochranná dioda D2 při velké špičce drží až 9,2 V.
- S běžnou 5V nabíječkou se nic nestane.
- **Oprava:** přepojit U1.5 na síť `OUT`, jak to má výrobce v zapojení. Bez změny desky nabíjet jen z běžného 5V USB.

**OV-05, POTVRZENO: U1 a U4 nejdou spolehlivě zapájet jen páječkou** (OC-03, OC-04)
- Oba mají hlavní plošku pod čipem. U4 přes ni vede výkonovou zem.
- **Oprava:** šablona na stranu B a horká deska, začít touto stranou. Prokovy pod čipy můžou odsát cín, po zapájení zkontrolovat.

**OV-06, RIZIKO: krabička ani držák baterie nejsou navržené** (OC-06)
- Baterie se vejde jen na jedno místo na spodní straně, nejvýš 4 mm od vývodů. Kabel má jen 5 cm.
- **Oprava:** vyzkoušet na papírové maketě 1:1, vývody zastřihnout, pod baterii dát pěnovou nebo plastovou podložku.

### Budoucí firmware ovladače (výrobu desky neblokuje)

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| OV-07 (OD-05) | POTVRZENO | Páky se vracejí do středu. Puštěný plyn by znamenal 50 % a dron by nešel nastartovat. | Plyn počítat přírůstkově, nebo použít jen horní polovinu dráhy. Po zapnutí a ztrátě spojení začínat od 0. |
| OV-08 (OD-04) | POTVRZENO | Limit 20 dBm EIRP ze `SW\README.md` nestačí. Nad 10 dBm platí v EN 300 328 další omezení. | Držet se pod 10 dBm EIRP. S anténou 2 dBi (předpoklad) nastavit rádio nejvýš na +6 dBm. |
| OV-09 (OD-03) | RIZIKO | Procesor nemá krystal. Při použití ExpressLRS se FC nemusí spojit, hlavně v pomalých režimech. | Kalibrovat hodiny, nebo použít vlastní protokol, kterého se to netýká. |

Další drobnost pro firmware: po resetu může levé tlačítko joysticku trvale hlásit stisk, řeší to bit `UCPD1_DBDIS` (OB-02, OD-06). Agenti se neshodli na závažnosti, zařadil jsem to jako P3.

## 5. Starší úkoly a tvrzení

| Položka | Stav | Důkaz |
|---|---|---|
| „`Dron_Controler`: v pořádku, může se objednat“ | **NEPLATÍ** | OV-01, OV-02 |
| Sjednotit C4/C5 (47 nF a 2,2 nF) | OTEVŘENO, jen P3 | Stínění USB je přes 0R přímo na zemi, hodnota nemá elektrický vliv |
| Doplnit pastu pod U1 | **NEPLATÍ** | Pasta tam je, kryje asi 70 % plošky |
| 100 nF u U2 | OTEVŘENO, nepovinné | Na síti VBUS_DATA žádný kondenzátor není |
| Popisky `+`/`-`, DATA/CHG, ON/OFF | OTEVŘENO | Na desce je jen pět textů, všechny u J4 |
| Starý lockfile | VYŘEŠENO | Ve složce není |
| Gerbery jsou zastaralé (CTRL-01) | **NEPLATÍ** | 0 rozdílů proti novému exportu |
| `VINA` bez spoje na `VIN` je správně | PLATÍ | TI spoj z doporučeného zapojení samo odstranilo |
| Odběr rádia 120 mA (CTRL-05) | **NEPLATÍ** | Výrobce uvádí 45 mA |

## 6. Co jsem ověřil a co ne

**Vlastní ověření:**
- shoda všech 11 vrstev, vrtání a ZIPu s deskou,
- rozměry FJ08K-S na výkresu výrobce proti ploškám na desce,
- poloha popisků J4 proti pinům a jejich sítím,
- podmínka spojení ExpressLRS v kódu FC a tolerance hodin v datasheetu procesoru.

Ostatní nálezy jsou od agentů, důkazy mají v souborech A–D.

**Neověřeno:**
- skutečné kusy joysticku, baterie, pigtailu a antény, včetně polarity a zisku,
- sklad a ceny TME (stránky nešly načíst) a inzerát rádia na AliExpressu,
- díly „máš doma“ bez typového označení (vypínač, tlačítka, kondenzátory 22 µF),
- odběr, teploty, šum joysticků a dosah rádia,
- náhled v systému JLCPCB (nic se nenahrávalo).

`pcb-toolkit` a Saturn se nepoužily, výpočty dělaly vlastní skripty. Výdrž na baterii vychází odhadem na 9 až 13 hodin, firmware ale zatím neexistuje.

## 7. Volby při objednávce

Až budou oba P1 vyřešené:
- 4 vrstvy, 1,6 mm, povrch **ENIG**, **zelená** maska (mezi piny U4 je jen 0,11 mm masky), elektrický test, šablona na stranu B.
- V náhledu zkontrolovat 4 vrstvy, 8 podlouhlých otvorů a popisky u J4.

## 8. První zapnutí

Celý postup s hodnotami a podmínkami STOP je v `D_firmware_radio.md`, kapitola 7. Hlavní zásady:
1. Změřit zkraty a polaritu kabelu baterie.
2. Poprvé zapnout ze zdroje s omezením proudu, ne z baterie.
3. Programátor zapojit podle tabulky v kapitole 3, ne podle dnešního potisku. Desku přes J4 nenapájet.
4. Rádio nezapínat bez antény.
5. První zkoušky plynu dělat **bez vrtulí**.

## 9. Soubory

| Soubor | Obsah |
|---|---|
| `A_napajeni.md`, `A_vypocty.csv` | napájení, nabíjení, baterie, teplo |
| `B_soucastky.md`, `B_bom.csv` | součástky, piny, footprinty, dostupnost |
| `C_vyroba.md`, `C_osazeni_checklist.csv`, `C_*.png` | výrobní data, osazení, mechanika |
| `D_firmware_radio.md` | procesor, rádio, plán pinů, oživení |
