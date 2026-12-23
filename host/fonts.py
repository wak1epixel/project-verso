import os

HERE = os.path.dirname(os.path.abspath(__file__))

MAIN_FILE = "/usr/share/fonts/TTF/Iosevka-SemiBold.ttc"
OTHER_LANGUAGE_FILES = [
    HERE + "/font_files/SarasaUiJ-SemiBold.ttf",
    "/usr/share/fonts/noto/NotoSansThai-Bold.ttf",
    "/usr/share/fonts/noto/NotoSansArabic-Bold.ttf",
    "/usr/share/fonts/noto/NotoSansHebrew-Bold.ttf",
    "/usr/share/fonts/noto/NotoSansDevanagari-Bold.ttf",
]

FONT_FILES = [MAIN_FILE]
for file in OTHER_LANGUAGE_FILES:
    if os.path.exists(file):
        FONT_FILES.append(file)

TITLE_SIZES = [24, 22, 20, 18, 16, 14]
ARTIST_SIZES = [15, 14, 13, 12]
LYRIC_LAYOUTS = [(22, 220, 27), (22, 238, 25), (20, 238, 20), (16, 238, 17)]
