# CTL-A: ovladač (Dron_Controler), joystick, výroba, osazení, mechanika

**Závěr: v této oblasti nic nebrání objednání holé desky.** P0: 0, P1: 0, P2: 1, P3: 8. Nový footprint FJ08K-S rozměrově sedí a jeho případné zrcadlení nevadí. Před psaním firmwaru je ale potřeba ověřit osy, protože sítě `VL/HL` a `VR/HR` mají nejspíš prohozená jména.

Souřadnice jsou v mm podle KiCadu (Y dolů). Pohled uživatele: strana F, rádio nahoře, USB a vypínač dole.

## 1. Joystick FJ08K-S proti výkresu

Zdroj: `HW/Dron_Controler/datasheets/FJ08K-S_Datasheet.pdf`, 2. strana PDF (tištěná 75), "P.C.B layout Dimension" pro FJ08K-S. Odečteno z popsaných kót a znovu změřeno z vykreslené stránky (35,2 px/mm).

| Rozměr | Výkres | Footprint | Výsledek |
|---|---|---|---|
| Rozteč vývodů v řadě | 2,0 (4 přes tři) | 2,0 | PASS |
| Řady od středu | 8,6 a 8,6 | 8,6 a 8,6 | PASS |
| Tlačítko | (6,6; 8) a (8; 6,6) | stejné | PASS |
| Polohovací kolíky | (-6; 6) a (6; -6) nahoru | stejné | PASS |
| Díry vývodů | 1,0 +0,1/-0; vývod šířky 0,8 | 1,05, pad 1,65/1,60, prstenec 0,30/0,275 | PASS |
| Díry kolíků | 1,5 +0,1/-0; kolík 1,4 +0/-0,1 | 1,55 NPTH | PASS |
| Tělo | 17,5 x 17,5 | 17,5 x 17,5 | PASS |
| Délka vývodů | 3,0 pod tělem | deska 1,6, přečnívá asi 1,4 | PASS |

**Pohled shora, nebo zdola?** Výkres to nepíše. Skoro jistě jde o pohled **zdola** (strana pájení):
- Čelní pohled v datasheetu (hřídel a logo k nám) má výstupky vývodů na horní a **levé** hraně a tlačítko v **levém** horním rohu. Výkres děr je má nahoře a **vpravo**.
- Fotka spodku dílu u prodejce (LaskaKit, FJ08K-S, označení B10K-1) má stejné rozložení jako výkres děr. Sama to nedokazuje, protože rozložení je souměrné (viz dál).

Footprint výkres přebírá jako pohled shora, je tedy nejspíš zrcadlený. **Díl přesto sedne:** všech 8 děr i oba kolíky jsou souměrné podle úhlopříčky vedené rohem s tlačítkem, (x; y) -> (-y; -x). Zrcadlení se proto rovná otočení o 90° a každá díra se kryje s dírou stejného druhu. Vymění se jen řady mezi sebou, pořadí krajů a vývody tlačítka A/B:
- střed řady je vždy jezdec (`HL`, `VL`, `HR`, `VR`), kraje jsou vždy +3V3A a GND, takže zkrat ani prohozený jezdec nehrozí,
- tlačítko A/B nemá polaritu (`SEL_x` a GND),
- díl jde zasunout v jediné poloze, otočení brání tlačítko a kolíky.

Čísla 1-3 z výkresu nejsou ve footprintu použitá a na funkci nemají vliv.

## 2. Nálezy

