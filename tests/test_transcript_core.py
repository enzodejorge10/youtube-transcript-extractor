import unittest
from types import SimpleNamespace
from unittest.mock import patch

import transcript_core
from transcript_core import TranscriptError


VIDEO_ID = "dQw4w9WgXcQ"


class TranscriptCoreTests(unittest.TestCase):
    def test_extracts_supported_youtube_url_forms(self):
        urls = (
            f"https://www.youtube.com/watch?v={VIDEO_ID}&list=PL123",
            f"https://youtu.be/{VIDEO_ID}?t=35",
            f"https://m.youtube.com/shorts/{VIDEO_ID}",
            f"https://youtube.com/embed/{VIDEO_ID}",
            f"https://youtube.com/live/{VIDEO_ID}",
            f"https://www.youtube-nocookie.com/embed/{VIDEO_ID}",
        )
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(transcript_core.get_video_id(url), VIDEO_ID)

    def test_rejects_non_youtube_and_malformed_urls(self):
        invalid = (
            "https://youtube.com.evil.example/watch?v=" + VIDEO_ID,
            "https://www.youtube.com@evil.example/watch?v=" + VIDEO_ID,
            "https://example.com/watch?v=" + VIDEO_ID,
            "file:///youtube.com/watch?v=" + VIDEO_ID,
            "https://youtu.be/short",
            "https://youtu.be/ábcdefghijk",
            "not a URL",
            None,
        )
        for value in invalid:
            with self.subTest(value=value):
                self.assertIsNone(transcript_core.get_video_id(value))

    def test_prefers_spanish_and_falls_back_to_first_track(self):
        languages = [
            {"code": "en", "name": "English", "generated": False},
            {"code": "es-ES", "name": "Spanish", "generated": True},
        ]
        self.assertEqual(transcript_core.preferred_language(languages), "es-ES")
        self.assertEqual(transcript_core.preferred_language(languages[:1]), "en")
        with self.assertRaises(TranscriptError):
            transcript_core.preferred_language([])

    def test_lists_track_metadata_without_network(self):
        tracks = [SimpleNamespace(language_code="es", language="Spanish", is_generated=True)]
        with patch.object(transcript_core, "YouTubeTranscriptApi") as api_type:
            api_type.return_value.list.return_value = iter(tracks)
            result = transcript_core.list_languages(VIDEO_ID)
        self.assertEqual(result, [{"code": "es", "name": "Spanish", "generated": True}])

    def test_joins_transcript_segments_without_network(self):
        segments = [SimpleNamespace(text="Hola"), SimpleNamespace(text="mundo")]
        with patch.object(transcript_core, "YouTubeTranscriptApi") as api_type:
            api_type.return_value.fetch.return_value = segments
            result = transcript_core.fetch_transcript(VIDEO_ID, "es")
        self.assertEqual(result, "Hola\nmundo")
        api_type.return_value.fetch.assert_called_once_with(VIDEO_ID, languages=["es"])

    def test_network_errors_are_presented_as_transcript_errors(self):
        with patch.object(transcript_core, "YouTubeTranscriptApi") as api_type:
            api_type.return_value.list.side_effect = OSError("offline")
            with self.assertRaises(TranscriptError) as raised:
                transcript_core.list_languages(VIDEO_ID)
        self.assertIn("conexión", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
