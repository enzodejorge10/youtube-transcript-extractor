import sys

from transcript_core import TranscriptError, fetch_transcript, get_video_id, list_languages, preferred_language


def main():
    url = sys.argv[1].strip() if len(sys.argv) > 1 else input("Pega la URL de YouTube: ").strip()
    video_id = get_video_id(url)
    if not video_id:
        print("Error: introduce una URL válida de YouTube.", file=sys.stderr)
        return 2

    try:
        languages = list_languages(video_id)
        selected = preferred_language(languages)
        spanish_available = any(item["code"].startswith("es") for item in languages)

        if not spanish_available:
            print("No hay subtítulos en español. Idiomas disponibles:")
            for index, item in enumerate(languages, 1):
                generated = " (automáticos)" if item["generated"] else ""
                print(f"  {index}. {item['name']}{generated} [{item['code']}]")
            choice = input(f"Elige un idioma (1-{len(languages)}) o Enter para el primero: ").strip()
            if choice:
                try:
                    selected = languages[int(choice) - 1]["code"]
                except (ValueError, IndexError):
                    print("Selección no válida.", file=sys.stderr)
                    return 2

        print("\nObteniendo transcripción…\n", file=sys.stderr)
        print(fetch_transcript(video_id, selected))
        return 0
    except TranscriptError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
