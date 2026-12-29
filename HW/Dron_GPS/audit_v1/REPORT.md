# Dron_GPS – kontrola před objednáním (audit v1)

**Datum:** 29. 12. 2026 | **Deska:** `HW\Dron_GPS\Dron_GPS.kicad_pcb`, uložena 9. 12. 2026 20:12, sha256 `2f7d034b…` | **Repo:** commit `ba04d75` | **KiCad:** 10.0.1
**Účel:** školní prototyp, GPS modul SAM-M10Q s kompasem QMC5883L, 30 × 30 mm, JLCPCB 4 vrstvy. BOM odkazuje na TME a LCSC a CPL neexistuje, proto počítám s **ručním osazením**. Neplatí pro sériovou výrobu.

Kontrola byla jen čtením, nic se neměnilo. Na skutečném hardwaru nic neběželo.

## 1. Verdikt: PODMÍNĚNĚ PŘIPRAVENO

Zapojení je správně a `production\` přesně odpovídá desce. Nenašel jsem žádnou chybu, kvůli které by deska nefungovala (0 P0, 0 P1). Holou desku můžeš objednat tak, jak je, jen si předtím ujasni čtyři věci.

**Před objednáním:**
1. **Sežeň kompas.** QMC5883L má JLCPCB 0 ks (GB-01).
2. **Rozhodni, čím zapájíš U1 a U2.** Páječkou to nejde, je potřeba šablona a pec (GC-01).
3. **Rozhodni, jak desku připevníš.** Nemá žádné montážní otvory (GC-02).
4. **Ujasni si směr montáže.** Šipka FWD míří ke konektoru J1, kabel tedy povede dopředu (GD-01).

**Doporučuji zvážit zvětšení desky na 40 × 40 mm nebo víc s otvory v rozích.** Vyřeší to upevnění i příjem GPS najednou: u-blox píše, že pod 40 × 40 mm se příjem výrazně zhorší (GD-02). Nutné to není, hotové moduly bývají i menší.

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 0 | – |
| P1 | 0 | – |
| P2 | 8 | kapitola 3, po sloučení duplicit |
| P3 | – | v souborech agentů A–D |

## 2. Odpovědi na stejné body jako u ESC a FC

| # | Otázka | Odpověď |
|---|---|---|
| 1 | Co zbylo ze starších úkolů? | Kapitola 4. Nic z toho neblokuje výrobu. |
| 2 | Součástky v BOM | **17 součástek ve 13 řádcích sedí** se schématem i deskou. Chybí jen sklad kompasu, zbytek JLCPCB má. |
| 3 | Odpovídá `production\` desce? | **Ano, všechny soubory.** ZIP je shodný se složkou `gerbers`. |
| 4 | Rotace a polarity | CPL není. Místo něj je `C_osazeni_checklist.csv` a obrázky `C_vrch_pin1.png` a `C_spodek_pin1.png`. |
| 5 | HW proti firmwaru | Zapojení k FC sedí, kabel 1:1. Ve firmwaru chybí zapnutí GPS a natočení kompasu (GD-03). |
| 6 | Napájení a footprinty | V pořádku, bez P0 a P1. |

**ERC a DRC:** 0 chyb, 0 nezapojených spojů, schéma odpovídá desce. Po zapnutí všech kontrol, které projekt ignoruje, přibylo 9 varování DRC a 8 ERC, žádná chyba.

## 3. P2

### Rozhodnutí před objednáním

**GB-01, POTVRZENO: kompas QMC5883L není skladem**
- **Důkaz:** JLCPCB má u C976032 i C192585 0 ks (vlastní dotaz 29. 12.). Sklad LCSC se nepodařilo přečíst.
- **Řešení bez změny desky:** čip z modulu GY-271, nebo novější **QMC5883P**. Podle datasheetu sedí na stejné plošky a Betaflight v repu umí obě verze. JLCPCB má ale i verzi P 0 ks.
- **Pozor:** verze P má otočené osy, vychází pro ni `CW180FLIP`. Na hardwaru to nikdo nezkoušel.
- Čip nebo modul měj v ruce dřív, než zaplatíš desku.

**GC-01, POTVRZENO: U1 a U2 nejdou zapájet páječkou**
- **Důkaz:** pady GPS modulu končí 0,25 mm pod jeho hranou, pady kompasu přesně na hraně pouzdra. Každý je na jiné straně desky.
- u-blox nedoporučuje horkovzdušnou pistoli, opakované přetavení ani pájení modulem dolů.
- **Oprava:** objednat šablonu na obě strany (0,12 mm). Nejdřív zapájet stranu B s kompasem, GPS modul až naposled v peci. Celý postup je v `C_vyroba.md`.

**GC-02, POTVRZENO: deska nemá uchycení**
- **Důkaz:** soubor NPTH nemá ani jeden otvor. Zespodu jsou součástky, nalepit naplocho ji nejde.
- **Oprava:** plastový rámeček s drážkou do 0,8 mm, nebo otvory v nové verzi desky. V okolí kompasu žádné ocelové šrouby.

**GD-01, POTVRZENO: šipka FWD míří ke konektoru J1**
- **Důkaz:** text „FWD ↑“ je na desce otočený o 270°, takže šipka ukazuje v KiCadu doprava.
- **Dopad:** kdo desku namontuje jinak a nezmění nastavení, má kompas vedle.
- **Oprava:** podle zvolené montáže (GPS modul nahoru) nastavit `align_mag` pro QMC5883L:

| Kam míří konektor J1 | `align_mag` |
|---|---|
| dopředu, podle šipky | `CW270FLIP` |
| dozadu | `CW90FLIP` |

Osy čipu, natočení na desce i matice v Betaflightu jsem ověřil sám.

**GD-02, velikost POTVRZENA, dopad RIZIKO: malá zemní plocha pod anténou**
- **Důkaz:** manuál u-blox UBX-22020019 (kapitola o anténě): nejlepší je 50 × 50 mm, pod 40 × 40 mm „significant degradation“. Deska má 30 × 30 mm.
- **Proč to není P1:** příjem bude slabší, ne nulový. Hotové moduly s tímto čipem bývají i menší.
- **Oprava:** větší deska, nebo to nechat a počítat s delším hledáním satelitů.

### Nákup, provoz a firmware

| ID | Stav | Nález | Oprava |
|---|---|---|---|
| GA-01, GB-02 | RIZIKO | Náhradní LDO z BOM (AP2112K, MIC5504) můžou zapnout 3,3 V rychleji, než GPS modul dovoluje. Podle u-bloxu ho to může trvale poškodit. | Koupit **RT9080-33GJ5** (C841192, 2 274 ks). Ne verzi RT9080**N**. |
| GA-02 | RIZIKO | Připojení kabelu pod napětím může na chvíli překročit limit LDO. | Kabel připojovat jen bez napájení. |
| GD-03 | POTVRZENO | Po nahrání firmwaru je GPS vypnutá a natočení kompasu není nastavené. Zkalibrovaný, ale špatně natočený kompas by mohl poslat GPS Rescue špatným směrem. | V CLI `feature GPS`, `set align_mag = CW270FLIP`, `save`, nebo totéž v `config.h`. |

Kompas navíc potřebuje sběrnici I2C na 400 kHz, to je nález FD-04 v auditu FC.

## 4. Starší úkoly a tvrzení

| Položka | Stav | Důkaz |
|---|---|---|
| Popis pinu 1 / +5V u J1 | **OTEVŘENO**, P3 | Na potisku je jen krátká čárka. Kabel před zapojením propípat |
| 100 nF blíž k SAM-M10Q | OTEVŘENO, nepovinné | Nejbližší C3 je 11,5 mm, výrobce vzdálenost nepředepisuje |
| Záloha V_BCKP | OTEVŘENO, nepovinné | Pin je na 3,3 V bez baterie, každý start je studený. Modulu to neškodí |
| Kupovat jen QMC5883L, ne P | **NEPLATÍ** | Verze P sedí na plošky a firmware ji umí, liší se osami |
| AP2112K je plná náhrada LDO | Jen pinově | GA-01 |
| 1 MΩ na TIMEPULSE nespustí safeboot | PLATÍ | Na pinu zůstane aspoň 3,08 V, stačí 2,24 V |
| Výchozí rychlost GPS 38400 (`SW\README.md`) | **NEPLATÍ** | Datasheet uvádí 9600 Bd. Betaflight si ji najde sám |
| FC J2 ↔ GPS J1 sedí 1:1 | PLATÍ | porovnáno pin po pinu |
| `kontrola_pred_objednanim.md`: „GPS se může objednat“ | Platí pro holou desku | kapitola 1 |

## 5. Co jsem ověřil a co ne

**Vlastní ověření:**
- shoda všech 11 vrstev, vrtání a ZIPu s deskou,
- směr šipky a natočení kompasu,
- vypnutá GPS ve firmwaru,
- limit náběhu napětí v datasheetu a požadavek na velikost země v manuálu u-blox,
- sklad kompasu, LDO a GPS modulu (C5443880, 399 ks) v katalogu JLCPCB.

Ostatní nálezy jsou od agentů, důkazy mají v souborech A–D.

**Neověřeno:**
- živé sklady TME, Mouser a LCSC,
- skutečný příjem GPS, náběh 3,3 V a chování QMC5883P na této desce,
- překlad firmwaru a náhled v systému JLCPCB (nic se nenahrávalo),
- jestli konektor J1 není magnetický (stačí zkusit magnetem).

`pcb-toolkit` a Saturn nejsou k dispozici, výpočty dělaly vlastní skripty.

## 6. Volby při objednávce

- 4 vrstvy, 1,6 mm, povrch **ENIG**, zelená maska, šablona na obě strany.
- Ze ZIPu vynechat dva soubory `drl_map` a prázdný `NPTH.drl`, nebo v náhledu zkontrolovat 4 vrstvy mědi a 62 děr.

## 7. První zapnutí

Celý postup v 9 krocích s hodnotami a podmínkami STOP je v `D_firmware_rf.md`. Hlavní zásady:
1. Změřit zkraty na +5V a 3,3 V a propípat kabel 1:1. Zrcadlový kabel by pustil 5 V do kompasu.
2. Desku připojit jen bez napájení.
3. Při zapnutí se nedotýkat testovacího bodu SAFEBOOT.
4. Kompas zkalibrovat venku a směr porovnat s buzolou.

## 8. Soubory

| Soubor | Obsah |
|---|---|
| `A_napajeni.md`, `A_vypocty.csv` | napájení, ochrany, teplo |
| `B_soucastky.md`, `B_bom.csv` | součástky, piny, footprinty, dostupnost |
| `C_vyroba.md`, `C_osazeni_checklist.csv`, `C_*.png` | výrobní data, osazení, uchycení |
| `D_firmware_rf.md` | anténa, kompas, firmware, oživení |
