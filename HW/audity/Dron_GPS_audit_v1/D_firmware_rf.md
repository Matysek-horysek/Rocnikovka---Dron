# GPS audit v1 – D: anténa, kompas, návaznost na FC, firmware

- **Podklad:** `HW/Dron_GPS/Dron_GPS.kicad_pcb` (sha256 `2f7d034b…`, kopie), aktuální deska FC, zdrojový kód `SW/Betaflight`.
- **Dokumenty:** SAM-M10Q datasheet UBX-22013293 R05 (DS), SAM-M10Q integrační manuál UBX-22020019 R02 (IM, stažen z u-blox.com), popis rozhraní M10 SPG 5.10 UBX-21035062 R03 (ID), QMC5883L datasheet v repu.
- **Metoda:** jen čtení. Geometrii a matice počítaly vlastní skripty (`pcb-toolkit` není k dispozici). Firmware jsem nepřekládal, na hardwaru se nic neměřilo.

## Závěr

**V této oblasti není P0 ani P1. Zapojení modulu, kompasu a kabelu k FC sedí.** Tři věci je dobré vědět předem:

1. **Šipka `FWD` na desce míří doprava, ke konektoru J1, ne nahoru** (GD-01). Správné nastavení je proto **`align_mag = CW270FLIP`**.
2. Deska 30 × 30 mm je pro anténu menší, než u-blox doporučuje (GD-02). Bude fungovat, ale s horším příjmem.
3. Po nahrání firmwaru je GPS vypnutá a kompas má špatné natočení (GD-03). Obojí se musí nastavit.

| ID | Záv. | Stav | Nález | Mění desku? |
|---|---|---|---|---|
| GD-01 | P2 | POTVRZENO | Šipka FWD míří k J1 (+x), zadání auditu počítalo se směrem nahoru | ne, pokud směr vyhovuje |
| GD-02 | P2 | POTVRZENO (velikost), RIZIKO (dopad) | Zem 30 × 30 mm, u-blox varuje pod 40 × 40 mm | volitelně |
| GD-03 | P2 | POTVRZENO | `config.h` nezapíná GPS a nenastavuje natočení kompasu | ne, firmware |
| GD-04 | P3 | POTVRZENO | Spoje a prokovy pod modulem, manuál je nechce | ne |
| GD-05 | P3 | POTVRZENO | Napájecí spoj vede pod středem kompasu | volitelně |
| GD-06 | P3 | POTVRZENO | V_BCKP na 3V3: žádná záloha, každý start je studený | ne |
| GD-07 | P3 | RIZIKO | Signály na J1 nemají ochranu proti ESD | ne |
| GD-08 | P3 | RIZIKO | 10 Hz ve firmwaru, modul má se 4 systémy výchozí maximum 4 Hz | ne, firmware |
| GD-09 | P3 | POTVRZENO | Dokumentace na několika místech nesedí | ne |

---

## Nálezy

### GD-01 | P2 | POTVRZENO | Šipka FWD míří ke konektoru, ne nahoru
- **Místo:** text `FWD ↑`, F.Silkscreen, kotva (129,7; 79,3) mm, střed asi (130,3; 81,9) mm.
- **Důkaz:**
  - Text je otočený o 270°, takže „↑“ na desce ukazuje doprava (+x v KiCadu), k hraně s J1.
  - Ve výrobním souboru `production/gerbers/Dron_GPS-F_Silkscreen.gto` vede šipka z (129,83; 83,78) do (130,59; 83,78) a hrot má v x = 130,59.
- **Dopad:**
  - Kdo pojme směr letu jako „nahoru v KiCadu“, nastaví `CW0FLIP` a kompas bude ukazovat o 90° vedle.
  - Při montáži podle šipky vychází kabel z J1 dopředu.
- **Oprava:** když montáž s kabelem dopředu vyhovuje, stačí `align_mag = CW270FLIP`. Když ne, otočit text před výrobou, nebo desku otočit a použít hodnotu z tabulky v kapitole Kompas.
- **Ověření:** pohled na `HW/renders/Dron_GPS_top.png` nebo na hotovou desku; pak zkouška kompasu v oživení, krok 7.

