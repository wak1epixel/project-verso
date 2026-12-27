import io

from PIL import Image, ImageDraw
from song import get_cover_bytes


def get_cover(size):
    picture = Image.open(io.BytesIO(get_cover_bytes()))
    picture = picture.convert("RGB")
    return picture.resize((size, size))


def make_rounded_mask(size, radius):
    mask = Image.new("L", (size * 4, size * 4), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius * 4, fill=255)
    return mask.resize((size, size))
