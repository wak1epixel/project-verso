from functools import lru_cache

from fonts import FONT_FILES, LYRIC_LAYOUTS, MAIN_FILE
from PIL import Image, ImageDraw, ImageFont

NEVER_FIRST_IN_ROW = "、。，．・！？）」』】〉》ー〜～…々ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ"


@lru_cache
def load_font(file, size):
    return ImageFont.truetype(file, size)


@lru_cache
def draw_letter(file, letter):
    font = ImageFont.truetype(file, 20, layout_engine=ImageFont.Layout.BASIC)
    picture = Image.new("L", (60, 60), 0)
    ImageDraw.Draw(picture).text((15, 15), letter, font=font, fill=255)
    return picture.tobytes()


def has_letter(file, letter):
    missing_letter_box = draw_letter(file, "\uffff")
    return draw_letter(file, letter) != missing_letter_box


@lru_cache(maxsize=None)
def find_font_file(letter):
    for file in FONT_FILES:
        if has_letter(file, letter):
            return file
    return MAIN_FILE


def split_by_font(text):
    pieces = []
    for letter in text:
        file = find_font_file(letter)
        if pieces and (letter == " " or file == pieces[-1][1]):
            pieces[-1][0] += letter
        else:
            pieces.append([letter, file])
    return pieces


def get_text_width(text, size):
    width = 0
    for piece, file in split_by_font(text):
        width += load_font(file, size).getlength(piece)
    return width


def draw_rows(rows, width, height, size, row_height, color, background):
    picture = Image.new("RGB", (width, height), background)
    draw = ImageDraw.Draw(picture)

    above_line, below_line = load_font(MAIN_FILE, size).getmetrics()
    top = (height - len(rows) * row_height) // 2
    baseline = top + (row_height - above_line - below_line) // 2 + above_line
    for row in rows:
        x = (width - int(get_text_width(row, size))) // 2
        for piece, file in split_by_font(row):
            font = load_font(file, size)
            draw.text((x, baseline), piece, font=font, fill=color, anchor="ls")
            x += font.getlength(piece)
        baseline += row_height
    return picture


def fit_text(text, width, sizes):
    for size in sizes:
        if get_text_width(text, size) <= width:
            return text, size

    while get_text_width(text + "…", size) > width:
        text = text[:-1]
    return text.rstrip() + "…", size


def make_text_picture(text, width, height, sizes, color, background):
    text, size = fit_text(text, width, sizes)
    return draw_rows([text], width, height, size, height, color, background)


def cut_word(word, width, size):
    parts = []
    part = ""
    for letter in word:
        if part and get_text_width(part + letter, size) > width:
            if letter in NEVER_FIRST_IN_ROW and len(part) > 1:
                parts.append(part[:-1])
                part = part[-1]
            else:
                parts.append(part)
                part = ""
        part += letter
    parts.append(part)
    return parts


def cut_word_evenly(word, width, size):
    parts = cut_word(word, width, size)
    while width > size * 2:
        width -= size
        narrower_parts = cut_word(word, width, size)
        if len(narrower_parts) > len(parts):
            break
        parts = narrower_parts
    return parts


def wrap_text(text, width, size):
    rows = []
    row = ""
    for word in text.split():
        if row and get_text_width(row + " " + word, size) <= width:
            row = row + " " + word
            continue
        if row:
            rows.append(row)
        parts = cut_word_evenly(word, width, size) if get_text_width(word, size) > width else [word]
        rows.extend(parts[:-1])
        row = parts[-1]
    if row:
        rows.append(row)
    return rows


def make_lyric_picture(text, width, height, color, background):
    for size, text_width, row_height in LYRIC_LAYOUTS:
        rows = wrap_text(text, text_width, size)
        if len(rows) * row_height <= height:
            break

    rows_that_fit = height // row_height
    if len(rows) > rows_that_fit:
        rows = rows[:rows_that_fit]
        rows[-1] = rows[-1][:-1] + "…"
    return draw_rows(rows, width, height, size, row_height, color, background)