| ID | Záv. | Stav | Místo | Důkaz a dopad | Oprava a ověření |
|---|---|---|---|---|---|
| CA-01 | **P2** | RIZIKO, na kusu NEOVĚŘENO | U7, U8, sítě `/HL /VL /HR /VR`; `SW/HW_SPECIFIKACE_PRO_FIRMWARE.md` ř. 143-146 | Datasheet neříká, která řada měří kterou osu. Na fotce spodku dílu vedou spoje od každé řady k dráze, která je kolmá na hranu s touto řadou. Dolní řada H (`HL`, `HR`) by tak měřila pohyb **nahoru/dolů** a levá řada V (`VL`, `VR`) **doleva/doprava**, tedy opačně než jména sítí a specifikace. Bez opravy by se například plyn prohodil se zatáčením. Obě páky jsou otočené stejně (180°), chyba by byla u obou stejná. | Desku neměnit, opravit přiřazení ve firmwaru a ve specifikaci. Test před pájením viz kapitola 3. Pokud test vyjde podle jmen sítí, nález odpadá. |
| CA-02 | P3 | POTVRZENO | BOM.csv i BOM.xlsx, U7/U8 | Hodnota "COM-09032 (FJ08K-S)" a footprint `COM-09032:XDCR_COM-09032`; na desce je FJ08K-S. Odkaz na prodejce je správný. Skutečný COM-09032 by do nové desky nešel. | Přepsat podle kapitoly 5. |
| CA-03 | P3 | POTVRZENO | F.Silkscreen, J4: `SWDIO` a `NRST` | `SWDIO` (x 105,15-109,80) zasahuje na pad R22.1, písmeno S se z části nevytiskne. `NRST` se kryje s popiskem `R26` (107,6; 93,46). Popisky jsou u správných pinů, jen hůř čitelné. | Zkrátit na `DIO` a `RST`, nebo posunout popisek `R26` a znovu exportovat. Jinak použít `CTL-A_vrch.png`. |
| CA-04 | P3 | POTVRZENO | Symbol U7/U8, piny S1-S4 | 8 varování parity: symbol je ještě z COM-09032 a má stínění, které nový díl nemá. Ve schématu jsou jako nezapojené. Na desku to nemá vliv. | Smazat S1-S4 (a nevyužité B1B, B2B) ze symbolu, nebo varování ignorovat. |
| CA-05 | P3 | POTVRZENO | B.Cu (137,6; 87,0) | Mezera 0,090 mm mezi `VBUS_DATA` a CC2 konektoru J1, přesně na limitu JLCPCB. Ostatní mezery jsou od 0,13 mm. Stejné jako před úpravou. | Při příštím zásahu roztáhnout na 0,15; teď nechat elektrický test. |
| CA-06 | P3 | POTVRZENO | U7 (96,0; 47,6), U8 (187,5; 48,1325) | Páky nejsou zarovnané: výškový rozdíl 0,53 mm, od středu desky 46,5 a 45,0 mm. Funkci to nevadí. | Díry v krabičce vrtat podle těchto souřadnic, ne souměrně; případně srovnat. |
| CA-07 | P3 | RIZIKO | U7/U8, SW1-SW4, krabička | Kov joysticku je 5,4 mm nad deskou, konec hřídele 12,0 mm. Víko musí být nad 5,4 mm, krátká tlačítka 6x6 by pod ním zmizela. Čepičky na hřídel (průměr 4, ploška 3 mm) v BOM nejsou. | Zvolit výšku tlačítek podle víka, doplnit čepičky. |
| CA-08 | P3 | POTVRZENO | Footprint, F.Courtyard ±9,2 | Pady řad sahají do 9,425 mm, tedy 0,225 mm za courtyard. Kolize není, nejbližší díl C23 je 2,66 mm od těla. | Rozšířit courtyard na 9,7. |
| CA-09 | P3 | POTVRZENO | U6, F.Silkscreen | Modul rádia nemá značku pinu 1. | Pin 1 je vlevo nahoře (135,0; 40,88), viz `CTL-A_vrch.png`. |

## 3. Test joysticku (5 minut, multimetr, ještě před pájením)

1. Zasunout díl do vytištěné desky 1:1 nebo do hotové desky. Tlačítko má být vlevo dole, řady vlevo a dole.
2. Měřit odpor mezi **středním a krajním** vývodem **dolní** řady. Pohnout pákou nahoru a dolů, pak doleva a doprava.
3. Mění-li se odpor při pohybu **nahoru/dolů**, platí CA-01: `HL/HR` = svislá osa, `VL/VR` = vodorovná. Mění-li se doleva/doprava, jména sítí platí.
4. Totéž zkontrolovat na levé řadě. Smysl (kam napětí roste) zjistit až kalibrací ve firmwaru, z datasheetu ho určit nejde.
5. Kraj-kraj má být asi 10 kΩ (±20 %), tlačítko spíná mezi dvěma vývody v rohu.

## 4. Rozdíl proti stavu před úpravou

