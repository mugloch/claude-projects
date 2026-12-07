#include <M5Unified.h>

#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLEUtils.h>
#include <BLE2902.h>

// ============================================================================
// BLE configuration
// ============================================================================

#define DEVICE_NAME "M5StickS3-IMU"
#define DEVICE_NUM  "24"

#define SERVICE_UUID \
  "19b10240-e8f2-537e-4f6c-d104768a1214"

// Sensor number 7:
//  #define SERVICE_UUID \
  "19b10070-e8f2-537e-4f6c-d104768a1214"

#define CHARACTERISTIC_UUID \
  "7e400002-b5a3-f393-e0a9-e50e24dcca9e"

// ============================================================================
// BLE objects
// ============================================================================

BLEServer* bleServer = nullptr;
BLECharacteristic* imuCharacteristic = nullptr;

bool bleConnected = false;

// ============================================================================
// Display and button configuration
// ============================================================================

bool displayOn = true;

const uint8_t DISPLAY_BRIGHTNESS = 128;

// ============================================================================
// Data packet
//
// 17 bytes total:
//
// Bytes  0-3  uint32_t timestamp
// Bytes  4-5  int16_t  accelX
// Bytes  6-7  int16_t  accelY
// Bytes  8-9  int16_t  accelZ
// Bytes 10-11 int16_t  gyroX
// Bytes 12-13 int16_t  gyroY
// Bytes 14-15 int16_t  gyroZ
// Byte      16 uint8_t  buttonA
//
// buttonA = 1 while the front blue button is pressed
// buttonA = 0 when it is released
//
// Packed to prevent padding bytes being added by the compiler.
// ============================================================================

struct __attribute__((packed)) IMUPacket
{
    uint32_t timestamp;

    int16_t accelX;
    int16_t accelY;
    int16_t accelZ;

    int16_t gyroX;
    int16_t gyroY;
    int16_t gyroZ;

    uint8_t buttonA;

    int16_t roll;
    int16_t pitch;
    int16_t yaw;
};

static_assert(sizeof(IMUPacket) == 23,
              "IMUPacket must be exactly 23 bytes");



// ============================================================================
// Madgwick sensor fusion
// ============================================================================

float q0 = 1.0f;
float q1 = 0.0f;
float q2 = 0.0f;
float q3 = 0.0f;

// Filter gain.
// Higher = stronger accelerometer correction.
// Lower = smoother gyro-dominated response.
float beta = 0.10f;

// Orientation output, degrees
float roll = 0.0f;
float pitch = 0.0f;
float yaw = 0.0f;

uint32_t lastFilterTime = 0;


// ---------------------------------------------------------------------------
// Madgwick IMU update
//
// Accelerometer: g
// Gyroscope: degrees/second
// dt: seconds
// ---------------------------------------------------------------------------

