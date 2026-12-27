from datetime import datetime, timezone

from winrt.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionManager as SessionManager,
)
from winrt.windows.media.control import (
    GlobalSystemMediaTransportControlsSessionPlaybackStatus as PlaybackStatus,
)
from winrt.windows.storage.streams import Buffer, InputStreamOptions

manager = SessionManager.request_async().get()


def find_spotify():
    for session in manager.get_sessions():
        if "spotify" in session.source_app_user_model_id.lower():
            return session
    return None


def get_metadata(key):
    spotify = find_spotify()
    if spotify is None:
        return ""
    details = spotify.try_get_media_properties_async().get()
    if key == "title":
        return details.title
    if key == "artist":
        return details.artist
    if key == "album":
        return details.album_title
    return ""


def get_length():
    spotify = find_spotify()
    if spotify is None:
        return 0
    return spotify.get_timeline_properties().end_time.total_seconds()


def estimate_position(status, position, last_updated):
    if status == "Playing":
      #last_updated and time_now are both dates, position is the number increment
      # increment = time_now - last_updated?
      time_now = datetime.now(timezone.utc)
      increment = (time_now - last_updated).total_seconds()
      position += increment
    return position


def get_state():
    spotify = find_spotify()
    if spotify is None:
        return "", "", 0
    details = spotify.try_get_media_properties_async().get()
    if details.title == "":
        return "", "", 0
    song = details.title + " - " + details.artist + " - " + details.album_title

    status = "Paused"
    if spotify.get_playback_info().playback_status == PlaybackStatus.PLAYING:
        status = "Playing"

    timeline = spotify.get_timeline_properties()
    position = estimate_position(
        status, timeline.position.total_seconds(), timeline.last_updated_time
    )
    return status, song, position


def get_cover_bytes():
    spotify = find_spotify()
    if spotify is None:
        raise ValueError("Spotify is not open")
    details = spotify.try_get_media_properties_async().get()
    if details.thumbnail is None:
        raise ValueError("this song has no cover")
    stream = details.thumbnail.open_read_async().get()
    buffer = Buffer(stream.size)
    stream.read_async(buffer, stream.size, InputStreamOptions.READ_AHEAD).get()
    return bytes(buffer)
