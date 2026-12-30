# FC-C: deska Dron (letový kontrolér) – výroba, osazení, mechanika, firmware

**Závěr: holá deska je vyrobitelná, žádné P0 ani P1. Před objednáním doporučuji opravit masku U5: změna „U5 mask=0“ se do Gerberu nepromítla a můstky jsou pořád 0,05 mm.** GPS a natočení kompasu je potřeba doplnit ve firmwaru, objednávku to neblokuje.

Souřadnice v mm podle KiCadu (Y dolů). Měřeno z `HW/Dron/production/gerbers` (vlastní čtení Gerberů, limity JLCPCB ze zadání) a z desky.
Přílohy: `FC-C_vrch.png`, `FC-C_spodek.png` (spodek je zrcadlený, jak ho vidíš při pájení; **červená = pin 1, modrá = katoda**), `FC-C_osazeni.csv`.

## Nálezy

| ID | Záv. | Stav | Nález | Mění desku? |
|---|---|---|---|---|
| FC-C-01 | **P2** | POTVRZENO | Maska U5 (IMU) má mezi pady stále jen 0,05 mm, oprava neúčinná | **ano, doporučeno** |
| FC-C-02 | P2 | POTVRZENO (geometrie) | C14 na ESC ve stoje brání zástrčce USB-C | ne, montáž |
| FC-C-03 | P2 | POTVRZENO | GPS po nahrání firmwaru zůstane vypnutá | ne, firmware |
| FC-C-04 | P2 | POTVRZENO | Natočení kompasu je jen v komentáři, firmware použije výchozí | ne, firmware |
| FC-C-05 | P3 | POTVRZENO | Maska U1 a IC1 pod doporučením | volitelně |
| FC-C-06 | P3 | POTVRZENO | Asi 67 mm souběhů s mezerou přesně 0,09 mm | volitelně |
| FC-C-07 | P3 | POTVRZENO | Potisk: R19 přes „5V“/„GND“, chybí pin 1 U7, + u BZ1 pod tělem | volitelně |
| FC-C-08 | P3 | POTVRZENO | Telemetrie ESC je zapojená, ale funkce je ve výchozím stavu vypnutá | ne, firmware |
| FC-C-09 | P3 | POTVRZENO | J3 (SWD) míří dolů k ESC, po složení je nepřístupný | ne, postup |
| FC-C-10 | P3 | POTVRZENO | Dokumentace a dvě makra bez účinku | ne |

### FC-C-01 | P2 | Maska U5 se nezměnila
- **Místo:** U5 (160,21; 72,21), F.Mask.
- **Důkaz:** v `Dron-F_Mask.gts` je mezi otvory 10x **0,050 mm** a 4x 0,095 mm, limit je 0,10 mm. Stejná čísla má audit v1 (FC-03) před úpravou.
- **Příčina:** pady U5 mají `solder_mask_margin 0`, ale leží jen na `F.Cu` a `F.Paste`. Masku otevírá 14 samostatných polygonů `fp_poly` na `F.Mask` (0,69 x 0,45 mm) uvnitř footprintu a na ty nastavení padu nepůsobí.
- **Dopad:** JLCPCB můstky nejspíš vynechá. Pady s mezerou 0,15 mm pak pod LGA neoddělí maska a při ručním osazení snáz vznikne neviditelný mostík. Bez U5 dron nepoletí. P1 to není: pady jsou správně a s malým množstvím pasty se dá osadit i bez můstků.
- **Oprava:** ve footprintu U5 na desce smazat 14 polygonů na `F.Mask`, všem 14 padům zapnout vrstvu `F.Mask` (okraj 0 nechat) a znovu vyexportovat `production` i ZIP. Můstek pak bude 0,15 mm.
- **Ověření:** v novém F.Mask změřit nejmenší mezeru otvorů U5 (≥ 0,10 mm) a zkontrolovat, že je všech 14 padů odkrytých.

### FC-C-02 | P2 | C14 proti USB-C
- **Místo:** ústí J4 na x = 194,5, střed y = 75,38. C14 z ESC v souřadnicích FC: střed (201,0; 67,08), průměr 12,5 mm.
- **Důkaz:** C14 zabírá y 60,8 až 73,3, zástrčka široká asi 12 mm potřebuje 69,4 až 81,4: překryv 3,9 mm. K hraně FC zbývá 0,25 mm. Beze změny od auditu v1.
- **Dopad:** se sloupky kolem 12 mm a C14 nastojato USB ve složeném stavu nezapojíš.
- **Oprava:** C14 pájíš sám, takže ho polož naležato směrem od FC nebo dej na krátké vodiče (izolovat, zajistit proti vibracím). Jinak USB jen před složením.
- **Ověření:** obě desky vytisknout 1:1 a zkusit skutečný kabel a kondenzátor.

