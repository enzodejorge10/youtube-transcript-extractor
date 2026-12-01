import json

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    CouldNotRetrieveTranscript,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)

api = YouTubeTranscriptApi()


def extract(video_id, requested_language=""):
    try:
        tracks = list(api.list(video_id))
        if not tracks:
            return _error("Este vídeo no tiene subtítulos disponibles.")

        codes = [track.language_code for track in tracks]
        if requested_language in codes:
            selected = requested_language
        else:
            selected = next(
                (code for code in codes if code == "es" or code.startswith("es-")),
                codes[0],
            )

        transcript = api.fetch(video_id, languages=[selected])
        text = "\n".join(item.text for item in transcript)
        languages = [
            {
                "code": track.language_code,
                "name": track.language,
                "generated": track.is_generated,
            }
            for track in tracks
        ]
        return json.dumps(
            {"text": text, "languages": languages, "selected": selected},
            ensure_ascii=False,
        )
    except (TranscriptsDisabled, NoTranscriptFound):
        return _error("Este vídeo no tiene subtítulos disponibles.")
    except VideoUnavailable:
        return _error("No se puede acceder al vídeo. Comprueba que sea público y que el enlace sea correcto.")
    except CouldNotRetrieveTranscript:
        return _error("YouTube no permitió obtener los subtítulos. Inténtalo más tarde.")
    except Exception:
        return _error("No se pudo obtener la transcripción. Comprueba tu conexión e inténtalo de nuevo.")


def _error(message):
    return json.dumps({"error": message}, ensure_ascii=False)
