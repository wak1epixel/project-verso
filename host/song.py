import sys

if sys.platform == "win32":
    from song_windows import get_cover_bytes, get_length, get_metadata, get_state
else:
    from song_linux import get_cover_bytes, get_length, get_metadata, get_state


if __name__ == "__main__":
    print("Title:", get_metadata("title"))
    print("Artist:", get_metadata("artist"))
    print("Album:", get_metadata("album"))
    print("Length:", get_length())
    print("Cover size in bytes:", len(get_cover_bytes()))
    print("State:", get_state())
