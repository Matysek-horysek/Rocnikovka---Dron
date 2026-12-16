# 3D modely osazených desek v Blenderu

Scény jsou pro Blender 5.3. Kameru otevřeš tlačítkem Numpad 0 nebo přes View → Cameras → Active Camera.

| Deska | Soubor | Rendery |
|---|---|---|
| Ovladač (STM32G431) | `Dron_Controler.blend` | `Dron_Controler_iso/horni/spodni/detail.png` |
| Letový kontrolér FC (STM32F405) | `Dron_FC.blend` | `Dron_FC_*.png` |
| 4v1 ESC | `Dron_ESC.blend` | `Dron_ESC_*.png` |
| GPS + kompas (SAM-M10Q) | `Dron_GPS.blend` | `Dron_GPS_*.png` |

Každá scéna má tyto kolekce:

- `Deska`: vrstvy desky.
- `Soucastky_horni` a `Soucastky_spodni`: modely z knihovny KiCadu. Součástky jsou pojmenované podle KiCadu, např. `U2 STM32F405RGTx`.
- `Doplnene_modely`: součástky, pro které KiCad nemá 3D model. Jsou zjednodušené a rozměry odpovídají datasheetům a footprintům. Spodní doplněné modely jsou v kolekci `Soucastky_spodni`.

Kromě toho má každá scéna kameru `Kamera` a tři světla.

## Doplněné modely

- **Ovladač:** joysticky U7/U8 (COM-09032), rádio U6 (E28-2G4M12SX), vypínač U3, a na spodní straně L1 (NR4018) a U1 (BQ24072).
- **FC:** rádio U7 (E28-2G4M12SX), IMU U5 (ICM-42688-P), regulátor IC1 (RT9080), a na spodní straně U1 (TPS54331D) a cívka L1 (SRP7028A).
- **ESC:**
  - budiče U5/U7/U10/U12 (FD6288Q, QFN-24)
  - na spodní straně U2 (TPS54331D), cívka L1 (SRP7028A) a bočník R3 (BVR4026)
  - napájecí kabely J2 (červený = +BATT, černý = GND)
- **GPS:** modul U1 (SAM-M10Q s patch anténou) a na spodní straně regulátor IC1 (RT9080).

## Jak scény znovu sestavit (třeba po změně desky)

```
kicad-cli pcb export glb --user-origin 0x0mm --subst-models --no-dnp --include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask -o Dron_kicad.glb ../HW/Dron/Dron.kicad_pcb
python footprints_z_kicadu.py ../HW/Dron/Dron.kicad_pcb fp_Dron.json
blender -b --factory-startup --python build_pcb.py -- <absolutní cesta>\Dron_kicad.glb <absolutní cesta>\fp_Dron.json Dron_FC <výstupní složka>
```

- Pro ostatní desky místo `Dron_FC` použij `Dron_ESC` nebo `Dron_GPS`. Tento parametr určuje, které chybějící modely skript doplní.
- Ovladač má vlastní skript `build_controler.py` a soubor `footprints_Dron_Controler.json`.
- Exporty GLB z KiCadu nejsou v repozitáři, protože mají 3–22 MB a dají se kdykoli vytvořit znovu příkazem výše.
