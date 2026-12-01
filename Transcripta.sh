#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

PYTHON=""
for candidate in python3.14 python3.13 python3.12 python3.11 python3; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import venv' >/dev/null 2>&1; then
    PYTHON="$candidate"
    break
  fi
done

if [ -z "$PYTHON" ]; then
  echo "Se necesita Python 3.9 o posterior con venv. En Ubuntu: sudo apt install python3 python3-venv" >&2
  exit 1
fi

if [ ! -x .cli-venv/bin/python ]; then
  "$PYTHON" -m venv .cli-venv
fi
if ! .cli-venv/bin/python -c 'import youtube_transcript_api' >/dev/null 2>&1; then
  .cli-venv/bin/python -m pip install -q --upgrade pip
  .cli-venv/bin/python -m pip install -q 'youtube-transcript-api==1.2.5'
fi

exec .cli-venv/bin/python cli_transcripta.py "$@"