void madgwickUpdate(float gx, float gy, float gz,
                    float ax, float ay, float az,
                    float dt)
{
    // Convert gyro from degrees/sec to radians/sec

    gx *= PI / 180.0f;
    gy *= PI / 180.0f;
    gz *= PI / 180.0f;

    float qDot0, qDot1, qDot2, qDot3;

    float norm;

    float s0, s1, s2, s3;

    float _2q0 = 2.0f * q0;
    float _2q1 = 2.0f * q1;
    float _2q2 = 2.0f * q2;
    float _2q3 = 2.0f * q3;

    float _4q0 = 4.0f * q0;
    float _4q1 = 4.0f * q1;
    float _4q2 = 4.0f * q2;

    float _8q1 = 8.0f * q1;
    float _8q2 = 8.0f * q2;

    float q0q0 = q0 * q0;
    float q1q1 = q1 * q1;
    float q2q2 = q2 * q2;
    float q3q3 = q3 * q3;

    // Quaternion derivative from gyroscope

    qDot0 = 0.5f * (-q1 * gx - q2 * gy - q3 * gz);
    qDot1 = 0.5f * ( q0 * gx + q2 * gz - q3 * gy);
    qDot2 = 0.5f * ( q0 * gy - q1 * gz + q3 * gx);
    qDot3 = 0.5f * ( q0 * gz + q1 * gy - q2 * gx);

    // Only apply accelerometer correction if acceleration is valid

    norm = sqrtf(ax * ax + ay * ay + az * az);

    if (norm > 0.0001f)
    {
        ax /= norm;
        ay /= norm;
        az /= norm;

        // Gradient descent algorithm

        s0 = _4q0 * q2q2
           + _2q2 * ax
           + _4q0 * q1q1
           - _2q1 * ay;

        s1 = _4q1 * q3q3
           - _2q3 * ax
           + 4.0f * q0q0 * q1
           - _2q0 * ay
           - _4q1
           + _8q1 * q1q1
           + _8q1 * q2q2
           + _4q1 * az;

        s2 = 4.0f * q0q0 * q2
           + _2q0 * ax
           + _4q2 * q3q3
           - _2q3 * ay
           - _4q2
           + _8q2 * q1q1
           + _8q2 * q2q2
           + _4q2 * az;

        s3 = 4.0f * q1q1 * q3
           - _2q1 * ax
           + 4.0f * q2q2 * q3
           - _2q2 * ay;

        // Normalise gradient

        norm = sqrtf(s0*s0 + s1*s1 + s2*s2 + s3*s3);

        if (norm > 0.0001f)
        {
            s0 /= norm;
            s1 /= norm;
            s2 /= norm;
            s3 /= norm;

            // Apply accelerometer feedback

            qDot0 -= beta * s0;
            qDot1 -= beta * s1;
            qDot2 -= beta * s2;
            qDot3 -= beta * s3;
        }
    }

    // Integrate quaternion rate of change

    q0 += qDot0 * dt;
    q1 += qDot1 * dt;
    q2 += qDot2 * dt;
    q3 += qDot3 * dt;

    // Normalise quaternion

    norm = sqrtf(q0*q0 + q1*q1 + q2*q2 + q3*q3);

    if (norm > 0.0001f)
    {
        q0 /= norm;
        q1 /= norm;
        q2 /= norm;
        q3 /= norm;
    }

    // Convert quaternion to Euler angles

    roll = atan2f(
        2.0f * (q0*q1 + q2*q3),
        1.0f - 2.0f * (q1*q1 + q2*q2)
    ) * 180.0f / PI;

    pitch = asinf(
        constrain(
            2.0f * (q0*q2 - q3*q1),
            -1.0f,
            1.0f
        )
    ) * 180.0f / PI;

    yaw = atan2f(
        2.0f * (q0*q3 + q1*q2),
        1.0f - 2.0f * (q2*q2 + q3*q3)
    ) * 180.0f / PI;
}


// ============================================================================
// Display functions
// ============================================================================

void drawStaticDisplay()
{
    if (!displayOn) return;

    M5.Display.fillScreen(BLACK);
    M5.Display.setTextColor(WHITE);
    M5.Display.setTextSize(3);

    M5.Display.setCursor(5, 5);
    M5.Display.println("ECHOME");

    M5.Display.setCursor(5, 35);
    M5.Display.setTextColor(CYAN);
    M5.Display.printf("SENSOR: %s\n", DEVICE_NUM);

    M5.Display.setTextColor(GREEN);
    M5.Display.setCursor(5, 65);

    if (bleConnected==true)
    {
        M5.Display.println("CONNECTED");
    }
    else
    {
        M5.Display.println("ADVERTISING");
    }

    int batteryLevel = M5.Power.getBatteryLevel();

    M5.Display.setTextColor(WHITE);
    M5.Display.setCursor(5, 95);
    M5.Display.printf("BATTERY: %d%%", batteryLevel);

    //M5.Display.setTextColor(WHITE);
    //M5.Display.setCursor(5, 65);
    //M5.Display.println("A = Accelerometer");

    //M5.Display.setCursor(5, 80);
    //M5.Display.println("G = Gyroscope");
}

