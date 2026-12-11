Gyro/IMU - ICM42688P  
https://cz.mouser.com/en/ProductDetail/TDK-InvenSense/ICM-42688-P?qs=OlC7AqGiEDk8QrNAV728zw%3D%3D

## Důležité poznámky k objednání součástek (BOM)

- **Krystal `Y1` (`8 MHz`) a kondenzátory `C22`, `C23` (FC `Dron`):**
  - Vzorec pro zatěžovací kondenzátory: `C22 = C23 = 2 × (C_L - C_stray)`, kde `C_stray ≈ 4–5 pF` (parazitní kapacita pinů MCU a PCB).
  - K osazeným **`18 pF`** je potřeba koupit **8 MHz krystal (pouzdro `5032-2Pin`) s `C_L = 12 pF`**.
  - Pokud se vybere krystal s jinou `C_L`, upravit `C22/C23` (`0603` C0G/NP0) takto: `C_L = 10 pF` → `12 pF`, `C_L = 16 pF` → `22 pF`, `C_L = 18 pF` → `27 pF`, `C_L = 20 pF` → `27–30 pF`.
- **Napěťové dimenzování kondenzátorů u `U1` (`TPS54331D`, 4S LiPo max `16.8 V`):**
  - Vstupní `C1, C2` (`4.7uF`, `1206`) a `C3` (`10nF`, `0603`) koupit min. na **35–50 V X7R**.
  - Výstupní `C8, C9` (`47uF`, `1206`) koupit min. na **10–16 V X5R/X7R**.
- **3.3V LDO `IC1` (`RT9080-33GJ5`, FC `Dron` i `Dron_GPS`):**
  - Na TME je plně pinově kompatibilní 600 mA náhrada **`AP2112K-3.3TRG1`** (`SOT-23-5`, pin `4` = `NC`; na FC `Dron` nepoužívat slabší 300 mA variantu).
- **Bzučák `R22` (FC `Dron`):**
  - Osadit **`2k2`** místo `1k` (kvůli max. `3 mA` proudovému limitu pinu `PC13` na `STM32F405`).
- **USB-C stínění `R23` (`0R`, FC `Dron`):**
  - **DNP (neosazovat)** — osadit pouze paralelní kombinaci `R24` (`1M`) ∥ `C25` (`47nF`, min. 50 V).
- **Kompas `QMC5883L` (`Dron_GPS`):**
  - Není běžně skladem na TME — objednat přes LCSC / AliExpress, případně odpájet z modulu `GY-271` s originálním čipem `QMC5883L`.
