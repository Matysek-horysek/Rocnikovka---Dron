# Kontrola všech 4 desek před objednáním (21. 12. 2026)

Stav desek podle commitu `71dc638` (ESC 6 vrstev). Co se kontrolovalo:
- ERC a DRC v KiCadu 10.0.7, jednou s nastavením projektu a jednou se zapnutými ignorovanými pravidly,
- zapojení každého čipu pin po pinu podle datasheetů v `HW/*/datasheets`,
- výpočty zdrojů (kompenzace TPS54331, LDO), bočník, prokovy a měď ve výkonové části ESC,
- Gerbery v `production` proti aktuální desce,
- návaznost konektorů mezi deskami a zapojení proti firmwaru (Betaflight, AM32, ovladač).

Teplotu jsem jen odhadl výpočtem. Na skutečném hardwaru zatím nic neběželo.

## Verdikt

| Deska | Stav |
|---|---|
| `Dron` (FC) | **Může se objednat.** Před objednáním znovu vyexportovat Gerbery |
| `Dron_Controler` | **Může se objednat** |
| `Dron_GPS` | **Může se objednat** |
| `Dron_ESC` | **Zatím ne.** Bez opravy bodu 1 se motory neroztočí |

---

## 1. `Dron_ESC`: nutné opravit

1. **Chybí 12 bootstrap diod u budičů FD6288Q (`U5`, `U7`, `U10`, `U12`).**
   FD6288 je uvnitř nemá. Ve funkčním diagramu (datasheet str. 5) žádná dioda není a typické zapojení (str. 4) má externí `DBS`.
   Bez nich se horní tranzistory nesepnou a **motory se neroztočí**.
   Zapojení: anoda → `+10V_DRV`, katoda → `VB1` (pin 20), `VB2` (pin 17), `VB3` (pin 14), co nejblíž budiči.
   Typ: Schottky ≥ 40 V, např. `BAT46W` nebo `RB160M-60` (SOD-323).
2. **Málo prokovů na fázích motorů.**
   Horní tranzistory jsou na `F.Cu`, dolní na `B.Cu` a plošky motorů na `F.Cu`.
   Každou fázi mezi vrstvami spojuje jen **7–11 prokovů** (vrták 0,3 mm), naměřeno pro všech 12 fází.
   S mědí 35 µm (1 oz) to vydrží zhruba 10 A na fázi. Pro 30–35 A je potřeba aspoň 25–30 prokovů na fázi, co nejblíž tranzistorům.
   Při objednávce zkontrolovat **vnitřní měď aspoň 1 oz** (výchozí bývá 0,5 oz). Ve vnitřních vrstvách jsou plochy `+BATT` (In4) a `GND` (In1).
   Kolik prokovů je opravdu potřeba, záleží na motorech a vrtulích. Ty zatím nejsou určené.
3. **Výrobní soubory úplně chybí.** Složka `production` (Gerbery, vrtání, BOM) pro ESC neexistuje.
4. **`C14` 1000 µF:**
   - v BOM chybí napětí, má být aspoň 25 V (lépe 35 V) low-ESR.
   - Je to stojatý kondenzátor o průměru 12,5 mm, vysoký asi 20 mm. Asi 7 mm zasahuje pod desku FC (FC končí na x ≈ 208 mm v souřadnicích ESC, kondenzátor je na x 200,9–213,4 mm).
   - Buď ho položit naležato, nebo použít distanční sloupky vyšší než kondenzátor.

## 2. `Dron_ESC`: doporučené (levné, nejsou nutné)

- **`D3` (SMF5V0A na `/CURR_SENSE`) neosazovat (DNP).** Výstup INA139 má odpor 100 kΩ, takže svod TVS (µA) zkreslí měření o jednotky ampér. ADC na FC chrání `R18` + `D7`.
- **Rezistory gate–source 10–47 kΩ** u všech 24 tranzistorů (datasheet FD6288 je má jako `R2`). Drží tranzistory zavřené, dokud nenaběhne `+10V_DRV`.
- **Bootstrap kondenzátory** `C27/C28/C30…` z 220 nF na 470 nF–1 µF (stejné pouzdro). `BSC028N06LS3` má velký náboj gate.
- **LDO `U3` NCP718:** z 10 V na 3,3 V pro 4 procesory je to asi 0,3 W. Pouzdro má 235 °C/W, takže se ohřeje asi o 70 °C. Pomůže rezistor asi 68 Ω (0805) před vstupem LDO, nebo víc mědi kolem.
- **Pull-up 4,7 kΩ** z `/ESC_TLM_ALL` na `+3V3_ESC`. AM32 má pin jako open-drain s vnitřním pull-upem, funguje to i bez něj, ale s ním je signál čistší.
- **Blokovací kondenzátory VCC budičů** (`C26, C44, C62, C80`) 10 µF místo 4,7 µF.
- **Potisk:** `+`/`-` u `J2`, označení `M1–M4` u plošek motorů, reference `U8/V1/W1` (ESC2) přejmenovat (koliduje s `U` = čip).

