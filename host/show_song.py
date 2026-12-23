from colors import make_background, make_bar_background, pick_color, soften
from cover import get_cover, make_rounded_mask
from fonts import ARTIST_SIZES, TITLE_SIZES
from PIL import Image, ImageDraw
from screen import send_picture
from song import get_metadata
from text import make_text_picture

COVER_X = 54
COVER_Y = 14
COVER_SIZE = 132
CORNER_RADIUS = 8

TITLE_X = 10
TITLE_Y = 146
TITLE_WIDTH = 220
TITLE_HEIGHT = 32
TITLE_COLOR = "#FFFFFF"

ARTIST_X = 10
ARTIST_Y = 178
ARTIST_WIDTH = 220
ARTIST_HEIGHT = 20

BAR_X = 54
BAR_Y = 202
BAR_WIDTH = 132
BAR_HEIGHT = 3


def get_cover_or_black():
    try:
        return get_cover(get_metadata("mpris:artUrl"), COVER_SIZE)
    except (OSError, ValueError) as error:
        print("Could not get the cover:", error)
        return Image.new("RGB", (COVER_SIZE, COVER_SIZE), "black")


def make_bar(filled, color):
    bar = Image.new("RGB", (BAR_WIDTH, BAR_HEIGHT), make_bar_background(color))
    if filled > 0:
        draw = ImageDraw.Draw(bar)
        draw.rectangle((0, 0, filled - 1, BAR_HEIGHT - 1), fill=color)
    return bar


def show_bar(esp, filled, color):
    send_picture(esp, make_bar(filled, color), BAR_X, BAR_Y)


def show_song(esp):
    cover = get_cover_or_black()
    color = pick_color(cover)
    background = make_background(color)
    title = make_text_picture(
        get_metadata("title"), TITLE_WIDTH, TITLE_HEIGHT, TITLE_SIZES, TITLE_COLOR, background
    )
    artist = make_text_picture(
        get_metadata("artist"), ARTIST_WIDTH, ARTIST_HEIGHT, ARTIST_SIZES, soften(color), background
    )

    screen = Image.new("RGB", (240, 320), background)
    screen.paste(cover, (COVER_X, COVER_Y), make_rounded_mask(COVER_SIZE, CORNER_RADIUS))
    screen.paste(title, (TITLE_X, TITLE_Y))
    screen.paste(artist, (ARTIST_X, ARTIST_Y))
    screen.paste(make_bar(0, color), (BAR_X, BAR_Y))
    send_picture(esp, screen, 0, 0)
    return color
