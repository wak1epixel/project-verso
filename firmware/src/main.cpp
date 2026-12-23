#include <Arduino.h>
#include <TFT_eSPI.h>

const unsigned long BAUD = 921600;
const int SCREEN_W = 240;
const int SCREEN_H = 320;
const int STRIP_ROWS = 16;

TFT_eSPI tft;

alignas(4) uint16_t strip[SCREEN_W * STRIP_ROWS];

bool waitingMessageShown = true;

int twoBytes(uint8_t high, uint8_t low) { return high * 256 + low; }

void clearInput() {
  while (Serial.available() > 0) {
    Serial.read();
  }
}

bool receiveStrips(int x, int y, int w, int h) {
  for (int top = 0; top < h; top += STRIP_ROWS) {
    int rows = STRIP_ROWS;
    if ((h - top) < STRIP_ROWS) {
      rows = h - top;
    }
    int bytes = w * rows * 2;

    int got = Serial.readBytes((uint8_t *)strip, bytes);
    if (got < bytes) {
      return false;
    }
    tft.pushImage(x, y + top, w, rows, strip);
    Serial.write('K');
  }
  return true;
}

void setup() {
  Serial.setRxBufferSize(8192);
  Serial.begin(BAUD);
  Serial.setTimeout(1000);

  tft.init();
  tft.setRotation(0);
  tft.setSwapBytes(false);

  tft.fillScreen(TFT_BLACK);
  tft.setTextColor(TFT_DARKGREY, TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.drawString("waiting for the computer", SCREEN_W / 2, SCREEN_H / 2, 2);

  Serial.println("READY");
}

void loop() {
  if (Serial.available() == 0) {
    return;
  }

  uint8_t header[10];
  if (Serial.readBytes(header, 10) < 10) {
    Serial.println("ERR header too short");
    return;
  }
  if (header[0] != 'V' || header[1] != 'S') {
    Serial.println("ERR not a header");
    clearInput();
    return;
  }

  int x = twoBytes(header[2], header[3]);
  int y = twoBytes(header[4], header[5]);
  int w = twoBytes(header[6], header[7]);
  int h = twoBytes(header[8], header[9]);

  if (w == 0 || h == 0 || x + w > SCREEN_W || y + h > SCREEN_H) {
    Serial.printf("ERR image %d x %d at (%d, %d) is off the screen\n", w, h, x,
                  y);
    clearInput();
    return;
  }

  if (waitingMessageShown) {
    tft.fillScreen(TFT_BLACK);
    waitingMessageShown = false;
  }

  if (!receiveStrips(x, y, w, h)) {
    Serial.println("ERR pixels stopped arriving");
    clearInput();
  }
}
