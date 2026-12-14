# Rocnikovka---Dron
repository na dron idk co vic napsat
matysek pindicek ma maly parecek


ať to spolužák zohlední v návrhu desky: Betaflight má vestavěné ovladače jen pro konkrétní podporované gyro/IMU čipy (např. ICM42688P, MPU6000, ICM20602, BMI270...) připojené přes SPI. Pokud zvolí jiný senzor, museli byste psát vlastní driver navíc – takže výběr IMU čipu by měl padnout na něco, co Betaflight už umí, ne na GY-85 z toho prvního repa, který jsme probírali.

## Hardware (HW/)

- `HW/Dron/` – letová jednotka / Flight Controller `STM32F405RGT6` + `ICM-42688-P` + `BMP280` + `W25Q128JVS` + `E28-2G4M12SX` + `TPS54331D` (hotovo, 4vrstvé PCB `57.5 × 50 mm`, M3 rozteč `56 × 42 mm`, `ERC/DRC/Parity 0/0/0`, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_GPS/` – externí GNSS + kompas modul `SAM-M10Q` + `QMC5883L` (hotovo, 4vrstvé PCB, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_Controler/` – dálkový ovladač (hotovo, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_ESC/` – 4-in-1 ESC pro 4S LiPo (`4× STM32G071KBU6N` + `4× FD6288Q` + `24× BSC028N06LS3` + `TPS54331D` + `NCP718` + `INA139`; schémata ověřená `ERC 0/0`, rozmístění součástek hotovo, připraveno k routování)
- `HW/3d/` – interaktivní 3D modely (`.stl`) všech 4 desek pro otáčení myší přímo na GitHubu
- `HW/soucastky.md` – poznámky k součástkám a objednávání (přejmenováno z původního `HW / součástky` kvůli kompatibilitě s Windows)

### 3D náhledy PCB (obrázky + interaktivní 3D modely)

> **Tip:** Kliknutím na odkaz **Interaktivní 3D model (`.stl`)** pod každou deskou otevřeš přímo na GitHubu 3D prohlížeč, ve kterém můžeš deskou volně otáčet a přibližovat myší.

#### Flight Controller (`HW/Dron`) — [🔄 Interaktivní 3D model (`Dron.stl`)](HW/3d/Dron.stl)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron FC 3D](HW/renders/Dron_FC_iso.png) | ![Dron FC Top](HW/renders/Dron_FC_top.png) | ![Dron FC Bottom](HW/renders/Dron_FC_bottom.png) |

#### 4-in-1 ESC (`HW/Dron_ESC`, WIP) — [🔄 Interaktivní 3D model (`Dron_ESC.stl`)](HW/3d/Dron_ESC.stl)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron ESC 3D](HW/renders/Dron_ESC_iso.png) | ![Dron ESC Top](HW/renders/Dron_ESC_top.png) | ![Dron ESC Bottom](HW/renders/Dron_ESC_bottom.png) |

#### GPS + Kompas modul (`HW/Dron_GPS`) — [🔄 Interaktivní 3D model (`Dron_GPS.stl`)](HW/3d/Dron_GPS.stl)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron GPS 3D](HW/renders/Dron_GPS_iso.png) | ![Dron GPS Top](HW/renders/Dron_GPS_top.png) | ![Dron GPS Bottom](HW/renders/Dron_GPS_bottom.png) |

#### Dálkový ovladač (`HW/Dron_Controler`) — [🔄 Interaktivní 3D model (`Dron_Controler.stl`)](HW/3d/Dron_Controler.stl)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron Controler 3D](HW/renders/Dron_Controler_iso.png) | ![Dron Controler Top](HW/renders/Dron_Controler_top.png) | ![Dron Controler Bottom](HW/renders/Dron_Controler_bottom.png) |

### Synchronizace změn z Plochy
Pracovní KiCad složky na Ploše zůstávají beze změny. Před každým commitem stačí spustit:

```powershell
powershell -ExecutionPolicy Bypass -File .\sync_from_desktop.ps1
```