### GD-02 | P2 | Malá zemní plocha pro anténu
- **Místo:** obrys 102–132 × 67,5–97,5 mm (30 × 30 mm).
- **Důkaz:** IM str. 60 uvádí optimum 50 × 50 mm a „Significant degradation in performance occurs with a ground plane smaller than 40 x 40 mm“.
- **Dopad:** nižší zisk antény, slabší signál a delší hledání polohy. O kolik, výrobce neuvádí, číslo tedy nemám.
- **Pokus o vyvrácení / proč ne P1:** hotový modul Matek M10Q-5883 (u-blox M10 + QMC5883L) má jen 20 × 20 mm (https://www.mateksys.com/?portfolio=m10q-5883). Malá deska tedy příjem neznemožní.
- **Oprava:** pro prototyp nechat. Pokud se deska bude měnit, zvětšit ji aspoň na 40 × 40 mm s modulem uprostřed.
- **Ověření:** venku pod volnou oblohou zapsat dobu do polohy, počet satelitů a sílu signálu C/N0 (všechno vypíše `status` v CLI).

### GD-03 | P2 (firmware) | POTVRZENO | GPS je po nahrání vypnutá a kompas má výchozí natočení
- **Místo:** `SW/Betaflight/src/config/configs/HORNET_KM_F405/config.h`.
- **Důkaz:**
  - `config.h` nedefinuje `DEFAULT_FEATURES`; výchozí hodnota je 0 (`config/feature.h:25-26`). GPS úlohy běží jen s `FEATURE_GPS` (`fc/tasks.c:633`).
  - `config.h` nedefinuje `MAG_ALIGN`, platí tedy `ALIGN_DEFAULT` (`sensors/compass.c:100-101`), což se chová jako `CW0`. Kompas je ale zespodu, potřebuje `FLIP`.
  - `imuIsHeadingValid()` vrací `true`, jakmile je kompas zkalibrovaný (`flight/imu.c:217-222`). Špatné natočení nepozná.
- **Dopad:** GPS se nenajde, dokud se nezapne. S kalibrovaným, ale špatně natočeným kompasem může GPS Rescue letět špatným směrem.
- **Proč ne P1:** natočení už je jako úkol v `HORNET_KM.md:58` a vše jde nastavit bez překladu. Chybí jen konkrétní hodnota.
- **Oprava:** v CLI `feature GPS`, `set align_mag = CW270FLIP`, `save`. Trvale v `config.h`: `#define DEFAULT_FEATURES (FEATURE_GPS)` a `#define MAG_ALIGN CW270_DEG_FLIP`. Zároveň snížit I2C na 400 kHz podle FD-04 (`set i2c1_clockspeed_khz = 400`).
- **Ověření:** `feature`, `get align_mag`, `status`, potom zkouška světových stran.

### GD-04 | P3 | POTVRZENO | Spoje pod modulem
- **Důkaz:** IM str. 61: pod modulem nemají vést signály a signál má měnit vrstvu nejblíž 20 mm od modulu. Na desce jsou pod modulem krátké spoje na F.Cu a prokovy 3V3 (112,2; 80,6), (112,2; 82,5) a TIMEPULSE (115,1; 87,5). Na B.Cu pod ním vede I2C, UART a TIMEPULSE. Doporučených 20 mm se na desku 30 mm nevejde.
- **Dopad:** malý. Zem v In1 je pod modulem plná z 99 % a pod modulem je 12 GND prokovů, spodní signály jsou tedy odstíněné.
- **Oprava:** neměnit.

### GD-05 | P3 | POTVRZENO | Napájecí spoj pod kompasem
- **Místo:** B.Cu, `+3V3_GPS`, spoj (109,83; 93,28) → (111,33; 93,28), 0,25 mm od středu U2.
- **Důkaz:** datasheet QMC5883L, kap. 4.4, nedoporučuje vodivé spoje pod čipem v žádné vrstvě. Spoj napájí jen samotný kompas. Při špičce 2,6 mA a vzdálenosti 1 mm vychází 0,52 µT, při průměru 0,85 mA 0,17 µT. Vodorovná složka zemského pole je asi 20 µT.
- **Dopad:** nejhůř asi 1,5°, běžně 0,5°. Posun je stálý, kalibrace ho z velké části odstraní.
- **Oprava:** neměnit. Při příští verzi vést VDDIO kolem čipu.

### GD-06 | P3 | POTVRZENO | V_BCKP nemá zálohu
- **Místo:** U1.3 na `+3V3_GPS`.
- **Důkaz:** IM str. 57: záloha funguje jen s nezávislým zdrojem, jinak nechat pin volný. Na desce je spojený s hlavním napájením.
- **Dopad:** nic se nepoškodí (3,3 V je v rozsahu 1,65–3,6 V), jen po každém vypnutí začíná modul od nuly. DS str. 5: studený start typicky 23 s při dobrém signálu, horký 1 s. S malou deskou počítat s delším časem.
- **Oprava:** pro prototyp neměnit.

### GD-07 | P3 | RIZIKO | Signály na konektoru bez ochrany
- **Důkaz:** D1 chrání jen `+5V`. `GPS_TX`, `GPS_RX`, `SDA`, `SCL` jdou z J1 rovnou do čipů, bez TVS a sériových odporů.
- **Dopad:** výboj při zapojování kabelu může poškodit modul nebo kompas.
- **Oprava:** kabel zapojovat jen bez napájení a po dotyku uzemněného předmětu.

### GD-08 | P3 | RIZIKO | Frekvence 10 Hz
- **Důkaz:** Betaflight nastavuje 10 Hz (`pg/gps.c`, `gps_update_rate_hz = 10`). DS str. 5: se 4 systémy je výchozí maximum 4 Hz, s GPS + Galileo 10 Hz.
- **Dopad:** poloha může chodit pomaleji nebo nepravidelně. Jaké systémy po konfiguraci opravdu zůstanou zapnuté, jsem jen ze zdrojáků neověřil.
- **Oprava:** po oživení zkontrolovat skutečnou frekvenci; při potížích `set gps_update_rate_hz = 5`.

### GD-09 | P3 | POTVRZENO | Dokumentace
| Kde | Co tam je | Správně |
|---|---|---|
| `SW/README.md:29` | GPS „výchozí 38400 Bd“ | **9600 Bd** podle DS str. 15, tab. 18. Hodnota 38400 je v obecném popisu čipu M10 (ID str. 173), pro tento modul platí jeho datasheet. Betaflight si poradí s oběma |
| `SW/README.md:27,29` | GPS a kompas ✅ | podpora v kódu je, ale chybí `feature GPS` a `align_mag` (GD-03) |
| `SW/Betaflight/HORNET_KM.md:58` | natočení „podle toho, jak bude deska na stožáru“ | doplnit `CW270FLIP` pro šipku dopředu |
| `HW/problemy_HW_vs_dokumentace.md:20` | GPS deska má vlastní pull-upy | nemá, jsou jen na FC (2k2) |
| `HW/problemy_HW_vs_dokumentace.md:46` | GPS bez baterie neběží | běží i z USB; správně je to na ř. 102–103 téhož souboru |

---

## Co je v pořádku

### Modul SAM-M10Q
- **Poloha:** střed modulu (117; 82,5) je přesně ve středu desky, ke všem hranám zbývá 7,25 mm.
- **Okolní díly:** IM str. 60 chce díly vyšší než 3 mm aspoň 10 mm od antény. Shora je jen LED D2, nízká a asi 6 mm od rohu modulu. J1 je zespodu za zemní plochou.
- **Nad modulem:** nic vodivého (kov, karbon, baterie, kabely). Plastový kryt nejblíž 5 mm (IM str. 60).
- **Rušení od rádia:** odhad pro 12 dBm na 2,4 GHz ve vzdálenosti 10 cm je asi −5 dBm u antény, IM str. 61 uvádí odolnost 0 dBm. Držet aspoň 10 cm.
- **UART:** U1.13 TXD → `GPS_TX`, U1.14 RXD → `GPS_RX`. RESET_N, EXTINT, SDA a SCL modulu jsou volné, DS (tab. 9) to dovoluje.

### Start modulu (safeboot)
- **Nehrozí.** Modul vstoupí do safeboot, jen když je pin při startu v nule. Vnitřní pull-up je nejvýš 72 kΩ (DS tab. 13), proti R2 = 1 MΩ vychází aspoň 3,08 V. Hranice pro log. 1 je 2,24 V. Kapacita hradla Q1 zpozdí náběh jen o mikrosekundy.
- Bod `SAFEBOOT_N1` je jen ploška. Při zapnutí se jí nedotýkat, spojení s GND by safeboot vyvolalo.
- **LED D2** neznamená polohu, ale platný čas: bliká 1× za sekundu na 0,1 s (ID str. 172). Při zapnutí může krátce bliknout, to je normální.

### Kompas
- **Vzdálenosti od středu U2:** J1 asi 18 mm, LED D2 24 mm, C6 3,3 mm, C7 3,6 mm, C8 6,3 mm, hrana modulu U1 3,3 mm (na druhé straně desky). Kondenzátory tam být musí. Stálý vliv modulu odstraní kalibrace.
- **Proudy:** napájení modulu vede jinudy (IC1 → prokov 118,9; 74), pod kompasem není.
- **Montáž:** aspoň 10 cm od silových kabelů, ESC a motorů (doporučuje i Matek). Odhad pro 40 A a vodiče 10 mm od sebe: 8 µT na 10 cm, 2 µT na 20 cm. Kabely baterie zkroutit, šrouby u desky z nylonu nebo mosazi.

**Výpočet natočení** (modul nahoru, kompas zespodu):
- Osy čipu podle datasheetu, obr. 2 a tab. 5: +X od pinů 13–16 k pinům 5–8, +Y od pinů 1–4 k pinům 9–12, +Z ven z čipu.
- Na desce to je: +X = dolů v KiCadu, +Y = doleva, +Z = k zemi.
- Betaflight chce X dopředu, Y doleva, Z nahoru. Ovladač QMC5883L osy nemění (`compass_qmc5883.c`, čtení X, Y, Z přímo).
- Se šipkou dopředu (+x): `X = −y`, `Y = −x`, `Z = −z`. To je přesně `CW270_DEG_FLIP` (`boardalignment.c`).
- Souhlasí to s modulem Matek: šipka kompasu dopředu = CW270 Flip, dozadu = CW90 Flip.

| Kam míří předek dronu na GPS desce (pohled shora v KiCadu) | `align_mag` |
|---|---|
| **doprava, k J1 = podle šipky** | **`CW270FLIP`** |
| nahoru | `CW0FLIP` |
| **doleva, od J1 = deska namontovaná hranou s J1 dozadu** (kabel jde dozadu, šipka taky) | **`CW90FLIP`** |
| dolů | `CW180FLIP` |

**Vztah ke směru letu FC:** žádný. `GYRO_1_ALIGN CW180` převádí osy gyra na osy dronu, `align_mag` převádí osy kompasu na tytéž osy dronu. Otočení FC doleva se do něj nepočítá. Pozor jen na `align_board_yaw`: to se přičítá i ke kompasu, má zůstat 0.

### J1 (GPS) proti J2 (FC)
| Pin | GPS J1 | FC J2 | Kam na FC |
|---|---|---|---|
| 1 | +5V | +5V_SYS | napájení |
| 2 | GND | GND | |
| 3 | GPS_RX (U1.14 RXD) | GPS_RX | PA9 = USART1_TX |
| 4 | GPS_TX (U1.13 TXD) | GPS_TX | PA10 = USART1_RX |
| 5 | SDA_CMPS | I2C1_SDA | PB7 |
| 6 | SCL_CMPS | I2C1_SCL | PB6 |

- TX a RX jsou překřížené správně už na desce. Kabel musí být **1:1**, oba konektory mají stejný footprint a oba jsou zespodu.
- Hotové kabely JST-GH bývají i zrcadlové (1 na 6). Takový by přivedl 5 V na SCL kompasu. Před zapojením propípat.

### I2C
- Adresy se nebijí: kompas 0x0D, BMP280 0x76.
- Pull-upy jen na FC, 2k2. Náběh při 100 pF je 186 ns, limit pro 400 kHz je 300 ns, ten vychází asi na 160 pF celkem. Kabel držet do 30 cm.
- Výchozích 800 kHz řeší FD-04.

### Firmware
- **M10:** podporovaný (`io/gps.c:507`, větve `ubloxM9orAbove`).
- **Port a protokol:** `GPS_UART` = USART1 se použije jako výchozí `gps_uart` (`pg/gps.c`), protokol u-blox, automatická konfigurace zapnutá, cílová rychlost 57600.
- **Rychlost:** firmware zkusí 57600, pak 9600 a výš, a modul přepne na 57600 (`io/gps.c:1028-1112`). Najde ho tedy z 9600 i z 38400.
- **Kompas:** `USE_MAG_QMC5883` se v `common_post.h:222-228` rozvine na varianty L i P. P se hledá na adrese 0x2C, firmware tedy zvládne obě.
- **GPS Rescue:** potřebuje domovskou polohu, platný směr a výšku (`gps_rescue_multirotor.c:575`). Směr dá zkalibrovaný kompas, bez něj až GPS za letu. Kompas tedy není povinný, ale špatně natočený je horší než žádný.

## Starší tvrzení a úkoly
| Tvrzení | Stav | Důkaz |
|---|---|---|
| 1 MΩ na TIMEPULSE nezpůsobí safeboot | PLATÍ | výpočet výše, 3,08 V proti 2,24 V |
| Na GPS desce nejsou pull-upy I2C, stačí 2k2 na FC | PLATÍ | netlist, náběh 186 ns při 100 pF |
| FC J2 ↔ GPS J1 sedí 1:1 | PLATÍ | tabulka pinů |
| GPS má výchozích 38400 Bd | NEPLATÍ | DS tab. 18: 9600 Bd |
| Zdroj pro V_BCKP | OTEVŘENO, volitelné | GD-06 |
| Kompas musí být L, ne P | ČÁSTEČNĚ | firmware umí oba; shodu zapojení P s deskou jsem neověřil, proto kupovat L |
| Šipka FWD míří nahoru (zadání auditu) | NEPLATÍ | GD-01 |

## První oživení
Kdykoli výsledek nesedí: **STOP**, odpojit napájení a hledat příčinu.

| Krok | Co udělat | Očekávat | STOP, když |
|---|---|---|---|
| 1 | Bez napájení změřit odpor +5V–GND a 3V3–GND | žádný zkrat | pod 100 Ω |
| 2 | Propípat kabel 1–1 až 6–6 a sousední piny | 1:1, sousedé nespojení | zrcadlový kabel |
| 3 | Zdroj 5 V s limitem 100 mA na J1.1 a J1.2, bez FC | 3V3 = 3,2–3,4 V, odběr řádově 15–30 mA | limit sepne, něco hřeje. Když limit sepne jen při startu, zkusit 200 mA (náběh modulu až 100 mA) |
| 4 | Změřit `SAFEBOOT_N1` proti GND, sondou s vysokou impedancí až po startu | v klidu blízko 0 V, po získání času krátké pulzy | – |
| 5 | Vypnout, připojit k FC. V CLI `feature GPS`, `set align_mag = CW270FLIP`, `set i2c1_clockspeed_khz = 400`, `save` | FC naběhne normálně | FC se resetuje |
| 6 | `status` | řádek `GPS: connected … configured, version = M10`, rychlost 57600; kompas QMC5883 nalezen, I2C chyby 0 | kompas chybí nebo chyby přibývají |
| 7 | Zkalibrovat kompas venku, dál od kovu (rychle otáčet do všech stran, asi 30 s). Pak namířit předek na S, V, J, Z podle buzoly | 0, 90, 180, 270°, každý do ±10° | posun o 90/180° nebo opačný směr otáčení = špatné `align_mag` |
| 8 | Venku pod volnou oblohou počkat na polohu | desítky sekund až pár minut, LED bliká 1× za sekundu | do 10 minut nic |
| 9 | Bez vrtulí krátce přidat plyn a sledovat směr | změna do 10° | větší skok: dát desku dál od kabelů |

Před nahráváním přes USB DFU GPS odpojit (FD-03).

## NEOVĚŘENO
- **Skutečný zisk antény** na 30 × 30 mm, výrobce ho neuvádí. Ukáže až měření venku.
- **Magnetické vlastnosti** J1, stínění SAM-M10Q a koncovek kondenzátorů, dokument JST se nepodařilo stáhnout. Vyzkoušet slabým magnetem na volném kusu.
- **Shoda pinů QMC5883P** s deskou, datasheet se nepodařilo otevřít.
- **Překlad firmwaru a chování na hardwaru**, včetně skutečné frekvence GPS (GD-08).
- **Délka kabelu a výška stožáru**, v projektu nejsou uvedené.
