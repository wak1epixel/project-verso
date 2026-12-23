import json
import urllib.error
import urllib.parse
import urllib.request

from song import get_length, get_metadata

LRCLIB = "https://lrclib.net/api/"


def ask_lrclib(page, details):
    url = LRCLIB + page + "?" + urllib.parse.urlencode(details)
    request = urllib.request.Request(url, headers={"User-Agent": "lyrics-display"})
    try:
        response = urllib.request.urlopen(request, timeout=15)
    except urllib.error.HTTPError as error:
        if error.code in (400, 404):
            return None
        raise
    return json.load(response)


def fetch_lyrics_text(title, artist, album, length):
    song = ask_lrclib(
        "get",
        {
            "track_name": title,
            "artist_name": artist,
            "album_name": album,
            "duration": round(length),
        },
    )
    if song and song["syncedLyrics"]:
        return song["syncedLyrics"]

    results = ask_lrclib("search", {"track_name": title, "artist_name": artist})
    for song in results or []:
        if not song["syncedLyrics"] or not song["duration"]:
            continue
        if abs(song["duration"] - length) <= 3:
            return song["syncedLyrics"]
    return ""


def make_lyrics_list(text):
    lyrics = []
    for line in text.splitlines():
        if not line.startswith("[") or "]" not in line:
            continue
        time_text, words = line[1:].split("]", 1)
        minutes, seconds = time_text.split(":", 1)
        if not minutes.isdigit():
            continue
        start = int(minutes) * 60 + float(seconds)
        lyrics.append((start, words.strip()))
    return lyrics


def get_lyrics():
    text = fetch_lyrics_text(
        get_metadata("title"), get_metadata("artist"), get_metadata("album"), get_length()
    )
    return make_lyrics_list(text)


def find_current_line(lyrics, position):
    line = -1
    for i in range(len(lyrics)):
        if lyrics[i][0] <= position:
            line += 1
    return line


if __name__ == "__main__":
    example = [(12.5, "first line"), (17.2, "second line"), (21.0, "third line")]
    print("At  5 s:", find_current_line(example, 5), "(should be -1)")
    print("At 15 s:", find_current_line(example, 15), "(should be 0)")
    print("At 18 s:", find_current_line(example, 18), "(should be 1)")
    print("At 99 s:", find_current_line(example, 99), "(should be 2)")
