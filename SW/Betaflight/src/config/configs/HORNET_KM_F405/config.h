/*
 * This file is part of Betaflight.
 *
 * Betaflight is free software. You can redistribute this software
 * and/or modify this software under the terms of the GNU General
 * Public License as published by the Free Software Foundation,
 * either version 3 of the License, or (at your option) any later
 * version.
 *
 * Betaflight is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
 *
 * See the GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public
 * License along with this software.
 *
 * If not, see <http://www.gnu.org/licenses/>.
 */

/*
 * HORNET-KM - letovy kontroler (rocnikova prace)
 *
 * Deska: SW_HW_git/HW/Dron (STM32F405RGT6). Piny jsou prevzate primo
 * z Dron.kicad_pcb (net na padech U2), stav 16. 12. 2026.
 * Preklad:  make CONFIG=HORNET_KM_F405
 */

#pragma once

#define FC_TARGET_MCU       STM32F405

#define BOARD_NAME          HORNET_KM_F405
#define MANUFACTURER_ID     HRKM

#define SYSTEM_HSE_MHZ      8               // Y1 8 MHz

/* ---------------- Senzory ---------------- */

// IMU ICM-42688-P na SPI1, INT1 -> PC1
#define USE_GYRO
#define USE_ACC
#define USE_GYRO_SPI_ICM42688P
#define USE_ACC_SPI_ICM42688P

#define GYRO_1_SPI_INSTANCE SPI1
#define GYRO_1_CS_PIN       PA4
#define GYRO_1_EXTI_PIN     PC1
// U5 je na horni strane, rotace 0 deg, pin 1 vlevo nahore, FWD = doleva (uzsi stranou vpred podle ESC).
// Osy cipu: +X dozadu, +Y doprava -> CW180. OVERIT v konfiguratoru (3D model)!
#define GYRO_1_ALIGN        CW180_DEG

// Barometr BMP280 na I2C1 (SDO = GND -> 0x76)
#define USE_BARO
#define USE_BARO_BMP280
#define BARO_I2C_INSTANCE   I2CDEV_1
#define DEFAULT_BARO_I2C_ADDRESS 0x76

// Kompas QMC5883L na GPS desce (I2C1, 0x0D). HMC5883L jako zaloha
// (nektere moduly GY-271 maji misto QMC puvodni HMC5883L).
#define USE_MAG
#define USE_MAG_QMC5883
#define USE_MAG_HMC5883
#define MAG_I2C_INSTANCE    I2CDEV_1

// Blackbox flash W25Q128JVS na SPI3. Na SPI ho obsluhuje obecny ovladac SPI NOR
// flash "m25p16" (JEDEC ID 0xEF4018). Ovladac "w25q128fv" je jen pro QuadSPI.
#define USE_FLASH
#define USE_FLASH_M25P16
#define FLASH_SPI_INSTANCE  SPI3
#define FLASH_CS_PIN        PA15
#define DEFAULT_BLACKBOX_DEVICE BLACKBOX_DEVICE_FLASH

/* ---------------- Sbernice ---------------- */

#define SPI1_SCK_PIN        PA5
#define SPI1_SDI_PIN        PA6
#define SPI1_SDO_PIN        PA7

#define SPI2_SCK_PIN        PB13
#define SPI2_SDI_PIN        PB14
#define SPI2_SDO_PIN        PB15

#define SPI3_SCK_PIN        PC10
#define SPI3_SDI_PIN        PC11
#define SPI3_SDO_PIN        PC12

#define I2C1_SCL_PIN        PB6             // pull-upy 2k2 na desce (R13/R14)
#define I2C1_SDA_PIN        PB7
#define I2C1_CLOCKSPEED     400             // QMC5883L max 400 kHz (vychozi Betaflight je 800 kHz)

/* ---------------- Radio SX1280 (E28-2G4M12SX) na SPI2 ---------------- */
// Betaflight ho umi jako prijimac ExpressLRS 2,4 GHz.
// Protokol zatim neni rozhodnuty (issue #5) - viz SW/README.md.
#define USE_RX_SPI
#define USE_RX_EXPRESSLRS
#define USE_RX_EXPRESSLRS_TELEMETRY
#define USE_RX_SX1280
#define RX_SPI_INSTANCE     SPI2
#define RX_SPI_CS_PIN       PB12
#define RX_SPI_EXTI_PIN     PC3             // DIO1
#define RX_EXPRESSLRS_SPI_BUSY_PIN  PC2
#define RX_EXPRESSLRS_SPI_RESET_PIN PC4
#define RX_EXPRESSLRS_TIMER_INSTANCE TIM5   // volny casovac pro casovani ELRS
#define RX_SPI_DEFAULT_PROTOCOL RX_SPI_EXPRESSLRS
#define DEFAULT_RX_FEATURE  FEATURE_RX_SPI
#define RX_CHANNELS_AETR

