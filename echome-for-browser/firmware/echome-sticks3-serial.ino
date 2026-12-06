// Echome: StickS3 motion over USB serial AND Bluetooth LE
//
// USB serial (unchanged): one line per reading at about 100 Hz
//   ax,ay,az,gx,gy,gz      (accelerometer in g, gyroscope in degrees per second)
//   key1 / key2            (button presses, on their own lines)
//
// Bluetooth LE: device name "Echome StickS3"
//   Service        a3c87500-8ed3-4bdf-8a39-a01bebede295
//   Characteristic a3c87501-8ed3-4bdf-8a39-a01bebede295 (notify), 15 bytes, little-endian:
//     int16 ax, ay, az   accelerometer in milli-g
//     int16 gx, gy, gz   gyroscope in tenths of a degree per second
//     uint8 event        0 = none, 1 = KEY1 pressed, 2 = KEY2 pressed
//     uint16 time        milliseconds (wraps), so the page can measure the time between readings
//
// Arduino IDE setup:
//   - Install the M5Stack board package and the M5Unified library.
//   - Board: M5StickS3 (or ESP32S3 Dev Module).
//   - Tools > USB CDC On Boot: Enabled  (so Serial goes over USB-C).
//   - The BLE library comes with the ESP32 / M5Stack board package.
// If KEY1 and KEY2 come out swapped, swap BtnA and BtnB below.

#include <M5Unified.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>

#define SERVICE_UUID "a3c87500-8ed3-4bdf-8a39-a01bebede295"
#define CHAR_UUID    "a3c87501-8ed3-4bdf-8a39-a01bebede295"

BLECharacteristic* imuChar = nullptr;
volatile bool bleConnected = false;
uint8_t pendingEvent = 0;

class ServerCallbacks : public BLEServerCallbacks {
  void onConnect(BLEServer* server) override { bleConnected = true; }
  void onDisconnect(BLEServer* server) override {
    bleConnected = false;
    BLEDevice::startAdvertising();   // let the page reconnect
  }
};

void showStatus(const char* line) {
  M5.Display.fillRect(0, 40, M5.Display.width(), 30, TFT_BLACK);
  M5.Display.setTextColor(TFT_WHITE);
  M5.Display.drawString(line, 10, 40);
}

void showBle() {
  M5.Display.fillRect(0, 75, M5.Display.width(), 30, TFT_BLACK);
  M5.Display.setTextColor(bleConnected ? TFT_GREEN : TFT_DARKGREY);
  M5.Display.drawString(bleConnected ? "BLE connected" : "BLE waiting", 10, 75);
}

void setup() {
  auto cfg = M5.config();
  M5.begin(cfg);
  Serial.begin(115200);

  M5.Display.setRotation(1);
  M5.Display.fillScreen(TFT_BLACK);
  M5.Display.setTextSize(2);
  M5.Display.setTextColor(TFT_ORANGE);
  M5.Display.drawString("echome", 10, 10);
  showStatus("streaming");

  BLEDevice::init("Echome StickS3");
  BLEServer* server = BLEDevice::createServer();
  server->setCallbacks(new ServerCallbacks());
  BLEService* service = server->createService(SERVICE_UUID);
  imuChar = service->createCharacteristic(CHAR_UUID, BLECharacteristic::PROPERTY_NOTIFY);
  imuChar->addDescriptor(new BLE2902());
  service->start();
  BLEAdvertising* adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SERVICE_UUID);
  adv->setScanResponse(true);
  BLEDevice::startAdvertising();
  showBle();
}

static void put16(uint8_t* p, int v) {
  if (v > 32767) v = 32767;
  if (v < -32768) v = -32768;
  p[0] = v & 0xFF;
  p[1] = (v >> 8) & 0xFF;
}

void loop() {
  M5.update();

  if (M5.BtnA.wasPressed()) { Serial.println("key1"); pendingEvent = 1; showStatus("rest set"); }
  if (M5.BtnB.wasPressed()) { Serial.println("key2"); pendingEvent = 2; showStatus("next mode"); }

  static bool lastBle = false;
  if (bleConnected != lastBle) { lastBle = bleConnected; showBle(); }

  static uint32_t last = 0;
  uint32_t now = millis();
  if (now - last < 10) return;   // about 100 readings per second
  last = now;

  M5.Imu.update();
  auto d = M5.Imu.getImuData();

  Serial.printf("%.3f,%.3f,%.3f,%.1f,%.1f,%.1f\n",
                d.accel.x, d.accel.y, d.accel.z,
                d.gyro.x, d.gyro.y, d.gyro.z);

  if (bleConnected) {
    uint8_t buf[15];
    put16(buf + 0, (int)lroundf(d.accel.x * 1000));
    put16(buf + 2, (int)lroundf(d.accel.y * 1000));
    put16(buf + 4, (int)lroundf(d.accel.z * 1000));
    put16(buf + 6, (int)lroundf(d.gyro.x * 10));
    put16(buf + 8, (int)lroundf(d.gyro.y * 10));
    put16(buf + 10, (int)lroundf(d.gyro.z * 10));
    buf[12] = pendingEvent;
    buf[13] = now & 0xFF;
    buf[14] = (now >> 8) & 0xFF;
    imuChar->setValue(buf, sizeof(buf));
    imuChar->notify();
    pendingEvent = 0;
  } else {
    pendingEvent = 0;   // button presses still reach the page over USB
  }
}
