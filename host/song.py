import subprocess


def get_metadata(key):
    metadata = subprocess.run(
        ["playerctl", "-p", "spotify", "metadata", key], capture_output=True, text=True
    )
    data = metadata.stdout.strip()
    return data


def get_length():
    length = get_metadata("mpris:length")
    if length == "":
        return 0
    return int(length) / 1_000_000


def get_state():
    parts = "{{status}}|{{mpris:trackid}}|{{position}}"
    result = subprocess.run(
        ["playerctl", "-p", "spotify", "metadata", "--format", parts],
        capture_output=True,
        text=True,
    )
    if result.stdout == "":
        return "", "", 0
    status, song, position = result.stdout.strip().split("|")
    if position == "":
        position = 0
    return status, song, int(position) / 1_000_000


if __name__ == "__main__":
    print("Title:", get_metadata("title"))
    print("Artist:", get_metadata("artist"))
    print("Cover URL:", get_metadata("mpris:artUrl"))