### FC-C-03 | P2 | GPS je ve výchozím stavu vypnutá
- **Důkaz:** `config.h` má `USE_GPS` a `GPS_UART`, ale ne `DEFAULT_FEATURES`. `feature.h:25-26` pak použije 0. Přeložená výchozí hodnota je `0x12400000` (RX_SPI, AIRMODE, ANTI_GRAVITY), bit 7 `FEATURE_GPS` chybí. `init.c:794` volá `gpsInit()` jen při zapnuté funkci. `USE_GPS` navíc zapíná už `common_pre.h:249`.
- **Dopad:** GPS se neohlásí, dokud ji nezapneš ručně. Snadno se to splete s vadou desky.
- **Oprava:** `#define DEFAULT_FEATURES (FEATURE_GPS)`, nebo v CLI `feature GPS`, `save`. Ověřeno překladem souboru: hodnota se změní o bit 7.
- **Ověření:** CLI `status` a `feature`.

### FC-C-04 | P2 | align_mag se nikde nenastaví
- **Důkaz:** `CW90FLIP` je jen v komentáři u UARTu. `compass.c:100` bere `MAG_ALIGN`, jinak `ALIGN_DEFAULT` = bez otočení.
- **Hodnota CW90FLIP je správná** (nezávislý přepočet): QMC5883L má podle datasheetu (str. 5) +X k pinům 5–8 a +Y k pinům 9–12. Na GPS desce je na spodku, takže +X míří k dolní hraně a +Y doleva = vpřed. Vychází x = sy, y = sx, z = −sz, což je přesně `CW90_DEG_FLIP` v `boardalignment.c`. Platí pro GPS desku vrchem nahoru a šipkou dopředu.
- **Dopad:** bez nastavení má kompas přehozené osy X/Y a obrácené Z, kurz bude chybný. Pro let s držením pozice nebo návratem je to nebezpečné.
- **Oprava:** `#define MAG_ALIGN CW90_DEG_FLIP` (soubor se s tím přeloží), nebo CLI `set align_mag = CW90FLIP`.
- **Ověření:** po kalibraci otočit dron na sever/východ/jih/západ a porovnat kurz.

### P3 stručně
- **FC-C-05:** U1 má masku rozšířenou o 0,102 mm, k ploše GND zbývá 0,069 mm. IC1 má dva můstky 0,086 mm. Obojí je přístupné páječkou. Oprava: rozšíření 0,05 mm.
- **FC-C-06:** B.Cu, SPI3 SCK/MISO 38,6 mm, SCK/MOSI 23,0 mm, IMU_INT/BUZZER 4,2 mm, DSH3/DSH4 1,7 mm. Limit JLCPCB je 0,09 mm, vyrobit to jde bez rezervy. DRC mlčí kvůli pravidlu `Trace Spacing` 0,09. Nechat zapnutý elektrický test.
- **FC-C-07:** popisek R19 (167; 51,2) překrývá „5V“ a „GND“ u TP9/TP10. J1, J2 a J3 nemají názvy pinů. Orientaci U7 a BZ1 ber z obrázků.
- **FC-C-08:** `ESC_SENSOR_UART` je nastavený, `FEATURE_ESC_SENSOR` ne. Podle potřeby CLI `feature ESC_SENSOR`.
- **FC-C-09:** firmware nahrát přes SWD před složením. Potom už jen USB, propojka JP1 je na vrchu.
- **FC-C-10:** `HORNET_KM.md` uvádí GPS jako zapnutou (platí až po FC-C-03). `USE_RX_EXPRESSLRS_TELEMETRY` a `RX_CHANNELS_AETR` nikdo nečte.

## Kontroly PASS

**Výroba**
| Kontrola | Důkaz |
|---|---|
| Vrtání PTH/NPTH | `Dron-NPTH.drl`: jen H1–H4 (3,2 mm) a dva kolíky J4 (0,65 mm). `Dron-PTH.drl`: 181 prokovů, 7 děr 1,0 mm, 4 sloty. Vše ve správném souboru |
| Sloty USB-C | 0,6 x 1,7 a 0,6 x 1,4 mm, příkaz G85, délka ≥ 2x šířka, pokovené |
| Trasa / prokov / prstenec | min. 0,127 mm; 0,3/0,6 mm; prstenec prokovu 0,15 mm, J4 0,20 mm |
| Mezery | F.Cu a vnitřní vrstvy ≥ 0,126 mm, B.Cu 0,090 mm (FC-C-06), pady U5 0,15 mm |
| Měď k hraně | 0,50 mm na všech vrstvách |
| Obrys | uzavřený, 65 x 50 mm s výřezem |
| Pasta | sedí uvnitř masky, chybí jen u testovacích bodů a JP1, což je správně |
| Potisk | nezasahuje do masky (min. 0,074 mm od otvoru), čára ≥ 0,1 mm, logo je na B čitelné a mimo pady, **šipka FWD míří doleva** |

