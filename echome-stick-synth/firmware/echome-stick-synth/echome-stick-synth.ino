// Echome stick synth — firmware for your own M5Stack StickS3 (not for Echome's sensors).
//
// The stick plays the Echome-style "orientation plays a scale" mode by itself:
//   motion sensor -> tilt / roll / spin / speed -> scale note logic -> synthesised instruments
//   -> the built-in speaker, a PCM5102A DAC board on the Hat2 header, or both.
// A browser page (echome-stick-synth-control.html) connects over Bluetooth to change settings and watch.
//
// Buttons:  KEY1 (front) click  = this pose becomes the resting pose; heading (spin) resets to 0
//           KEY2 (side)  click  = next instrument
//           KEY1 (front) hold   = next output: speaker -> DAC board -> both
//           KEY2 (side)  hold   = sound off / on
//
// DAC board (PCM5102A) on the Hat2 header: VIN -> 3V3_L2 (pin 13), GND -> GND (pin 1), SCK -> GND,
//           BCK -> G5 (pin 2), LCK -> G6 (pin 6), DIN -> G7 (pin 8). Its 3.5 mm jack goes to the speaker.
//
// Build: Arduino IDE with the "esp32" boards package and the M5Unified library (both up to date).
// Board: "M5StickS3" if listed, otherwise "ESP32S3 Dev Module" with USB CDC On Boot enabled.
// Keep stick_core.h in the same folder as this file.

#include <BLEDevice.h>      // Bluetooth first, as in Espressif's own BLE examples
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>
#include <M5Unified.h>
#include <Preferences.h>
#include "stick_core.h"

#define DEVICE_NAME "Echome Stick Synth"
#define SVC_UUID    "a3c87600-8ed3-4bdf-8a39-a01bebede295"
#define TELE_UUID   "a3c87601-8ed3-4bdf-8a39-a01bebede295"   // notify: 16-byte status, ~30 per second
#define PARAM_UUID  "a3c87602-8ed3-4bdf-8a39-a01bebede295"   // write: [id u8][value float32 LE] repeated
#define DUMP_UUID   "a3c87603-8ed3-4bdf-8a39-a01bebede295"   // read: all settings as float32 LE, in id order

static const char* INST_NAMES[10] = {"Piano", "Xylophone", "Celesta", "Marimba", "Cello",
                                     "Harp", "Guitar", "Accordion", "Percussion", "Multi"};
static const char* OUT_NAMES[3] = {"SPEAKER", "DAC", "SPK+DAC"};
static const char* NOTE_NAMES[12] = {"C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"};

// ---------------------------------------------------------------------------------------
// state
// ---------------------------------------------------------------------------------------
es::Params P;
es::Orient O;
es::ScalePlayer A;
static es::Synth syn;
es::NoteQueue noteQ;
Preferences prefs;
m5::Speaker_Class dacOut;                 // second sound output: the DAC board, on the other I2S port
bool dacReady = false;
volatile bool useSpk = true, useDac = false;

BLEServer* server = nullptr;
BLECharacteristic* teleChar = nullptr;
BLECharacteristic* dumpChar = nullptr;
volatile bool bleConnected = false, restartAdv = false;
volatile bool paramsChanged = true, wantKey1 = false, wantKey2 = false, wantSave = false, wantTest = false, wantDefaults = false;
volatile int  wantMute = -1;              // -1 none, 0 off, 1 on
bool muted = false;

int lastNote = 0, lastInst = 0; uint8_t noteCount = 0; float lastVel = 0;
volatile float audioLoad = 0;
uint32_t testUntil = 0;

// ---------------------------------------------------------------------------------------
// Bluetooth
// ---------------------------------------------------------------------------------------
class ServerCB : public BLEServerCallbacks {
  void onConnect(BLEServer*) override { bleConnected = true; paramsChanged = true; }
  void onDisconnect(BLEServer*) override { bleConnected = false; restartAdv = true; }
};

void handleMessage(uint8_t id, float v) {
  if (id < es::P_COUNT) { P.set(id, v); paramsChanged = true; return; }
  switch (id) {
    case es::C_KEY1: wantKey1 = true; break;
    case es::C_KEY2: wantKey2 = true; break;
    case es::C_MUTE: wantMute = v >= 0.5f ? 1 : 0; break;
    case es::C_SAVE: wantSave = true; break;
    case es::C_TEST: wantTest = true; break;
    case es::C_DEFAULTS: wantDefaults = true; break;
  }
}
class ParamCB : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* c) override {
    auto val = c->getValue();                                // std::string or String, depending on the core version
    const uint8_t* d = (const uint8_t*)val.c_str();
    size_t n = val.length();
    for (size_t i = 0; i + 5 <= n; i += 5) { float v; memcpy(&v, d + i + 1, 4); handleMessage(d[i], v); }
  }
};

