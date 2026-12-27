import sys
import time

import serial
from PIL import ImageChops

PORT = "COM3" if sys.platform == "win32" else "/dev/ttyACM0"
BAUD = 921600
STRIP_ROWS = 16


def to_screen_bytes(picture):
    red, green, blue = picture.split()
    red_part = red.point(lambda value: value >> 3 << 3)
    green_high = green.point(lambda value: value >> 5)
    green_low = green.point(lambda value: (value >> 2 & 7) << 5)
    blue_part = blue.point(lambda value: value >> 3)

    data = bytearray(picture.width * picture.height * 2)
    data[0::2] = ImageChops.add(red_part, green_high).tobytes()
    data[1::2] = ImageChops.add(green_low, blue_part).tobytes()
    return bytes(data)


def connect():
    esp = serial.Serial(PORT, BAUD, timeout=2, exclusive=True)
    esp.dtr = False
    esp.rts = True
    time.sleep(0.1)
    esp.rts = False

    deadline = time.time() + 5
    while time.time() < deadline:
        if b"READY" in esp.readline():
            return esp
    sys.exit("No READY from the ESP32. Is the firmware uploaded?")


def send_picture(esp, picture, x, y):
    header = b"VS"
    for number in (x, y, picture.width, picture.height):
        header += number.to_bytes(2, "big")
    esp.write(header)

    data = to_screen_bytes(picture)
    strip_size = picture.width * STRIP_ROWS * 2
    for start in range(0, len(data), strip_size):
        esp.write(data[start : start + strip_size])
        reply = esp.read(1)
        if reply != b"K":
            sys.exit(f"Expected K, got: {reply + esp.readline()}")