GND plocha na F.Cu má sama k sobě mezery 0,011 a 0,036 mm (174,26; 70,95 a 171,83; 71,18). Stejná síť, bez vlivu na funkci, JLCPCB se může zeptat.

**Osazení:** 24 součástek s orientací porovnáno s deskou, 0 rozdílů. Proti auditu v1 se změnil jediný pad: U2.28 (PB2) je teď na GND. Diody mají katodu na správné síti (D1 spínací uzel, D2/D3 `+5V_SYS`, D4 `+BATT`, D10 plus bzučáku, LED na GND). R23 se neosazuje.

**Mechanika**
| Kontrola | Důkaz |
|---|---|
| Otvory FC a ESC | 56 x 42 mm, posun všech čtyř stejný (+6,1; −10,7) |
| Sloupky M3 do průměru 6 mm | měď začíná 3,25 mm od středu na všech vrstvách, nejbližší tělo 3,97 mm (D3 u H3) a 4,46 mm (J2 u H4). **Starý nález +5V pod šroubem H3 je vyřešený** (+5V nejblíž 3,47 mm, a to jen na In2) |
| Výška | nejvyšší na spodku je BZ1 (9,5 mm podle footprintu) a lišta J3. Sloupky aspoň 12 mm |

**Firmware**
| Kontrola | Důkaz |
|---|---|
| Piny | všech 32 pinových maker sedí se sítěmi U2. Mimo config zůstává jen HSE, USB, SWD a PB2 (GND) |
| BUSY/RESET rádia | názvy odpovídají `rx_spi_expresslrs.c:32-44`, hodnoty PC2/PC4 sedí s deskou. Starý P1 je opravený |
| `I2C1_CLOCKSPEED 400` | makro existuje (`common_defaults_post.h:30`), typ `uint16_t` v kHz, rozsah 100–1300, ovladač násobí 1000 |
| Kompas | `USE_MAG_QMC5883` zapne ovladače L i P (`common_post.h:222-227`) |
| Rychlost GPS | firmware projde rychlosti sám včetně 9600 Bd (`gps.c:1032`) |
| Časovače a DMA | PC6–PC9 = TIM8 CH1–4, burst DMA2 S1. ADC1 S0, SPI1 S3 a S2, SPI2 DMA1 S4/S3, SPI3 DMA1 S5/S0: bez kolize |
| Pořadí motorů | M1 PC6→ESC2 vzadu vpravo, M2 PC7→ESC1 vpředu vpravo, M3 PC9→ESC4 vzadu vlevo, M4 PC8→ESC3 vpředu vlevo. Sedí s polohou motorových padů pro FWD doleva |
| Gyro | pin 1 vlevo nahoře, +X doprava (dozadu), +Y nahoru (doprava): `CW180_DEG` je správně |
| VBAT / proud | 56k/10k = 6,6x → 66; 0,2 mΩ a 100k = 20 mV/A → 200 |

**Překlad:** překladač pro Betaflight (arm-none-eabi-gcc 13.3) ani `make` nejsou nainstalované, takže **celý firmware se nepřeložil**. Místo toho prošla kontrola syntaxe náhradním ARM GCC 8.3.1 (Microchip XC32): 298 z 305 souborů `src/main` bez chyby, včetně všech závislých na `config.h`, které jsem kontroloval zvlášť (I2C, ELRS, SX1280, motory, GPS, kompas). Zbylých 7 selhalo na chybějících hlavičkách náhradního překladače nebo jde o soubory, které se samostatně nepřekládají.

## Neověřeno
- Sestavení a velikost výsledného `.hex`, chování na hardwaru, `dma show`.
- Natočení gyra a kompasu na skutečné desce (jen výpočet z datasheetů).
- Skutečná výška C14, BZ1, J3 a šířka USB kabelu: konkrétní díly nejsou vybrané.
- Zda JLCPCB můstky 0,05 mm vynechá, nebo se zeptá: nic se nenahrávalo.
- Povrchová úprava není v projektu určená (`Finish: None`). Kvůli LGA a rozteči 0,5 mm zvolit při objednávce ENIG.