void setupBle() {
  BLEDevice::init(DEVICE_NAME);
  server = BLEDevice::createServer();
  server->setCallbacks(new ServerCB());
  BLEService* svc = server->createService(SVC_UUID);
  teleChar = svc->createCharacteristic(TELE_UUID, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY);
  teleChar->addDescriptor(new BLE2902());
  BLECharacteristic* paramChar = svc->createCharacteristic(PARAM_UUID, BLECharacteristic::PROPERTY_WRITE | BLECharacteristic::PROPERTY_WRITE_NR);
  paramChar->setCallbacks(new ParamCB());
  dumpChar = svc->createCharacteristic(DUMP_UUID, BLECharacteristic::PROPERTY_READ);
  dumpChar->setValue((uint8_t*)P.v, sizeof(P.v));
  svc->start();
  BLEAdvertising* adv = BLEDevice::getAdvertising();
  adv->addServiceUUID(SVC_UUID);
  adv->setScanResponse(true);
  BLEDevice::startAdvertising();
}

void sendTelemetry() {
  uint8_t b[16];
  auto put16 = [&](int o, float x) { int16_t v = (int16_t)lroundf(es::clampf(x, -3.2f, 3.2f) * 10000); memcpy(b + o, &v, 2); };
  put16(0, O.tilt); put16(2, O.roll); put16(4, O.spin); put16(6, O.speed);
  b[8] = (uint8_t)lastNote; b[9] = (uint8_t)lroundf(lastVel * 127); b[10] = noteCount; b[11] = (uint8_t)lastInst;
  int bat = M5.Power.getBatteryLevel(); b[12] = (bat >= 0 && bat <= 100) ? (uint8_t)bat : 255;
  b[13] = (uint8_t)es::clampf(audioLoad * 100, 0, 255);
  b[14] = (muted ? 1 : 0) | (O.hasRest ? 2 : 0) | (A.vertical ? 4 : 0) | (A.useRoll ? 8 : 0) | (dacReady ? 16 : 0) | (syn.full ? 32 : 0);
  b[15] = (uint8_t)A.deg;
  teleChar->setValue(b, sizeof(b));
  teleChar->notify();
}

// ---------------------------------------------------------------------------------------
// audio task: renders blocks and queues them on the built-in speaker
// ---------------------------------------------------------------------------------------
constexpr int CHUNK = es::BLOCK * 2;          // 512 samples = 16 ms per speaker buffer
static int16_t abuf[3][CHUNK];

void audioTask(void*) {
  float f[es::BLOCK];
  int bi = 0;
  for (;;) {
    uint32_t t0 = micros();
    for (int half = 0; half < 2; half++) {
      es::NoteEvent ev;
      while (noteQ.pop(ev)) syn.noteOn(ev.inst, ev.midi, ev.vel);
      syn.render(f, es::BLOCK);
      for (int s = 0; s < es::BLOCK; s++) abuf[bi][half * es::BLOCK + s] = (int16_t)lroundf(f[s] * 32767.0f);
    }
    float busy = (micros() - t0) / (CHUNK * 1e6f / es::SR);
    audioLoad = audioLoad * 0.95f + busy * 0.05f;
    bool spk = useSpk, dac = useDac && dacReady;
    if (!spk && !dac) spk = true;                           // never stall: fall back to the speaker
    // wait for a free slot on each output in use (one buffer playing, one queued)
    while ((spk && M5.Speaker.isPlaying(0) >= 2) || (dac && dacOut.isPlaying(0) >= 2)) vTaskDelay(1);
    if (spk) M5.Speaker.playRaw(abuf[bi], CHUNK, (uint32_t)es::SR, false, 1, 0);
    if (dac) dacOut.playRaw(abuf[bi], CHUNK, (uint32_t)es::SR, false, 1, 0);
    bi = (bi + 1) % 3;                                      // three buffers: never overwrite one still queued
  }
}

