#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v wine >/dev/null 2>&1 || ! command -v curl >/dev/null 2>&1; then
  echo "La compilación del EXE necesita Wine y curl instalados en Ubuntu." >&2
  exit 1
fi

TEMP_DIR="/tmp/transcripta-windows-build"
PREFIX="$TEMP_DIR/wine-prefix"
PYTHON_INSTALLER="$TEMP_DIR/python-installer.exe"
BUILD_DIR="$TEMP_DIR/project"
mkdir -p "$TEMP_DIR" "$BUILD_DIR"
cp windows_gui.py transcript_core.py "$BUILD_DIR/"

if [ ! -f "$PYTHON_INSTALLER" ]; then
  curl -fL "https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.exe" -o "$PYTHON_INSTALLER"
fi

export WINEPREFIX="$PREFIX"
export WINEARCH=win64
export WINEDEBUG=-all
wineboot --init
wine "$PYTHON_INSTALLER" /quiet InstallAllUsers=1 Include_pip=1 Include_tcltk=1 Include_test=0 Include_doc=0 Include_dev=0 Include_launcher=0 TargetDir='C:\Python313'
wine cmd /c 'C:\Python313\python.exe -m pip install --upgrade pip pyinstaller youtube-transcript-api==1.2.5'
wine cmd /c 'cd /d Z:\tmp\transcripta-windows-build\project && C:\Python313\python.exe -m PyInstaller --clean --noconfirm --onefile --windowed --name Transcripta --collect-all youtube_transcript_api --collect-data certifi windows_gui.py'
cp "$BUILD_DIR/dist/Transcripta.exe" Transcripta.exe
echo "Creado: $PWD/Transcripta.exe"