void updateDisplay(float ax, float ay, float az,
                   float gx, float gy, float gz)
{
    if (!displayOn) return;

    // Refresh the BLE connection status.
    M5.Display.fillRect(0, 40, M5.Display.width(), 16, BLACK);
    M5.Display.setCursor(5, 42);

    if (bleConnected)
    {
        M5.Display.setTextColor(GREEN);
        M5.Display.println("CONNECTED");
    }
    else
    {
        M5.Display.setTextColor(YELLOW);
        M5.Display.println("ADVERTISING");
    }

    // Refresh the IMU readings.
    M5.Display.fillRect(0, 95, M5.Display.width(), 40, BLACK);
    M5.Display.setCursor(5, 95);
    M5.Display.setTextColor(WHITE);

    M5.Display.printf("A %5.2f %5.2f %5.2f\n", ax, ay, az);
    M5.Display.printf("G %5.1f %5.1f %5.1f\n", gx, gy, gz);
}

// ============================================================================
// BLE connection callbacks
// ============================================================================

class ServerCallbacks : public BLEServerCallbacks
{
    void onConnect(BLEServer* server) override
    {
        bleConnected = true;
        drawStaticDisplay();

        Serial.println();
        Serial.println("BLE CLIENT CONNECTED");
    }

    void onDisconnect(BLEServer* server) override
    {
        bleConnected = false;
        drawStaticDisplay();

        Serial.println();
        Serial.println("BLE CLIENT DISCONNECTED");

        delay(100);
        server->startAdvertising();

        Serial.println("BLE advertising restarted");
    }
};


// ============================================================================
// Setup
// ============================================================================

void setup()
{
    Serial.begin(115200);
    delay(500);

    Serial.println();
    Serial.println("==============================");
    Serial.println("M5StickS3 BLE IMU");
    Serial.printf("DEVICE_NUM: %s\n", DEVICE_NUM);
    Serial.println("==============================");

    // ------------------------------------------------------------------------
    // Initialise M5StickS3
    // ------------------------------------------------------------------------

    auto cfg = M5.config();
    M5.begin(cfg);

    M5.Display.setRotation(1);
    M5.Display.setBrightness(DISPLAY_BRIGHTNESS);

    drawStaticDisplay();

    // ------------------------------------------------------------------------
    // Initialise IMU
    // ------------------------------------------------------------------------

    if (!M5.Imu.isEnabled())
    {
        Serial.println("ERROR: IMU not available");

        M5.Display.setTextColor(RED);
        M5.Display.setCursor(5, 60);
        M5.Display.println("IMU ERROR");

        while (true)
        {
            M5.update();
            delay(100);
        }
    }

    Serial.println("IMU OK");

    // ------------------------------------------------------------------------
    // Initialise BLE
    // ------------------------------------------------------------------------

    Serial.println("Starting BLE...");

    BLEDevice::init(DEVICE_NAME);

    bleServer = BLEDevice::createServer();
    bleServer->setCallbacks(new ServerCallbacks());

    BLEService* service = bleServer->createService(SERVICE_UUID);

    imuCharacteristic = service->createCharacteristic(
        CHARACTERISTIC_UUID,
        BLECharacteristic::PROPERTY_READ |
        BLECharacteristic::PROPERTY_NOTIFY
    );

    imuCharacteristic->addDescriptor(new BLE2902());

    service->start();

    BLEAdvertising* advertising = BLEDevice::getAdvertising();

    advertising->addServiceUUID(SERVICE_UUID);
    advertising->setScanResponse(true);
    advertising->setMinPreferred(0x06);
    advertising->setMinPreferred(0x12);

    BLEDevice::startAdvertising();

    Serial.println("BLE ADVERTISING");
    Serial.printf("Device: %s\n", DEVICE_NAME);
    Serial.printf("Device number: %s\n", DEVICE_NUM);
    Serial.println("Waiting for connection...");

    drawStaticDisplay();
}

// ============================================================================
// Main loop
// ============================================================================


