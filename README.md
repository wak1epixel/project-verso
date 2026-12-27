# Verso

small display board program for spotify

![preview](images/carino.jpeg)

- colors depend on album cover
- follows song changes, pausing and skipping
- supports different languages, because the display is drawn in python, but still needs the fonts
- If there's no lyrics (in LRCLIB), then it just shows Mewo from OMORI (she's sleeping)
- now works on both linux (playerctl) and windowss (winrt)
- doesn't need a spotify login or API key

## diagrams

![Diagram](diagrams/howitworks.png)

![Diagram](diagrams/simulation.png)


## materials

- ESP32 development board (30 pins)
- 2.8" ILI9341 display, 240 x 320, SPI
- Breadboard and flat jumper wires
- USB cable

## Wiring

| Display | ESP32 |
|---|---|
| VCC | 3V3 |
| GND | GND |
| CS | D23 |
| RESET | D22 |
| DC | D21 |
| SDI (MOSI) | D19 |
| SCK | D18 |
| LED | 3V3 |

The other display pins are not used.

## setup

Needs Spotify. I initially built it on Arch, where these are the packages:

```
sudo pacman -S playerctl python-pillow python-pyserial platformio-core platformio-core-udev ttc-iosevka
```

On windows:

```
python -m pip install pillow pyserial platformio winrt-Windows.Media.Control winrt-Windows.Storage.Streams
```
- it uses `SGr-Iosevka-Regular.ttc` from [Iosevka](https://github.com/be5invis/Iosevka/releases), so install that font first

- if the board is not on `/dev/ttyACM0` (which is `COM3` on Windows), change `PORT` in `host/screen.py` (and `ttyACM0` in the service file below)

**1. Upload the firmware** (only once)

```
pio run -d firmware -t upload
```

**2. Run it**, then play something on Spotify

```
python3 host/verso.py
```

`Ctrl+C` stops it.

**3. to make it start by itself** (optional, and uses a lil more cpu)

Save this as `~/.config/systemd/user/verso.service`. Change the `ExecStart` path to where you put this folder (`%h` means your home folder):

```ini
[Unit]
Description=Verso lyrics display
After=dev-ttyACM0.device default.target
BindsTo=dev-ttyACM0.device

[Service]
ExecStart=/usr/bin/python3 %h/verso/host/verso.py
StandardOutput=null
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target dev-ttyACM0.device
```

Then turn it on:

```
systemctl --user daemon-reload
systemctl --user enable --now verso
```

Now it starts when you log in or plug in the board. Before uploading firmware again, stop it with `systemctl --user stop verso`.

On windows, u can make a shortcut that runs `pythonw.exe` with the path to `host/verso.py` and put it in the `shell:startup` folder.

## folders

- `firmware/`: the ESP32 program (PlatformIO, C++)
- `host/`: the Python program that runs on the computer

## diff language

![preview](images/lamp.jpeg)

## no lyrics in LRCLIB
![preview](images/verso.jpeg)

## sources

- lyrics database: [LRCLIB](https://lrclib.net)
- display library: [TFT_eSPI](https://github.com/Bodmer/TFT_eSPI)
