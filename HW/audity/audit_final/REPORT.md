# Závěrečná kontrola před objednáním: ESC, FC, GPS, ovladač

**Datum:** 29. 12. 2026 | **KiCad:** 10.0.1 | **Repo:** desky ve stavu commitu `869e563`, FC navíc s necommitovaným schématem | Platí pro školní prototyp, ne pro sériovou výrobu.

Kontrola byla jen čtením. Vedle ERC, DRC a výrobních dat tentokrát zahrnula i délky tras, jejich vzájemnou polohu a rušení. Nic se neměřilo na hardwaru.

## 1. Verdikt

| Deska | Verdikt | Co udělat před objednáním |
|---|---|---|
| **GPS** | **VYROBIT PROTOTYP** | Na desce nic. Nejdřív sehnat kompas. |
| **Ovladač** | **VYROBIT PROTOTYP** | Na desce nic. Přiložit skutečný joystick na výtisk 1:1. |
| **ESC** | **PODMÍNĚNĚ PŘIPRAVENO** | Na desce nic. Správně nastavit objednávku a projít natočení dílů (kapitola 3). |
| **FC** | **PODMÍNĚNĚ PŘIPRAVENO** | Dvě malé opravy desky a nový export (kapitola 2). |

| Závažnost | Počet | Co to je |
|---|---|---|
| P0 | 0 | – |
| P1 | 2 | natočení dílů v objednávce ESC, chybný pokyn ve specifikaci firmwaru ESC. Ani jeden není chyba desky. |
| P2 | kapitoly 2 až 5 | po sloučení duplicit |
| P3 | – | v souborech jednotlivých částí |

**ERC a DRC:** u všech čtyř desek 0 chyb a 0 nezapojených spojů. **Výrobní soubory:** gerbery a vrtání všech desek mají 0 rozdílů proti čerstvému exportu a ZIP odpovídá složce `gerbers`.

## 2. FC: opravit před objednáním

Bez oprav by deska nejspíš fungovala. Obě věci se ale po výrobě napravit nedají a oprava je krátká.

### F-01, P2, POTVRZENO: +3,3 V pro část procesoru drží na pruhu 0,25 mm
- **Místo:** vrstva In2 pod otvorem H3, (141,5; 91,25 až 91,5), mezi otvorem a hranou desky. Obrázek `FC_most_3V3_H3.png`.
- **Příčina:** zvětšený zákaz mědi kolem H3. Před úpravou byl spoj širší.
- **Důkaz:** vlastní výpočet. Když se pruh přeruší, ztratí napájení U2.1 (VBAT), FB1.1 (analogové napájení VDDA), R13.1 (pull-up SCL), D7.2 a JP1.2. DRC to nehlásí, protože pruh má právě povolenou šířku.
- **Dopad:** proud tudy teče malý, elektricky to stačí. Při poškození hrany nebo podleptání ale procesor nenaběhne.
- **Oprava:** druhý spoj na F.Cu, šířka 0,25 mm, z prokovu +3V3 (143,2; 70,3) do nového prokovu +3V3 na (145,7; 71,0).

### F-02, P2, POTVRZENO: oprava masky pod IMU se neprojevila
- **Místo:** U5 (160,21; 72,21), F.Mask.
- **Důkaz:** mezi otvory masky zůstává 0,05 mm, limit JLCPCB je 0,10 mm. Otvory totiž nekreslí pady, ale 14 samostatných obrazců ve footprintu, na které `solder_mask_margin 0` nepůsobí.
- **Dopad:** cínové můstky pod čipem, které nejsou vidět.
- **Oprava:** ve footprintu U5 smazat 14 polygonů na F.Mask a padům zapnout vrstvu F.Mask. Můstek pak vyjde 0,15 mm.

