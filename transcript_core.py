import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)


class TranscriptError(Exception):
    pass


def get_video_id(value):
    try:
        parsed = urlparse(value.strip())
        host = (parsed.hostname or "").lower()
        if host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
            video_id = parse_qs(parsed.query).get("v", [None])[0]
            if not video_id:
                match = re.match(r"^/(?:shorts|embed|live)/([\w-]{11})", parsed.path)
                video_id = match.group(1) if match else None
        elif host in {"youtu.be", "www.youtu.be"}:
            video_id = parsed.path.strip("/").split("/")[0]
        else:
            return None
        return video_id if video_id and re.fullmatch(r"[\w-]{11}", video_id) else None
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
