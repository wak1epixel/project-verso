import os
import time

from colors import make_background
from lyrics import find_current_line, get_lyrics
from PIL import Image, ImageChops
from screen import connect, send_picture
from show_song import BAR_WIDTH, show_bar, show_song
from song import get_length, get_metadata, get_state
from text import make_lyric_picture

LYRIC_X = 0
LYRIC_Y = 208
LYRIC_WIDTH = 240
LYRIC_HEIGHT = 112

SECONDS_EARLY = 0.6
UPDATES_PER_SECOND = 5
SECONDS_BETWEEN_CHECKS = 1
ALLOWED_DRIFT = 0.1
PAUSE_SECONDS = 30

ART_FOLDER = os.path.dirname(os.path.abspath(__file__)) + "/art/"


def get_words(lyrics, index):
    if 0 <= index < len(lyrics):
        return lyrics[index][1]
    return ""


def show_line(esp, words, color):
    picture = make_lyric_picture(words, LYRIC_WIDTH, LYRIC_HEIGHT, color, make_background(color))
    send_picture(esp, picture, LYRIC_X, LYRIC_Y)


def get_lyrics_or_empty():
    try:
        return get_lyrics()
    except (OSError, ValueError) as error:
        print("Could not get the lyrics:", error)
        return []


def load_art(name, width, height):
    if not os.path.exists(ART_FOLDER + name):
        return Image.new("RGB", (width, height), "black")
    return Image.open(ART_FOLDER + name).convert("RGB")


def show_idle(esp):
    send_picture(esp, load_art("idle.png", 240, 320), 0, 0)


def show_no_lyrics(esp, color):
    art = load_art("no_lyrics.png", LYRIC_WIDTH, LYRIC_HEIGHT)
    background = Image.new("RGB", art.size, make_background(color))
    send_picture(esp, ImageChops.lighter(art, background), LYRIC_X, LYRIC_Y)


def get_bar_fill(position, length):
    if length == 0:
        return 0
    return min(BAR_WIDTH, int(BAR_WIDTH * position / length))


def start_song(esp):
    print("\nNow playing:", get_metadata("title"), "-", get_metadata("artist"))
    color = show_song(esp)
    lyrics = get_lyrics_or_empty()
    if not lyrics:
        print("No timed lyrics for this song")
        show_no_lyrics(esp, color)
    return lyrics, color


def run(esp):
    on_screen = ""
    last_played = 0
    last_check = 0
    last_update = 0
    status = ""
    position = 0
    while True:
        now = time.time()
        if status == "Playing":
            position += now - last_update
        last_update = now

        if now - last_check >= SECONDS_BETWEEN_CHECKS:
            status, song, spotify_position = get_state()
            last_check = now
            if abs(spotify_position - position) > ALLOWED_DRIFT:
                position = spotify_position

        if status == "Playing":
            last_played = now
        paused_too_long = now - last_played > PAUSE_SECONDS

        if song == "" or paused_too_long:
            if on_screen != "idle":
                print("\nNothing is playing")
                show_idle(esp)
                on_screen = "idle"
        elif song != on_screen:
            lyrics, color = start_song(esp)
            length = get_length()
            on_screen = song
            line_shown = -1
            fill_shown = 0
        else:
            line = find_current_line(lyrics, position + SECONDS_EARLY)
            if line != line_shown:
                words = get_words(lyrics, line)
                show_line(esp, words, color)
                print(words)
                line_shown = line

            fill = get_bar_fill(position, length)
            if fill != fill_shown:
                show_bar(esp, fill, color)
                fill_shown = fill

        if status == "Playing":
            time.sleep(1 / UPDATES_PER_SECOND)
        else:
            time.sleep(SECONDS_BETWEEN_CHECKS)


if __name__ == "__main__":
    esp = connect()
    try:
        run(esp)
    except KeyboardInterrupt:
        print("Stopped")
    esp.close()