void loop()
{
    M5.update();

    // ------------------------------------------------------------------------
    // Side button: toggle display
    // ------------------------------------------------------------------------

    if (M5.BtnB.wasPressed())
    {
        displayOn = !displayOn;

        if (displayOn)
        {
            M5.Display.setBrightness(DISPLAY_BRIGHTNESS);
            drawStaticDisplay();

            Serial.println("Display ON");
        }
        else
        {
            M5.Display.setBrightness(0);

            Serial.println("Display OFF");
        }
    }

    // ------------------------------------------------------------------------
    // Read IMU
    // ------------------------------------------------------------------------

    if (M5.Imu.update())
    {
        auto imu = M5.Imu.getImuData();

        float ax = imu.accel.x;
        float ay = imu.accel.y;
        float az = imu.accel.z;

        float gx = imu.gyro.x;
        float gy = imu.gyro.y;
        float gz = imu.gyro.z;

        // --------------------------------------------------------------------
        // Calculate elapsed time
        // --------------------------------------------------------------------

        uint32_t now = micros();

        float dt = 0.0f;

        if (lastFilterTime != 0)
        {
            dt = (now - lastFilterTime) / 1000000.0f;
        }

        lastFilterTime = now;

        // Ignore unusually large time intervals
        if (dt > 0.0f && dt < 0.1f)
        {
            madgwickUpdate(
                gx, gy, gz,
                ax, ay, az,
                dt
            );
        }

        // --------------------------------------------------------------------
        // Update display
        // --------------------------------------------------------------------
/*
        if (displayOn)
        {
            static uint32_t lastDisplayUpdate = 0;

            if (millis() - lastDisplayUpdate > 100)
            {
                lastDisplayUpdate = millis();

                M5.Display.fillRect(
                    0, 40,
                    M5.Display.width(), 100,
                    BLACK
                );

                M5.Display.setCursor(5, 42);
                M5.Display.setTextColor(
                    bleConnected ? GREEN : YELLOW
                );

                M5.Display.println(
                    bleConnected ? "CONNECTED" : "ADVERTISING"
                );

                M5.Display.setTextColor(WHITE);

                //M5.Display.setCursor(5, 65);
                //M5.Display.printf("R: %6.1f\n", roll);

                //M5.Display.setCursor(5, 85);
                //M5.Display.printf("P: %6.1f\n", pitch);

                //M5.Display.setCursor(5, 105);
                //M5.Display.printf("Y: %6.1f\n", yaw);
            }
        }
*/
        // --------------------------------------------------------------------
        // Send IMU and orientation data over BLE
        // --------------------------------------------------------------------

        if (bleConnected)
        {
            IMUPacket packet;

            packet.timestamp = millis();

            // Accelerometer: 0.001 g resolution
            packet.accelX = (int16_t)(ax * 1000.0f);
            packet.accelY = (int16_t)(ay * 1000.0f);
            packet.accelZ = (int16_t)(az * 1000.0f);

            // Gyroscope: 0.1 degrees/sec resolution
            packet.gyroX = (int16_t)(gx * 10.0f);
            packet.gyroY = (int16_t)(gy * 10.0f);
            packet.gyroZ = (int16_t)(gz * 10.0f);

            packet.buttonA = M5.BtnA.isPressed() ? 1 : 0;

            // Orientation: 0.01 degree resolution
            packet.roll  = (int16_t)(roll  * 100.0f);
            packet.pitch = (int16_t)(pitch * 100.0f);
            packet.yaw   = (int16_t)(yaw   * 100.0f);

            imuCharacteristic->setValue(
                (uint8_t*)&packet,
                sizeof(packet)
            );

            imuCharacteristic->notify();
        }

        // --------------------------------------------------------------------
        // Serial output for debugging
        // --------------------------------------------------------------------

      /*  static uint32_t lastSerialUpdate = 0;

        if (millis() - lastSerialUpdate > 200)
        {
            lastSerialUpdate = millis();

            Serial.printf(
                "Roll: %7.2f  Pitch: %7.2f  Yaw: %7.2f\n",
                roll, pitch, yaw
            );
        }
        */
    }

    delay(1);
}
