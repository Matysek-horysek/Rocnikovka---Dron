# Rocnikovka---Dron
repository na dron idk co vic napsat
matysek pindicek ma maly parecek


ať to spolužák zohlední v návrhu desky: Betaflight má vestavěné ovladače jen pro konkrétní podporované gyro/IMU čipy (např. ICM42688P, MPU6000, ICM20602, BMI270...) připojené přes SPI. Pokud zvolí jiný senzor, museli byste psát vlastní driver navíc – takže výběr IMU čipu by měl padnout na něco, co Betaflight už umí, ne na GY-85 z toho prvního repa, který jsme probírali.

## Hardware (HW/)

- `HW/Dron/` – letová jednotka / Flight Controller `STM32F405RGT6` + `ICM-42688-P` + `BMP280` + `W25Q128JVS` + `E28-2G4M12SX` + `TPS54331D` (hotovo, 4vrstvé PCB `57.5 × 50 mm`, M3 rozteč `56 × 42 mm`, `ERC/DRC/Parity 0/0/0`, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_GPS/` – externí GNSS + kompas modul `SAM-M10Q` + `QMC5883L` (hotovo, 4vrstvé PCB, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_Controler/` – dálkový ovladač (hotovo, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_ESC/` – 4-in-1 ESC pro 4S LiPo (rozpracováno)
- `HW/soucastky.md` – poznámky k součástkám a objednávání (přejmenováno z původního `HW / součástky` kvůli kompatibilitě s Windows)

### 3D náhledy PCB

#### Flight Controller (`HW/Dron`)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron FC 3D](HW/renders/Dron_FC_iso.png) | ![Dron FC Top](HW/renders/Dron_FC_top.png) | ![Dron FC Bottom](HW/renders/Dron_FC_bottom.png) |

#### GPS + Kompas modul (`HW/Dron_GPS`)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron GPS 3D](HW/renders/Dron_GPS_iso.png) | ![Dron GPS Top](HW/renders/Dron_GPS_top.png) | ![Dron GPS Bottom](HW/renders/Dron_GPS_bottom.png) |

#### Dálkový ovladač (`HW/Dron_Controler`)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron Controler 3D](HW/renders/Dron_Controler_iso.png) | ![Dron Controler Top](HW/renders/Dron_Controler_top.png) | ![Dron Controler Bottom](HW/renders/Dron_Controler_bottom.png) |

### Synchronizace změn z Plochy
Pracovní KiCad složky na Ploše zůstávají beze změny. Před každým commitem stačí spustit:

```powershell
powershell -ExecutionPolicy Bypass -File .\sync_from_desktop.ps1
```