### Při stejné úpravě
- DSH3 a DSH4 se u (174,9; 66,1) na B.Cu přiblížily z 0,163 na 0,090 mm. Pokud to jde snadno, rozestoupit.
- Smazat zbytek trasy +5V u (145,35; 65,3), 0,05 mm. Je neškodný.
- Commitnout `FC_Core.kicad_sch`. V commitu je PB2 stále nezapojený, na desce už je správně na GND.
- Přelít zóny, spustit DRC a znovu vyexportovat `production\`.

## 3. ESC: nastavení objednávky

### E-01, P1, RIZIKO: natočení dílů projít v náhledu JLCPCB
- CPL má úhly z KiCadu. U 34 dílů (Q1–Q24, U2, U3, U5, U7, U9, U10, U12, D16, D18, J1) je knihovna JLCPCB nejspíš počítá jinak. JLCPCB to často opraví, odpovědnost je ale na zákazníkovi.
- Otočený MOSFET nebo budič znamená zkrat.
- **Co udělat:** v náhledu porovnat pin 1 každého dílu podle `ESC-C_rotace_checklist.csv` a zapnout **Confirm Parts Placement** i **Confirm Production File**. Starší checklist z v5 už pro STM32 neplatí.

### E-02, P2: rozhodnout, kdo osadí STM32
Procesory U4, U6, U9 a U11 jsou zpátky v BOM i CPL.

| Varianta | Co udělat |
|---|---|
| **Osadí JLCPCB (doporučuji)** | Nic neměnit, čipy nekupovat zvlášť. Skladem 766 ks. |
| Zapájíš je sám | Smazat 1 řádek v BOM a 4 řádky v CPL. |

### Volby
6 vrstev, 1,6 mm, **vnější i vnitřní měď 1 oz**, ENIG, zelená maska, **Epoxy Filled & Capped**, Standard PCBA z obou stran, okraje a fiducialy nechat přidat JLCPCB, elektrický test.

Vnitřní měď 1 oz je důležitá. S výchozí 0,5 oz by ztráty v mědi při 120 A stouply z 18,7 na 31,4 W.

Bočník R4 (C4126121) má skladem jen 17 ks, na 5 desek je potřeba 5.

### Co ESC reálně vydrží (E-03, P2, výpočet ±30 %)
**30 až 35 A na motor trvale na všech čtyřech deska neuchladí.** Je to špička na několik sekund.

| Chlazení | Trvalý proud na motor |
|---|---|
| bez proudění vzduchu | asi 8 A |
| slabý ofuk | asi 13 A |
| proud vzduchu od vrtulí | asi 18 A |

Bočník R4 se ze 40 na 130 °C ohřeje za 21 s při 100 A celkem a za 10 s při 120 A. V AM32 proto nastav teplotní limit.

## 4. Délky tras a rušení

Vše je výpočet z geometrie desek, pro obě možné skladby JLCPCB. **Žádná deska se kvůli délkám nebo souběhům měnit nemusí.**

| Deska | Co se prověřilo | Výsledek |
|---|---|---|
| ESC | hradla 15 až 53 mm | v pořádku, smyčka má nejvýš 25 nH, zákmit hrozí až od 138 nH |
| ESC | měření proudu vedle fáze motoru, 11,6 mm s mezerou 0,09 mm | chyba asi 6 mA |
| ESC | snímání BEMF, DShot, telemetrie | rušení hluboko pod prahy |
| ESC | překmity na fázích při 35 A | **změřit při oživení**: podkmit VS může být −5 až −9 V, doporučený limit je −4 V |
| FC | SPI3 do 67 mm, souběh 47 mm | rušení do 137 mV, mez 990 mV |
| FC | DShot 54 až 62 mm | na desce do 318 mV, mez 990 mV; kabel k ESC do 10 cm |
| FC | I2C 92 mm | náběh 149 ns, limit 300 ns |
| FC | USB, krystal, gyro, reset | v pořádku |
| GPS | modul uprostřed, zem pod ním | v pořádku; plocha je na spodní hranici doporučení u-blox |
| GPS | proudy na desce u kompasu | 0,06 µT, pod rozlišením kompasu |
| Ovladač | joysticky, SPI rádia, USB | v pořádku; osy měřit mimo vysílání |

**Zapojení mezi deskami** (ESC–FC 8/8 pinů, FC–GPS 6/6), pořadí motorů a směr šipek FWD sedí.

## 5. Stavba dronu (P2, desky se nemění)

- **Kabel ESC–FC:** konektory jsou zrcadlově. Rovný plochý kabel by přivedl napětí baterie na pin procesoru. Před zapojením propípat 1:1.
- **GPS:** aspoň 20 cm od silových vodičů a 10 cm od rádia. Šrouby, matice a sloupky nylonové nebo mosazné, otvor H3 je 10,5 mm od kompasu.
- **C14 na ESC:** nastojato brání zasunutí USB. Položit naležato nebo na krátké vodiče. Koupit typ 35 V, 105 °C, zvlnění aspoň 2,5 A.
- **Mezi FC a ESC** nechat 12 mm, lépe 15 mm.
- **ESC** napájet jen přes J2, ne přes testovací body. První připojení baterie přes smoke stopper, na desce není pojistka.
- **Ovladač:** před připojením změřit polaritu baterie. Nabíjet jen z běžného 5V USB.
- **Pájení:** GPS modul, kompas, IMU na FC a U1/U4 na ovladači potřebují šablonu a pastu. Páječkou to nejde.
- **LDO na GPS:** koupit RT9080-33GJ5 (C841192), žádnou náhradu z BOM.

**Sklad JLCPCB:** kompas QMC5883L i QMC5883P 0 ks, BMP280 0 ks (FC létá i bez něj). Krystal FC: C555577.

## 6. Firmware (výrobu neblokuje)

| ID | Závažnost | Nález | Oprava |
|---|---|---|---|
| S-01 | **P1** | `SW\HW_SPECIFIKACE_PRO_FIRMWARE.md:89` radí v AM32 smazat `N_VARIANT`. Tím se vypne COMP1, který snímá jednu ze tří fází, a motor se nerozběhne spolehlivě. Ověřeno ve zdrojácích AM32. | `N_VARIANT` ponechat, změnit jen `PHASE_A_GPIO_LOW` na `LL_GPIO_PIN_1`. |
| S-02 | P2 | GPS zůstane po nahrání vypnutá. | `#define DEFAULT_FEATURES (FEATURE_GPS)` |
| S-03 | P2 | Natočení kompasu je v `config.h` jen v komentáři. Hodnota je správná, ale nepoužije se. | `#define MAG_ALIGN CW90_DEG_FLIP`; pro QMC5883P `CW0_DEG_FLIP` |
| S-04 | P2 | Měření baterie ovladače má ve specifikaci špatný kanál (ř. 141). | `ADC2_IN10` místo `ADC1_IN10` |
| S-05 | P2, RIZIKO | Osy joysticku FJ08K-S jsou ve specifikaci nejspíš prohozené. | Změřit ohmmetrem, pak opravit firmware. |
| S-06 | P2 | Firmware ovladače zatím neexistuje a protokol není zvolený. | Bez něj dron nejde ovládat vlastním ovladačem. |

