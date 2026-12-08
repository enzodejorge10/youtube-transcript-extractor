# Transcripta

Transcripta obtiene subtítulos disponibles de vídeos de YouTube y permite guardarlos en texto. Incluye una utilidad de terminal para Linux, una aplicación de escritorio para Windows y una app para Android.

[![CI](https://github.com/enzodejorge10/youtube-transcript-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/enzodejorge10/youtube-transcript-extractor/actions/workflows/ci.yml)

La aplicación consulta subtítulos públicos mediante `youtube-transcript-api`; no descarga vídeos. Necesita conexión a Internet y que el vídeo tenga subtítulos habilitados. La disponibilidad puede cambiar según el vídeo, el idioma o las restricciones de YouTube.

## Descargas

- [APK para Android](https://github.com/enzodejorge10/youtube-transcript-extractor/raw/refs/heads/main/Transcripta.apk)
- [Ejecutable de Windows](https://github.com/enzodejorge10/youtube-transcript-extractor/raw/refs/heads/main/Transcripta.exe)
- Para el APK de depuración generado por CI, abre **Actions → Transcripta CI → Android debug build** y descarga `Transcripta-Android-debug`.

El APK de depuración sirve para instalar y probar la app. Para Google Play hace falta una compilación de lanzamiento firmada con una clave propia.

## Linux y terminal

Se necesita Python 3.9 o posterior, `venv` y conexión a Internet.

```bash
sudo apt install python3 python3-venv
./Transcripta.sh
```

También puedes pasar la URL directamente:

```bash
./Transcripta.sh 'https://youtu.be/VIDEO_ID'
```

La primera ejecución crea `.cli-venv` e instala la dependencia fijada en el proyecto. Si no hay subtítulos en español, muestra los idiomas disponibles y permite elegir otro.

## Windows

Descarga `Transcripta.exe` y ejecútalo; no hace falta instalar Python. Para volver a compilar el ejecutable desde Ubuntu, instala Wine y curl y ejecuta:

```bash
./build_windows_exe.sh
```

## Android

Instala Java 17 y Android SDK, acepta las licencias y ejecuta:

```bash
./gradlew --no-daemon assembleDebug
```

El APK queda en `app/build/outputs/apk/debug/app-debug.apk`. Si Gradle no encuentra el SDK, configura `ANDROID_HOME` o crea `local.properties` con la ruta local. Ese archivo está ignorado por Git.

## Uso

1. Pega una URL de YouTube normal, `youtu.be`, Shorts, embed o live.
2. Transcripta elige español cuando está disponible; puedes cambiar el idioma.
3. Copia el texto o guárdalo como TXT.

Los clientes usan la librería oficial comunitaria `youtube-transcript-api`. YouTube puede limitar o cambiar el acceso a subtítulos; un error temporal no significa que el vídeo haya desaparecido.

## Desarrollo y comprobaciones

Instala la dependencia de Python y ejecuta las pruebas offline:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

GitHub Actions ejecuta estas pruebas en Python 3.12 y 3.13 y compila el APK de Android en cada cambio a `main` o pull request. La automatización no publica una versión en una tienda.

Los resultados de Gradle, las cachés, los entornos virtuales y los archivos `.pyc` están excluidos de Git. Los ejecutables publicados en la raíz se conservan como descargas.

## Licencia

El código de este proyecto se distribuye bajo la licencia MIT. La librería de terceros y los términos de YouTube mantienen sus propias condiciones.