// DAC board: a second M5Unified speaker output on the I2S port the built-in speaker does not use.
// The PCM5102A makes its own clock (SCK tied to GND), so it needs only BCK, LCK and DIN.
void setupDac() {
  auto c = dacOut.config();
  c.pin_bck = 5; c.pin_ws = 6; c.pin_data_out = 7; c.pin_mck = I2S_PIN_NO_CHANGE;
  c.i2s_port = (M5.Speaker.config().i2s_port == I2S_NUM_0) ? I2S_NUM_1 : I2S_NUM_0;
  c.sample_rate = (uint32_t)es::SR;
  c.stereo = false;                                         // mono: the same sound on left and right
  c.task_pinned_core = 1;
  dacOut.config(c);
  dacReady = dacOut.begin();
  Serial.printf("DAC board output on I2S%d: %s\n", (int)c.i2s_port, dacReady ? "ready" : "FAILED");
}

// ---------------------------------------------------------------------------------------
// saved settings
// ---------------------------------------------------------------------------------------
void loadSettings() {
  prefs.begin("esynth", false);
  size_t n = prefs.getBytesLength("p");                    // older saves have fewer settings: keep defaults for the rest
  if (n > 0 && n <= sizeof(P.v) && n % 4 == 0) {
    float v[es::P_COUNT]; prefs.getBytes("p", v, n);
    for (int i = 0; i < (int)(n / 4); i++) P.set(i, v[i]);
  }
  if (prefs.getBytesLength("rest") == sizeof(es::V3)) { prefs.getBytes("rest", &O.restUp, sizeof(es::V3)); O.hasRest = true; }
}
void saveSettings() { prefs.putBytes("p", P.v, sizeof(P.v)); }
void saveRest() { if (O.hasRest) prefs.putBytes("rest", &O.restUp, sizeof(es::V3)); }

// ---------------------------------------------------------------------------------------
// screen
// ---------------------------------------------------------------------------------------
bool screenOn = true;
uint32_t lastScreenSig = 0xFFFFFFFF;
void drawScreen(bool force = false) {
  if (!screenOn) return;
  int bat = M5.Power.getBatteryLevel();
  uint32_t sig = (bleConnected ? 1u : 0u) | (muted ? 2u : 0u) | ((uint32_t)P.i(es::P_INST) << 2) | ((uint32_t)lastNote << 8) | ((uint32_t)(bat & 0xFF) << 16) | ((uint32_t)P.i(es::P_OUTPUT) << 24);
  if (!force && sig == lastScreenSig) return;          // redraw only when something shown has changed
  lastScreenSig = sig;
  auto& d = M5.Display;
  d.startWrite();
  d.fillScreen(BLACK);
  d.setTextSize(2);
  d.setTextColor(WHITE); d.setCursor(4, 4); d.print("STICK SYNTH");
  d.setTextColor(bleConnected ? GREEN : YELLOW); d.setCursor(4, 28); d.print(bleConnected ? "CONNECTED" : "ADVERTISING");
  d.setTextColor(CYAN); d.setCursor(4, 52); d.print(INST_NAMES[P.i(es::P_INST)]);
  d.setTextColor(WHITE); d.setCursor(4, 76);
  if (muted) { d.setTextColor(RED); d.print("SOUND OFF"); }
  else if (lastNote > 0) d.printf("%s%d", NOTE_NAMES[lastNote % 12], lastNote / 12 - 1);
  d.setTextColor(WHITE); d.setCursor(4, 100);
  if (bat >= 0) d.printf("BAT %d%%", bat);
  d.setTextColor(P.i(es::P_OUTPUT) && !dacReady ? RED : MAGENTA); d.setCursor(4, 124); d.print(OUT_NAMES[P.i(es::P_OUTPUT)]);
  d.endWrite();
}

// ---------------------------------------------------------------------------------------
// setup / loop
// ---------------------------------------------------------------------------------------
void applySettings() {
  syn.masterTgt = P.v[es::P_VOL];
  M5.Speaker.setVolume((uint8_t)lroundf(P.v[es::P_SPKVOL] * 255));
  if (dacReady) dacOut.setVolume((uint8_t)lroundf(P.v[es::P_DACVOL] * 255));
  int out = P.i(es::P_OUTPUT);
  bool spk = out != 1, dac = out != 0;
  if (useSpk && !spk) M5.Speaker.stop();                   // silence an output that has just been switched off
  if (useDac && !dac && dacReady) dacOut.stop();
  useSpk = spk; useDac = dac;
  int det = P.i(es::P_DETAIL);                            // auto: full detail when the DAC board is in use
  syn.full = det == 2 || (det == 0 && dac);
  bool want = P.b(es::P_SCREEN);
  if (want != screenOn) { screenOn = want; M5.Display.setBrightness(screenOn ? 128 : 0); if (screenOn) drawScreen(true); }
  dumpChar->setValue((uint8_t*)P.v, sizeof(P.v));
}

