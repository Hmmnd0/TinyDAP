#pragma once

/* Rev A production board pin map (ESP32-S3-PICO-1).
 * Source: hardware/rev-a/kicad/mcu.kicad_sch. Keep the two in step.
 *
 * PIN MAP ONLY. Rev A won't play audio with this firmware yet. Still to write:
 *   - CS43131 driver (I2C setup, reset and power sequencing, 1.8 V enable)
 *   - I2S as clock slave (the DAC drives BCLK and WS when I2S_DIR is low)
 *   - SD power switch: SD_PWR_EN high before mounting the card
 *   - hold-PLAY power-off (deep sleep) and wake */

/* CS43131 through the 1.8 V level shifter */
#define BOARD_I2S_PORT  0
#define BOARD_I2S_BCLK  17
#define BOARD_I2S_WS    15
#define BOARD_I2S_DOUT  44
#define BOARD_I2S_DIR   45  /* strapping pin: must be low at reset */
#define BOARD_DAC_RESET 18  /* low = reset */
#define BOARD_DAC_INT   43  /* open-drain, also the boot log pin */
#define BOARD_AUD_EN    14  /* 1.8 V audio supply */
#define BOARD_I2C_SCL   8
#define BOARD_I2C_SDA   9

/* SSD1306 128x64 OLED, 4-wire SPI */
#define BOARD_OLED_SPI_HOST SPI2_HOST
#define BOARD_OLED_SCK  39
#define BOARD_OLED_MOSI 38
#define BOARD_OLED_CS   48
#define BOARD_OLED_DC   47
#define BOARD_OLED_RES  21

/* Buttons to GND */
#define BOARD_BTN_PLAY  0   /* strapping pin: held during reset = USB download mode */
#define BOARD_BTN_PREV  13
#define BOARD_BTN_NEXT  12
#define BOARD_BTN_VOLUP 6
#define BOARD_BTN_VOLDN 4

/* microSD, 4-bit wiring */
#define BOARD_SD_CLK    16
#define BOARD_SD_CMD    2
#define BOARD_SD_D0     42
#define BOARD_SD_D1     41
#define BOARD_SD_D2     5
#define BOARD_SD_D3     7
#define BOARD_SD_DET    40
#define BOARD_SD_PWR_EN 1

/* Battery and power */
#define BOARD_BAT_SENSE 10  /* ADC1 */
#define BOARD_CHG_STAT1 11
#define BOARD_CHG_STAT2 3
#define BOARD_PWR_MODE  46  /* strapping pin: must be low at reset */
