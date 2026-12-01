# Transcripta — terminal, Windows y Android

Extractor de subtítulos de YouTube con tres presentaciones: comando de terminal para Linux, app de escritorio para Windows y app nativa para Android. Usa `youtube-transcript-api`, sin Flask, servidor propio, inteligencia artificial ni bases de datos. Todos los modos necesitan Internet para consultar YouTube.

## APK

El APK de depuración firmado para instalar está en `Transcripta.apk` después de compilar, o en `app/build/outputs/apk/debug/app-debug.apk`.

En Android, abre el APK y confirma la instalación. Si el sistema lo solicita, permite instalar aplicaciones desde esa fuente. El APK de depuración sirve para instalar y probar la app; la publicación en Google Play requiere una firma de lanzamiento propia.

## Terminal en Linux/Ubuntu

```bash
./Transcripta.sh
```

Pega el enlace cuando lo solicite. Si no existen subtítulos en español, muestra los idiomas disponibles y permite elegir uno. También acepta la URL como argumento: `./Transcripta.sh 'https://youtu.be/VIDEO_ID'`. La primera ejecución instala la dependencia en `.cli-venv`; necesita Python y `venv` (`sudo apt install python3 python3-venv`). No abre una interfaz gráfica.

## Ejecutable Windows

El archivo `Transcripta.exe` es la versión de escritorio. Incluye Python y las dependencias, así que no requiere instalar Python en Windows. Para volver a compilarlo desde Ubuntu se incluye `build_windows_exe.sh`; requiere Wine, curl y conexión a Internet.

## Compilar

En Ubuntu, con Java 17 y Android SDK instalados:

```bash
./gradlew assembleDebug
```

La primera compilación descarga Gradle, Android Gradle Plugin, Chaquopy y los paquetes Python requeridos. El proyecto configura el SDK Android instalado en la máquina; si Gradle no lo detecta automáticamente, define `ANDROID_HOME` o `local.properties` con la ruta del SDK.

## Funciones

- Acepta enlaces normales, `youtu.be`, Shorts, embeds y emisiones live.
- Prioriza los subtítulos en español y permite elegir otro idioma.
- Muestra errores para vídeos inaccesibles o sin subtítulos.
- Copia la transcripción y la guarda como archivo TXT.
- Interfaz oscura adaptable, con crédito a Enzo de Jorge.