Ověřeno a v pořádku: piny STM32G071KBU6N (varianta N) odpovídají skupině `G0_G` v AM32 (fáze, komparátory, vstup DShot PA6, telemetrie PB6, napětí PA5). Logika FD6288 je neinvertovaná. Bočník `R4` (Bourns `CSS2H-3920R-L200FE`, 0,20 mΩ) má měřicí piny zapojené správně (VIN+ na straně baterie). Převod proudu je 0,20 mΩ × 1 mA/V × 100 kΩ = **20 mV/A** (`ibata_scale = 200`), takže #7 je vyřešené. Dělič baterie je 33k/3,3k. Kompenzace zdroje 10 V je stabilní (přechod asi 19 kHz, fázová rezerva asi 65°). DRC hlásí 0 chyb.

## 3. `Dron` (FC): v pořádku

- Všechny piny MCU sedí s Betaflightem. ERC je čisté.
- DRC chyby jsou jen kosmetické:
  - Tenká cesta `+BATT` (0,127 mm, měření napětí) na `In2.Cu` vede přes zakázanou oblast pod spínaným zdrojem. Elektricky nevadí, ale je lepší ji přesunout nebo upravit zakázanou oblast.
  - `H2` se dotýká zakázané oblasti na `F.Cu`. Otvor nemá měď, nevadí.
  - USB-C `J4` má mezeru 0,194 mm místo 0,2 mm (standardní pouzdro z KiCadu).
- **Kompenzace TPS54331 (5 V) není nutné měnit.** Podle rovnic 20–28 z datasheetu vychází se stávajícími `29,4 kΩ / 1 nF / 47 pF` a 2× 47 µF přechod asi 19 kHz, což je stabilní. Hodnoty `49,9 kΩ / 4,7 nF / 39 pF` jsou z tabulky pro 2× 33 µF a jsou jen volitelné.
- Doporučeno: 10 kΩ z `PB2` (BOOT1) na GND. Není kritické, Betaflight umí přejít do DFU i příkazem.
- Gerbery v `production` jsou ze stejného commitu jako deska, jen exportované s jiným nastavením. Po úpravách stačí znovu vyexportovat.

## 4. `Dron_Controler`: v pořádku

- **TPS63021:** `VINA` není spojené s `VIN`. Odpovídá to datasheetu, TI ten spoj od revize G záměrně odstranilo ze všech zapojení. Cívka 2,2 µH je podle datasheetu v pořádku pro malý proud.
- BQ24072 je zapojený správně: nabíjení asi 330 mA, vstup asi 470 mA. Nabíjí se jen přes `J2`, `J1` je jen pro data.
- DRC: `L1` leží v zakázané oblasti, která je pod cívkou záměrně. Mezera u USB-C je stejná jako u FC. Obojí nevadí.
- Měď v Gerberech odpovídá aktuální desce.
- Ve schématu je u `C4/C5` pořád `47nF 2kV`, v BOM už je `2,2 nF`. Sjednotit.

## 5. `Dron_GPS`: v pořádku

- Piny SAM-M10Q, QMC5883L i RT9080 sedí s datasheety.
- `TIMEPULSE` s 1 MΩ na GND nezpůsobí start v režimu safeboot (vnitřní pull-up je silnější).
- Na GPS desce nejsou pull-upy I2C, stačí ty na FC (2k2). Poznámka v `problemy_HW_vs_dokumentace.md`, že GPS deska má vlastní pull-upy, neplatí.
- Měď v Gerberech odpovídá aktuální desce.

## 6. Mezi deskami

- **FC `J1` ↔ ESC `J1`:** pinout sedí. Kabel musí být **1:1** (propípat pin 1 na pin 1 až 8 na 8). Na ESC jsou `DSH1/DSH2` prohozené (pin 3 = ESC2, pin 4 = ESC1). **Betaflight `config.h` je nastavený pro FWD doleva (užší stranou vpřed podle ESC):** `M1 = PC6 (ESC2)`, `M2 = PC7 (ESC1)`, `M3 = PC9 (ESC4)`, `M4 = PC8 (ESC3)` a `GYRO_1_ALIGN CW180_DEG`.
- **FC `J2` ↔ GPS `J1`:** sedí 1:1.
- Montážní otvory 56 × 42 mm jsou na FC i ESC stejné.
- **Směr letu FWD:** rozhodnuto letět **užší stranou vpřed (doleva podle šipky na ESC)** — šipku na FC otočit při úpravě FC.
- ESC procesory jdou programovat přes SWD body: ESC1 `TP10/TP11` (NRST `TP8`) a ESC2 `TP14/TP15` (NRST `TP12`) nahoře, ESC3 `TP18/TP19` (NRST `TP16`) a ESC4 `TP22/TP23` (NRST `TP20`) dole. Napájení přes `J2` s proudovým limitem (0,2–0,5 A) a osazeným `C14`, případně 10 V do `AUX_+10V` na **`TP6`** (shora) / **`TP3`** (zdola) — **NIKDY ne na `TP9` (to je `/DSH1`)**!

## Co je potřeba doplnit

- Jaké budou **motory a vrtule** a kolik ampér má ESC vydržet. Podle toho se určí počet prokovů a tloušťka mědi.