Hotový `AORC_PD_G071` se do ESC nesmí nahrát, nový procesor nemá PB15. Neplatí proto ani krok 2 v kapitole 8 auditu v5.

## 7. Co se od minula vyřešilo

| Deska | Vyřešeno |
|---|---|
| ESC | měď u Q6, zákaz mědi u šroubů, nový procesor na správných pinech |
| FC | +5V pod šroubem H3, šipka FWD, PB2 na GND, GND prokovy, názvy pinů rádia, I2C 400 kHz |
| GPS | velikost 40 × 40 mm, čtyři otvory, šipka FWD |
| Ovladač | joystick FJ08K-S sedí podle výkresu výrobce, popisky J4, `+` a `-` u baterie |

**Joystick:** výkres neříká, zda je kreslený shora nebo zdola. Nevadí to, díry jsou souměrné podle úhlopříčky a díl sedne v obou případech.

**Zastaralé dokumenty, neřídit se jimi:** `HW\PLAN_OPRAV.md` radí koupit COM-09032, `HW\AUDIT_TODO.md:28` starý procesor C529351, `HW\kontrola_pred_objednanim.md:86` napájení přes testovací body. BOM ovladače má u U7/U8 ještě COM-09032, správně je FJ08K-S.

## 8. Co se objednává

| Deska | Nahrát | Volby |
|---|---|---|
| ESC | ZIP, BOM, CPL | kapitola 3 |
| FC | ZIP po opravě | 4 vrstvy, 1,6 mm, ENIG, zelená, šablona nahoru |
| GPS | ZIP | 4 vrstvy, 1,6 mm, ENIG, zelená, šablona na obě strany |
| Ovladač | ZIP | 4 vrstvy, 1,6 mm, ENIG, zelená, šablona dolů |

U všech zapnout elektrický test, několik mezer je přesně na limitu 0,09 mm.

## 9. Co jsem ověřil a co ne

**Vlastní ověření nad rámec subagentů:** ERC a DRC všech desek, shoda výrobních souborů, výpočet délek a souběhů, pruh +3V3 a místo pro druhý spoj, maska U5, mezera DSH3–DSH4, rozměry joysticku na výkresu, `N_VARIANT` ve zdrojácích AM32, natočení U4 a U9 v checklistu. Ostatní P2 a P3 jsou od subagentů, důkazy mají v souborech.

**Neověřeno:**
- cokoli na skutečném hardwaru: teploty, překmity, šum, dosah rádia, příjem GPS,
- náhled a knihovní natočení dílů u JLCPCB (nic se nenahrávalo),
- překlad firmwaru, chybí překladač,
- skutečné kusy joysticku, baterie, C14 a kabelů, sklady TME a Mouser,
- QMC5883P na hardwaru.

`pcb-toolkit` a Saturn se nepoužily, výpočty dělaly vlastní skripty. Při změně kterékoli desky je potřeba zopakovat DRC a export.

## 10. Soubory

| Soubor | Obsah |
|---|---|
| `ESC-A_napajeni.md`, `ESC-B_ruseni.md`, `ESC-B_delky.csv` | proudy, teplo, délky a rušení ESC |
| `ESC-C_vyroba.md`, `ESC-C_bom_katalog.csv`, `ESC-C_rotace_checklist.csv` | BOM, sklad a natočení dílů ESC |
| `FC-A_upravy_napajeni.md`, `FC-B_ruseni.md`, `FC-B_delky.csv` | úpravy, napájení, délky a rušení FC |
| `FC-C_vyroba_firmware.md`, `FC-C_osazeni.csv`, `FC-C_*.png` | výroba, osazení a firmware FC |
| `GPS-A_deska.md`, `GPS-B_rf_ruseni.md` | deska, anténa a kompas |
| `CTL-A_joystick_vyroba.md`, `CTL-A_osazeni.csv`, `CTL-A_*.png` | joystick, výroba a osazení ovladače |
| `CTL-B_napajeni_ruseni.md`, `CTL-B_delky.csv` | napájení, délky a rušení ovladače |
| `SYS_system.md` | propojení desek, motory, mechanika |
