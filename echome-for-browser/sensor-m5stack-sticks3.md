# Sensor: M5Stack StickS3 (SKU K150)

Source: https://docs.m5stack.com/en/core/StickS3. This is the wearable sensor used for the Echome browser project. Summarised Dec 2026.

## Key specs
- **Chip:** ESP32-S3-PICO-1-N8R8. Dual-core Xtensa LX7 at 240 MHz, 8 MB flash, 8 MB PSRAM.
- **Motion sensor (IMU):** Bosch BMI270, 6-axis (accelerometer + gyroscope). I2C address 0x68 on SDA G47 / SCL G48. Its interrupt line is routed through the M5PM1 power chip.
- **Wireless:** 2.4 GHz Wi-Fi. The docs page doesn't mention Bluetooth, but the ESP32-S3 chip supports BLE 5 (from the Espressif chip spec, not this page).
- **Display:** 1.14" ST7789P3, 135x240
- **Buttons:** KEY1 (G11) and KEY2 (G12) are programmable. Power button: single click turns it on or resets, double click turns it off.
- **Audio:** ES8311 codec, MEMS microphone, 1 W speaker through an AW8737 amp. On battery, keep speaker volume below about 75% to avoid reboots.
- **IR:** transmitter (G46) and receiver (G42).
- **Battery:** 250 mAh. Full-load draw is listed at 519 mA.
- **Size:** 48 x 24 x 15 mm, 20 g
- **USB-C:** power, programming, and serial (USB CDC enabled on boot in the PlatformIO config)
- **Ports:** Grove PORT.A (G9, G10) and a 16-pin Hat2 bus

## Programming
- Arduino IDE (libraries: M5Unified, M5GFX, M5PM1), UiFlow2 (MicroPython), ESP-IDF, or PlatformIO
- PlatformIO settings: espressif32@6.12.0, board esp32-s3-devkitc-1, default_8MB.csv partitions, qio_opi memory, `ARDUINO_USB_CDC_ON_BOOT=1`

## Ways to get motion data into a browser
| Route | How | Notes |
|---|---|---|
| **Web Bluetooth (BLE)** | Firmware advertises a GATT service; the page subscribes to notifications | Wireless, needs no server. Works in Chrome/Edge (desktop and Android). Not supported in Safari/iOS. Best fit for a wrist wearable. |
| **Wi-Fi + WebSocket** | Device joins the network (or acts as an access point) and streams to the page | Works in any browser, but needs network setup, and an HTTPS page can't open an insecure `ws://` connection. Uses more battery. |
| **Web Serial (USB)** | Page reads the USB CDC serial port | Simplest to prototype with, but needs a cable. Chrome/Edge desktop only. |

## Watch out for
- The IMU shares its I2C bus with the audio codec and the power chip, so heavy extra I2C traffic could cause conflicts.
- The battery is small: wireless streaming plus the screen plus the speaker will drain it quickly.
- IR receiving needs the ESP32 RMT peripheral, with the speaker amp switched off.

## Suggested starting point
Prototype with Web Serial (quickest to debug), then move to Web Bluetooth so the wristband is wireless. Stream accelerometer and gyro data at around 50–100 Hz and turn it into sound in the browser with the Web Audio API.
