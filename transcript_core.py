"""Shared, validated YouTube transcript operations for Transcripta."""
import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)


VIDEO_ID_RE = re.compile(r"[A-Za-z0-9_-]{11}\Z", re.ASCII)
YOUTUBE_HOSTS = {
    "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com",
    "youtu.be", "www.youtu.be", "youtube-nocookie.com", "www.youtube-nocookie.com",
}


class TranscriptError(Exception):
    """A user-actionable transcript lookup error."""


def get_video_id(value):
    """Return an 11-character video ID only for a recognized YouTube URL."""
    if not isinstance(value, str):
        return None
    try:
        parsed = urlparse(value.strip())
        host = (parsed.hostname or "").lower().rstrip(".")
        if parsed.scheme.lower() not in {"http", "https"} or host not in YOUTUBE_HOSTS:
            return None
        if parsed.username is not None or parsed.password is not None:
            return None

        video_id = None
        if host in {"youtu.be", "www.youtu.be"}:
            segments = parsed.path.strip("/").split("/")
            video_id = segments[0] if segments else None
        elif host in {"youtube-nocookie.com", "www.youtube-nocookie.com"}:
            match = re.fullmatch(r"/embed/([A-Za-z0-9_-]{11})/?", parsed.path, re.ASCII)
            video_id = match.group(1) if match else None
        elif parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [None])[0]
        else:
            match = re.fullmatch(r"/(?:shorts|embed|live)/([A-Za-z0-9_-]{11})/?", parsed.path, re.ASCII)
            video_id = match.group(1) if match else None
        return video_id if video_id and VIDEO_ID_RE.fullmatch(video_id) else None
    except (ValueError, AttributeError):
        return None


def list_languages(video_id):
    try:
        tracks = list(YouTubeTranscriptApi().list(video_id))
    except (TranscriptsDisabled, NoTranscriptFound):
        raise TranscriptError("Este vídeo no tiene subtítulos disponibles.")
    except VideoUnavailable:
        raise TranscriptError("No se puede acceder al vídeo. Comprueba que sea público y que el enlace sea correcto.")
    except CouldNotRetrieveTranscript:
        raise TranscriptError("YouTube no permitió obtener los subtítulos. Inténtalo más tarde.")
    except Exception as exc:
        raise TranscriptError("No se pudo acceder a YouTube. Comprueba tu conexión e inténtalo de nuevo.") from exc

    if not tracks:
        raise TranscriptError("Este vídeo no tiene subtítulos disponibles.")
    return [
        {"code": track.language_code, "name": track.language, "generated": track.is_generated}
        for track in tracks
    ]


def preferred_language(languages):
    if not languages:
        raise TranscriptError("Este vídeo no tiene subtítulos disponibles.")
    return next(
        (item["code"] for item in languages if item["code"] == "es" or item["code"].startswith("es-")),
        languages[0]["code"],
    )


def fetch_transcript(video_id, language):
    try:
        transcript = YouTubeTranscriptApi().fetch(video_id, languages=[language])
        return "\n".join(item.text for item in transcript)
    except (TranscriptsDisabled, NoTranscriptFound):
        raise TranscriptError("No hay subtítulos disponibles para ese idioma.")
    except VideoUnavailable:
        raise TranscriptError("No se puede acceder al vídeo. Comprueba que sea público y que el enlace sea correcto.")
    except CouldNotRetrieveTranscript:
        raise TranscriptError("YouTube no permitió obtener los subtítulos. Inténtalo más tarde.")
    except Exception as exc:
        raise TranscriptError("No se pudo obtener la transcripción. Comprueba tu conexión e inténtalo de nuevo.") from exc