/* ---------------- UART ---------------- */

// USART1 = GPS SAM-M10Q (J2) - FWD doleva -> J1 na GPS miri dozadu -> align_mag = CW90FLIP
#define USE_GPS
#define UART1_TX_PIN        PA9
#define UART1_RX_PIN        PA10
#define GPS_UART            SERIAL_PORT_USART1

// USART2 = zalozni pajeci body TX2/RX2 (napr. pro UART prijimac CRSF/SBUS)
#define UART2_TX_PIN        PA2
#define UART2_RX_PIN        PA3

// USART3 RX = telemetrie ze vsech 4 ESC (AM32, KISS telemetrie), TX nezapojeny
#define UART3_RX_PIN        PB11
#define ESC_SENSOR_UART     SERIAL_PORT_USART3

/* ---------------- Motory (DShot) ---------------- */
// DSH1..DSH4 -> konektor J1 (1:1; na ESC jsou DSH1/DSH2 prohozene: J1.3=ESC2, J1.4=ESC1).
// FWD = doleva (uzsi stranou vpred podle sipky na ESC, F.Cu nahoru):
// Betaflight Quad X: 1 = vzadu vpravo (ESC2), 2 = vpredu vpravo (ESC1),
//                    3 = vzadu vlevo (ESC4), 4 = vpredu vlevo (ESC3).
#define MOTOR1_PIN          PC6             // TIM8_CH1 -> J1.3 -> ESC2 (vzadu vpravo)
#define MOTOR2_PIN          PC7             // TIM8_CH2 -> J1.4 -> ESC1 (vpredu vpravo)
#define MOTOR3_PIN          PC9             // TIM8_CH4 -> J1.6 -> ESC4 (vzadu vlevo)
#define MOTOR4_PIN          PC8             // TIM8_CH3 -> J1.5 -> ESC3 (vpredu vlevo)

// DShot pres burst (TIM8_UP, DMA2 Stream1). Bez nej by CH1-CH3 na volbe 0 sdilely
// DMA2 Stream2 a neinicializoval by se zadny motor. Volby nize jsou proto bez kolize.
#define DEFAULT_DSHOT_BURST DSHOT_DMAR_ON

#define TIMER_PIN_MAPPING \
    TIMER_PIN_MAP( 0, MOTOR1_PIN, 2, 1) \
    TIMER_PIN_MAP( 1, MOTOR2_PIN, 2, 1) \
    TIMER_PIN_MAP( 2, MOTOR3_PIN, 2, 0) \
    TIMER_PIN_MAP( 3, MOTOR4_PIN, 2, 1)

/* ---------------- Mereni baterie ---------------- */

#define ADC_VBAT_PIN        PC0             // delic R6 56k / R7 10k -> x6,6
#define ADC_CURR_PIN        PA0             // INA139 na ESC desce, 20 mV/A (R4 0,20 mOhm + R5 100k)
#define ADC1_DMA_OPT        0
#define DEFAULT_VOLTAGE_METER_SOURCE VOLTAGE_METER_ADC
#define DEFAULT_CURRENT_METER_SOURCE CURRENT_METER_ADC
#define DEFAULT_VOLTAGE_METER_SCALE  66
#define DEFAULT_CURRENT_METER_SCALE  200    // R4 Bourns CSS2H-3920R-L200FE (0,20 mOhm) + INA139 + 100k = 20 mV/A

/* ---------------- LED a bzucak ---------------- */
// Vsechno aktivni v 1 -> v Betaflightu "INVERTED" (vychozi je aktivni v 0)
#define LED0_PIN            PB5             // D8 (sit BETA_INAV)
#define LED0_INVERTED
#define LED1_PIN            PB8             // D9
#define LED1_INVERTED
#define BEEPER_PIN          PC13            // aktivni 5V bzucak pres Q1 BC847B
#define BEEPER_INVERTED