void setup() {
  auto cfg = M5.config();
  M5.begin(cfg);
  Serial.begin(115200);
  M5.Display.setRotation(1);
  M5.Display.setBrightness(128);

  loadSettings();
  if (!M5.Imu.isEnabled()) { M5.Display.setTextColor(RED); M5.Display.setCursor(4, 4); M5.Display.print("IMU ERROR"); }
  if (!M5.Speaker.isEnabled()) { M5.Display.setTextColor(RED); M5.Display.setCursor(4, 28); M5.Display.print("NO SPEAKER"); }
  M5.Speaker.setVolume((uint8_t)lroundf(P.v[es::P_SPKVOL] * 255));
  syn.masterTgt = syn.master = P.v[es::P_VOL];

  setupDac();
  setupBle();
  paramsChanged = true;                                     // apply output, levels and detail before the first note
  xTaskCreatePinnedToCore(audioTask, "audio", 8192, nullptr, 5, nullptr, 1);   // same core as loop, higher priority
  drawScreen(true);
  Serial.println("Echome Stick Synth ready");
}

void loop() {
  M5.update();
  static uint32_t lastImu = 0, lastCtrl = 0, lastTele = 0, lastDraw = 0, advAt = 0;
  uint32_t nowUs = micros(), nowMs = millis();

  // motion: every new sensor reading updates the orientation
  if (M5.Imu.update()) {
    auto d = M5.Imu.getImuData();
    float dt = lastImu ? (nowUs - lastImu) / 1e6f : 0.01f; lastImu = nowUs;
    if (dt > 0 && dt < 0.1f) O.update(es::v3(d.accel.x, d.accel.y, d.accel.z), es::v3(d.gyro.x, d.gyro.y, d.gyro.z), dt, P);
  }

  // buttons and remote commands
  if (M5.BtnA.wasHold()) { P.set(es::P_OUTPUT, (P.i(es::P_OUTPUT) + 1) % 3); paramsChanged = true; saveSettings(); }
  if (M5.BtnA.wasClicked() || wantKey1) { wantKey1 = false; O.setRest(); saveRest(); }
  if (M5.BtnB.wasClicked() || wantKey2) { wantKey2 = false; P.set(es::P_INST, (P.i(es::P_INST) + 1) % 10); paramsChanged = true; }
  if (M5.BtnB.wasHold()) { muted = !muted; }
  if (wantMute >= 0) { muted = wantMute == 1; wantMute = -1; }
  if (wantDefaults) { wantDefaults = false; P.reset(); paramsChanged = true; }
  if (wantSave) { wantSave = false; saveSettings(); }
  if (wantTest) { wantTest = false; testUntil = nowMs + 1500; es::NoteEvent ev = {A.last > 0 ? A.last : 72, 0.8f, P.i(es::P_INST) % 9}; noteQ.push(ev); }
  if (paramsChanged) { paramsChanged = false; applySettings(); }
  syn.muted = muted;

  // control at 100 Hz, as the page does: speed smoothing, note logic, volume and reverb send
  if (nowMs - lastCtrl >= 10) {
    lastCtrl = nowMs;
    O.smoothSpeed();
    es::NoteEvent ev;
    if (A.tick(O, P, 0.01f, ev)) { noteQ.push(ev); lastNote = ev.midi; lastVel = ev.vel; lastInst = ev.inst; noteCount++; }
    syn.busVolTgt = nowMs < testUntil ? fmaxf(A.volTarget, 0.8f) : A.volTarget;
    syn.sendTgt = A.revSend;
  }

  // Bluetooth: status ~30 per second; restart advertising after a disconnect
  if (bleConnected && nowMs - lastTele >= 33) { lastTele = nowMs; sendTelemetry(); }
  if (restartAdv) { restartAdv = false; advAt = nowMs + 200; }
  if (advAt && nowMs >= advAt) { advAt = 0; BLEDevice::startAdvertising(); }

  if (nowMs - lastDraw >= 250) { lastDraw = nowMs; drawScreen(); }
  delay(1);
}