- **Díly:** přibylo jen logo HORNET-KM (B, 142,5; 46,0). U7 a U8 mají nový footprint, otočení 180°, U7 je posunutý z (97,5; 48,13) na (96,0; 47,6). C23 a C24 se posunuly k novým pinům V1.
- **Hodnoty:** C4 a C5 z 47nF na 2,2nF 2kV, stejně ve schématu, na desce i v BOM. PASS.
- **Sítě:** jediná změna je odebrání 8 stínicích pinů z GND. Ostatní spojení beze změny.
- **Trasy:** změnily se jen `HL HR VL VR SEL_L SEL_R`, jednotky setin až desetin mm na `+3V3A` a prokovy v jejich okolí (7 odebráno, 12 přidáno, z toho 9 GND). `SEL_L` se zkrátila ze 143 na 131 mm, `SEL_R` ze 110 na 85 mm.
- **Potisk (dřívější nálezy OC-02, OC-05, část OC-07 jsou opravené):**

| Popisek | Skutečnost | Výsledek |
|---|---|---|
| J4: 3V3, SWCLK, GND, SWDIO, NRST | piny 1-5 = +3V3, SWCLK, GND, SWDIO, NRST | PASS |
| J3: `+` nahoře, `-` dole | pad 1 (y 66,4) = baterie, pad 2 (y 67,4) = GND | PASS |
| `DATA` / `CHG` | J1 = D+/D- do MCU, J2 = V_BUS nabíječky | PASS |
| `ON` vlevo, `OFF` vpravo | vlevo pad 1 = V_BAT, uprostřed COM = OUT | sedí na pady; polohu páčky ověřit |

## 5. BOM: co přesně opravit (CSV i XLSX)

- **U7, U8:** Value `FJ08K-S`, Footprint `HORNET_CTRL:Joystick_FJ08K-S`. Zbytek řádku včetně odkazu nechat.
- **C4, C5:** Value `2.2nF 2kV` bez "(puv. 47nF)". Objednaný díl 1206GC222KAT1A odpovídá.
- **C1, C19:** v poznámce je "C11 je na 5V V_BUS", správně **C1** (C11 je na VBAT_SENSE).
- Doplnit čepičky na joysticky (CA-07).
- Ostatní řádky: reference, hodnoty, footprinty i počty souhlasí s deskou. H1-H4 a logo do BOM nepatří.

## 6. Kontroly PASS

- **NPTH:** 8 děr, 4x 0,65 (J1, J2) a 4x 1,55 (kolíky joysticku) na správných místech. PTH obsahuje 16x 1,05 pro joysticky.
- **Měď u kolíků:** 0,20 mm na všech vrstvách, přesně na limitu JLCPCB.
- **Mezery u padů joysticku:** nejméně 0,354 mm. Díra-díra na desce nejméně 0,45 mm.
- **Pasta:** joysticky ji nemají, U1 a U4 ji mají na středních ploškách.
- **Maska:** prokovy zakryté (173 z 173). U4 má na F odkryté díry ve střední plošce, stejně jako dřív.
- **Logo na B:** jen potisk, žádná měď ani maska.
- **ZIP:** 14 souborů, 4 vrstvy, obě vrtání.
- **Místo kolem joysticků:** od těla k hraně desky nejméně 8,85 mm, k padu šroubu H3 4,72 mm a H1 6,24 mm, ke konektoru J3 (druhá strana) 10,7 mm. Rádio U6 je asi 29 mm daleko, J1 na opačné hraně, kov joysticku anténě nepřekáží.
- **Šrouby:** H1-H4 beze změny, díra 3,2, pad 6,4, na GND, rozteč 123 x 58.
- **Palce:** osy pák 91,5 mm od sebe, tlačítka asi 25 až 45 mm pod nimi.

## 7. Neověřeno

- Osy a smysl pohybu joysticku na skutečném kusu (CA-01).
- Poloha ON u vypínače U3: výkres dílu v repu není, před baterií změřit COM proti padu 1.
- Polarita kabelu koupené baterie: změřit před zapojením do J3.
- Výška tlačítek "doma", krabička a uložení baterie: v projektu nejsou. Vývody joysticků trčí na B asi 1,4 mm, k baterii dát podložku.
- Nejjemnější detaily loga proti limitu potisku; při slití se zhorší jen vzhled.

Přílohy: `CTL-A_osazeni.csv` (všechny díly, pin 1, postup), `CTL-A_vrch.png`, `CTL-A_spodek.png` (červeně pin 1, katoda nebo plus).
