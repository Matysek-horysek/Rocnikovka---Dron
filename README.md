<p align="center">
  <img src="assets/logo_hornet_km.png" alt="HORNET-KM Logo" width="180" />
</p>

<h1 align="center">HORNET-KM — Rocnikovka---Dron</h1>

repository na dron idk co vic napsat
matysek pindicek ma maly parecek


ať to spolužák zohlední v návrhu desky: Betaflight má vestavěné ovladače jen pro konkrétní podporované gyro/IMU čipy (např. ICM42688P, MPU6000, ICM20602, BMI270...) připojené přes SPI. Pokud zvolí jiný senzor, museli byste psát vlastní driver navíc – takže výběr IMU čipu by měl padnout na něco, co Betaflight už umí, ne na GY-85 z toho prvního repa, který jsme probírali.

## Hardware (HW/)

- `HW/Dron/` – letová jednotka / Flight Controller `STM32F405RGT6` + `ICM-42688-P` + `DPS368` + `W25Q128JVS` + `E28-2G4M12SX` + `TPS54331D` (hotovo, 4vrstvé PCB `65 × 50 mm`, `ERC/DRC 0/0`, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_GPS/` – externí GNSS + kompas modul `SAM-M10Q` + `QMC5883L` (hotovo, 4vrstvé PCB `40 × 40 mm`, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_Controler/` – dálkový ovladač `STM32G431KBT6` + `E28-2G4M12SX` + `BQ24072` + `TPS63021` + `2× FJ08K-S` (hotovo, 4vrstvé PCB `131 × 66 mm`, výrobní Gerbery + BOM ve složce `production/`)
- `HW/Dron_ESC/` – 4-in-1 ESC pro 4S LiPo (`4× STM32G071K8U6` + `4× FD6288Q` + `24× BSC028N06NS` + `TPS54331D` + `NCP718` + `INA139`; hotovo, 6vrstvé PCB `103 × 50 mm`, `ERC/DRC 0/0`, výrobní Gerbery + JLCPCB PCBA BOM/CPL ve složce `production/`)
- `HW/3d/` – barevné interaktivní 3D modely (`.glb`) + webový 3D prohlížeč (`HW/3d/index.html`) + `.stl` modely
- `HW/renders/` – 12 high-res 3D renderů všech 4 desek (`top`, `bottom`, `iso`) se všemi 3D modely součástek
- `HW/HORNET_KM_KOMPLETNI_BOM.md` (+ `.xlsx`) – kompletní BOM a rozpočet projektu (50 / 50)
- `HW/audity/` – archiv všech HW/PCB auditů, protokolů oprav a poznámek

### 3D náhledy PCB (barevný interaktivní 3D prohlížeč + obrázky)

#### Barevné interaktivní 3D modely (`.glb` — jako v KiCad 3D vieweru)

### 👉 [🎨 OTEVŘÍT ONLINE BAREVNÝ 3D PROHLÍŽEČ VŠECH 4 DESEK](https://matysek-horysek.github.io/Rocnikovka---Dron/HW/3d/)

- **Online přímo v prohlížeči:** klikni na odkaz výše nebo na konkrétní desku níže (volné otáčení, zoom, pohledy **Iso / Top (`F.Cu`) / Bottom (`B.Cu`) / Bok**).
- **Lokálně bez internetu (Windows):** dvojklikni na `start_3d_viewer.bat` v kořenu repozitáře.

#### Flight Controller (`HW/Dron`) — [🎨 Barevný 3D prohlížeč](https://matysek-horysek.github.io/Rocnikovka---Dron/HW/3d/?board=dron) · [🔄 GitHub `.stl`](HW/3d/Dron.stl) · [💾 Stáhnout `.glb`](HW/3d/Dron.glb)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron FC 3D](HW/renders/Dron_FC_iso.png) | ![Dron FC Top](HW/renders/Dron_FC_top.png) | ![Dron FC Bottom](HW/renders/Dron_FC_bottom.png) |

#### 4-in-1 ESC (`HW/Dron_ESC`, WIP) — [🎨 Barevný 3D prohlížeč](https://matysek-horysek.github.io/Rocnikovka---Dron/HW/3d/?board=esc) · [🔄 GitHub `.stl`](HW/3d/Dron_ESC.stl) · [💾 Stáhnout `.glb`](HW/3d/Dron_ESC.glb)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron ESC 3D](HW/renders/Dron_ESC_iso.png) | ![Dron ESC Top](HW/renders/Dron_ESC_top.png) | ![Dron ESC Bottom](HW/renders/Dron_ESC_bottom.png) |

#### GPS + Kompas modul (`HW/Dron_GPS`) — [🎨 Barevný 3D prohlížeč](https://matysek-horysek.github.io/Rocnikovka---Dron/HW/3d/?board=gps) · [🔄 GitHub `.stl`](HW/3d/Dron_GPS.stl) · [💾 Stáhnout `.glb`](HW/3d/Dron_GPS.glb)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron GPS 3D](HW/renders/Dron_GPS_iso.png) | ![Dron GPS Top](HW/renders/Dron_GPS_top.png) | ![Dron GPS Bottom](HW/renders/Dron_GPS_bottom.png) |

#### Dálkový ovladač (`HW/Dron_Controler`) — [🎨 Barevný 3D prohlížeč](https://matysek-horysek.github.io/Rocnikovka---Dron/HW/3d/?board=controler) · [🔄 GitHub `.stl`](HW/3d/Dron_Controler.stl) · [💾 Stáhnout `.glb`](HW/3d/Dron_Controler.glb)
| 3D pohled | Vrchní strana (`F.Cu`) | Spodní strana (`B.Cu`) |
| :---: | :---: | :---: |
| ![Dron Controler 3D](HW/renders/Dron_Controler_iso.png) | ![Dron Controler Top](HW/renders/Dron_Controler_top.png) | ![Dron Controler Bottom](HW/renders/Dron_Controler_bottom.png) |

### Synchronizace změn z Plochy
Pracovní KiCad složky na Ploše zůstávají beze změny. Před každým commitem stačí spustit:

```powershell
powershell -ExecutionPolicy Bypass -File .\sync_from_desktop.ps1
```
