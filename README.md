# UNDERTALE for Windows Phone

An unofficial **UNDERTALE port for Windows Phone 8.1 and Windows 10 Mobile**, based on the open-source [Butterscotch runner](https://github.com/ButterscotchRunner/Butterscotch).

[English](#english) | [Español](#español)


[![Get Undertale from Live Store](https://edge.live.net.co/images/store/2025_GetButton_SmallBlack.png)](https://store.live.net.co/game/482)

## English

### Overview

Play your own PC copy of UNDERTALE on a compatible Lumia using native touch controls and a Metro-style settings menu. The included desktop builder creates and signs an ARM APPX locally, without requiring Visual Studio, a GameMaker exporter or a Windows SDK.

**No UNDERTALE game files are included. You must supply your own purchased PC copy.**

### Features

- Landscape display with correct touch alignment.
- Multitouch buttons: slide between directions without lifting your finger.
- Adjustable control size, separate arrows or a connected D-pad, and a control-test screen.
- Metro-style settings with opening animations and saved preferences.
- English and Spanish app interface, independent of the game's language.
- Working audio and game saves in the tested portions of the game.
- Optional automatic borders for each area, using images supplied by the user.
- Offline APPX creation and signing, with reusable password-protected certificates.

### Requirements and compatibility

**Desktop builder:** Windows 10 or 11, x64. Extract the complete builder ZIP before running it. Python and SDK installations are not required to use the portable executable.

**Phone:** an ARM device running Windows Phone 8.1 or Windows 10 Mobile, configured to allow developer/sideloaded apps. The phone needs the ARM `Microsoft.VCLibs.120.00.Phone` dependency, version `12.0.30113.0` or compatible.

**Game:** a compatible PC `data.win` using GameMaker WAD/bytecode **16**, together with the installation's external `.ogg` files. The builder currently rejects other WAD versions; newer UNDERTALE editions and every modification have not been verified. The filename is `data.win`, not `data.wim`.

User-tested devices:

| Device | System | Reported result |
| --- | --- | --- |
| Nokia Lumia 720 | Windows Phone 8.1 GDR2 | Runs well; gameplay, touch controls, audio, settings and saving tested |
| Nokia Lumia 920 | Windows 10 Mobile 1709 | Runs, with occasional FPS drops |

Windows Phone 7.x and 8.0 are not supported. The entire game has not been tested, and compatibility with other devices may vary.

### Build your APPX

1. Download the builder ZIP from this repository's **Releases** section and extract it completely.
2. Run `UndertaleWPBuilder.exe` on your PC.
3. Select the `data.win` from your PC game installation. The OGG folder defaults to the same location; change it if necessary.
4. Optionally select a compatible border-image folder. Original console borders are not included.
5. Leave **Also sign for phone installation** enabled to generate a signed copy.
6. On first use, choose **Create new**, select a PFX location and enter a password of at least four characters twice. For later builds, select **Use existing** and reuse that PFX and password.
7. Click **Create APPX** and choose a new output filename.

The builder works locally and does not download, upload or patch your game files. Its precompiled runner avoids the need to compile the engine yourself. Rebuilding the runner from source still requires the legacy toolchain described in the source documentation.

### Install on your phone

| Output | Purpose |
| --- | --- |
| `*_SDK.appx` | Unsigned package for SDK USB deployment |
| `*_Signed.appx` | Signed package for a compatible phone-side installer |
| `*_Signed.cer` | Public signing certificate to install on the phone |

**From the phone:** copy the `.cer` and `_Signed.appx` to the phone, install the certificate first, then install the APPX using a compatible installer available on your device. This workflow has been confirmed by the tester on Windows Phone 8.1. Signing does not add an installer or remove unlock and dependency requirements.

**From the PC:** use Application Deployment / AppDeployCmd with the **unsigned** `_SDK.appx`. USB deployment still requires the Phone SDK tools. Use `/install` for a first installation and `/update` for updates to preserve the existing app's data.

Keep your `.pfx` and its password private and reuse them for updates. Only the public `.cer` is intended to be shared. The builder remembers the certificate path, not its password, and does not automatically trust the certificate on the PC.

The generated APPX is uncompressed. Allow enough free space for the APPX, the installed game and temporary installation files.

### Play in Spanish

**To play UNDERTALE in Spanish, apply a compatible Spanish translation patch to your PC copy before using the builder.** Then select the patched `data.win` and any accompanying files changed by that patch, including OGGs if applicable.

The port uses the language already present in those game files; it does not include or apply a translation patch. The patched copy must remain compatible with WAD/bytecode 16. Follow the patch author's instructions and obtain the patch from its original distributor.

To change only the port's menus, open **... → app language** and choose English or Spanish. This setting does not translate UNDERTALE's dialogue.

### Optional borders

The renderer supports area-specific borders, but original UNDERTALE console artwork is not distributed with this project. You can supply your own compatible images or images you have permission to use.

Use `160 × 480` PNGs named `ruins.png`, `snowdin.png`, `waterfall.png`, `hotland.png`, `castle.png` and `truelab.png`. The left 80 pixels form the left border and the right 80 form the right border. Missing areas remain black. Select the folder in the builder and enable area borders in the app's settings.

### Credits and license

- **Toby Fox, Temmie Chang and the UNDERTALE team:** original game, music and artwork.
- **MrPowerGamerBR and the Butterscotch contributors:** open-source runner on which this port is based.
- **Daniel:** Windows Phone project coordination, adaptation and testing on real devices.
- **OpenAI ChatGPT:** development assistance with the port, debugging, controls, settings and APPX builder.
- **SDL, ANGLE, miniaudio, stb, Selawik and the other dependency authors:** libraries and tools used by the project. See the included `CREDITS.md` and license notices for the full list.

The runner and port modifications are distributed under **GNU AGPL v3**. Third-party components retain their respective licenses. Keep the license notices and corresponding source available when redistributing the builder and runner.

This project's license does not grant redistribution rights to UNDERTALE, translation patches or original console artwork. Share the empty builder and its source, **not the APPX generated from your game files**.

This is an unofficial project and is not endorsed by Toby Fox, Microsoft, Nokia, YoYo Games or the upstream projects.

### Building from source

The source archive contains the runner fork, modified SDL sources and desktop builder code. Preserve its `Butterscotch/` and `tools/` directory layout.

#### Desktop APPX builder

Requirements: Windows 10/11 x64 and Python 3.13 with tkinter.

Run from the extracted source archive's root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Butterscotch/windowsphone81/builder/requirements.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm --onefile --console --name UndertaleWPBuilder Butterscotch/windowsphone81/builder/builder.py
```

The executable will be created at `dist/UndertaleWPBuilder.exe`.

Copy the complete `runtime` folder from the builder release into `dist`, beside the executable. It contains the precompiled ARM runner, manifest, icons and required audio filenames, without game files.

Rebuilding the desktop builder does not require a Windows SDK. APPX signing uses Windows APIs.

#### ARM game runner

Rebuilding the runner requires additional legacy development tools:

- Visual C++ 2013 / MSVC v120, including the x86-to-ARM compiler and ARM Store runtime libraries.
- Windows Phone 8.1 SDK headers, libraries and Windows metadata.
- Windows 8.1 SDK headers and ARM libraries.
- The supplied modified SDL 2.0.8 source tree.
- ANGLE.WindowsStore.win81 2.1.10, including its Phone ARM DLLs and import libraries.

Microsoft's compiler and SDKs are not included in the source archive.

Configure the toolchain paths near the beginning of `Butterscotch/windowsphone81/build.py` to match your installation or extracted tools. Place ANGLE's Phone ARM files under `tools/angle-win81/bin/Phone/ARM/`, as expected by `link.py`.

From the source archive's root, run:

```powershell
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/build.py engine
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/build.py sdl
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/link.py
```

The resulting executable is `build-wp81/ButterscotchWP.exe`. Replace `dist/runtime/template/ButterscotchWP.exe` with this file, then run the desktop builder to package your own game files.

Use the supplied SDL sources: they contain the Phone-specific audio and display fixes.

`package.py` is a private development staging helper with machine-specific paths. Use `builder/builder.py` or the rebuilt desktop executable for public packaging.

---

## Español

### Descripción

Juega tu propia copia de UNDERTALE para PC en un Lumia compatible, con controles táctiles nativos y un menú de configuración de estilo Metro. El builder de escritorio incluido crea y firma un APPX ARM localmente, sin necesitar Visual Studio, un exportador de GameMaker ni un SDK de Windows.

**No se incluyen archivos de UNDERTALE. Debes aportar tu propia copia comprada para PC.**

### Funciones

- Pantalla horizontal con las posiciones táctiles correctamente alineadas.
- Botones multitáctiles: desliza entre las direcciones sin levantar el dedo.
- Tamaño ajustable, flechas separadas o cruceta conectada y pantalla para probar los controles.
- Configuración de estilo Metro con animaciones de apertura y preferencias guardadas.
- Interfaz de la app en inglés y español, independiente del idioma del juego.
- Audio y guardado funcionales en las partes del juego probadas.
- Marcos automáticos opcionales para cada zona, usando imágenes aportadas por el usuario.
- Creación y firma de APPX sin conexión, con certificados reutilizables protegidos por contraseña.

### Requisitos y compatibilidad

**Builder de escritorio:** Windows 10 u 11, de 64 bits. Extrae el ZIP completo antes de ejecutarlo. El ejecutable portátil no necesita instalaciones de Python ni de los SDK.

**Teléfono:** dispositivo ARM con Windows Phone 8.1 o Windows 10 Mobile, configurado para permitir aplicaciones de desarrollador o instalación externa. Necesita la dependencia ARM `Microsoft.VCLibs.120.00.Phone`, versión `12.0.30113.0` o compatible.

**Juego:** un `data.win` de PC compatible con WAD/bytecode **16** de GameMaker, junto con los archivos `.ogg` externos de la instalación. El builder actualmente rechaza otras versiones de WAD; no se han verificado las ediciones más recientes de UNDERTALE ni todas las modificaciones. El nombre del archivo es `data.win`, no `data.wim`.

Dispositivos probados por el usuario:

| Dispositivo | Sistema | Resultado reportado |
| --- | --- | --- |
| Nokia Lumia 720 | Windows Phone 8.1 GDR2 | Buen funcionamiento; se probaron juego, controles, audio, configuración y guardado |
| Nokia Lumia 920 | Windows 10 Mobile 1709 | Funciona, con bajones ocasionales de FPS |

Windows Phone 7.x y 8.0 no son compatibles. No se ha probado el juego completo y el funcionamiento en otros dispositivos puede variar.

### Generar el APPX

1. Descarga el ZIP del builder desde la sección **Releases** de este repositorio y extráelo completo.
2. Ejecuta `UndertaleWPBuilder.exe` en el PC.
3. Selecciona el `data.win` de tu instalación del juego para PC. La carpeta de OGG se selecciona automáticamente en esa ubicación; cámbiala si hace falta.
4. Opcionalmente, selecciona una carpeta de imágenes compatibles para los marcos. No se incluyen los originales de consola.
5. Deja activada **Firmar para instalar desde el celular** para generar una copia firmada.
6. La primera vez, elige **Crear nuevo**, selecciona dónde guardar el PFX y escribe dos veces una contraseña de al menos cuatro caracteres. En las siguientes compilaciones, elige **Usar existente** y reutiliza ese PFX y su contraseña.
7. Pulsa **Crear APPX** y selecciona un nombre nuevo para el archivo de salida.

El builder trabaja localmente y no descarga, sube ni parchea los archivos del juego. Su motor precompilado evita tener que compilarlo manualmente. Reconstruir el motor desde el código fuente sí requiere las herramientas antiguas indicadas en la documentación del código.

### Instalar en el teléfono

| Archivo generado | Uso |
| --- | --- |
| `*_SDK.appx` | Paquete sin firmar para instalar por USB mediante el SDK |
| `*_Signed.appx` | Paquete firmado para un instalador compatible del teléfono |
| `*_Signed.cer` | Certificado público de firma para instalar en el teléfono |

**Desde el teléfono:** copia el `.cer` y el `_Signed.appx`, instala primero el certificado y después el APPX mediante un instalador compatible disponible en tu dispositivo. El usuario confirmó este procedimiento en Windows Phone 8.1. La firma no añade un instalador ni elimina los requisitos de desbloqueo y dependencias.

**Desde el PC:** usa Application Deployment / AppDeployCmd con el `_SDK.appx` **sin firmar**. El despliegue por USB sigue necesitando las herramientas del SDK de Phone. Usa `/install` en la primera instalación y `/update` para actualizar conservando los datos de la app existente.

Conserva en privado el `.pfx` y su contraseña y reutilízalos para las actualizaciones. Solo el `.cer` público está pensado para compartirse. El builder recuerda la ruta del certificado, no su contraseña, y no instala automáticamente el certificado como confiable en el PC.

El APPX generado no está comprimido. Deja espacio suficiente para el archivo, el juego instalado y los archivos temporales de instalación.

### Jugar en español

**Para tener UNDERTALE en español, basta con aplicar un parche de traducción al español compatible a tu copia de PC antes de usar el builder.** Después selecciona el `data.win` parcheado y los archivos adicionales que haya modificado ese parche, incluidos los OGG si corresponde.

El port utiliza el idioma que ya contienen esos archivos; no incluye ni aplica un parche de traducción. La copia parcheada debe seguir siendo compatible con WAD/bytecode 16. Sigue las instrucciones del autor del parche y consíguelo en su distribución original.

Para cambiar únicamente los menús del port, abre **... → idioma de la app** y elige inglés o español. Este ajuste no traduce los diálogos de UNDERTALE.

### Marcos opcionales

El motor permite usar marcos según la zona, pero este proyecto no distribuye el arte original de las versiones de consola de UNDERTALE. Puedes aportar imágenes propias compatibles o imágenes que tengas permiso para utilizar.

Usa PNG de `160 × 480` llamados `ruins.png`, `snowdin.png`, `waterfall.png`, `hotland.png`, `castle.png` y `truelab.png`. Los 80 píxeles de la izquierda forman el marco izquierdo y los otros 80 forman el derecho. Las zonas sin imagen quedan negras. Selecciona la carpeta en el builder y activa los marcos por zona en la configuración de la app.

### Compilar desde el código fuente

El archivo de código fuente contiene el motor modificado, las fuentes de SDL modificadas y el código del builder de escritorio. Conserva su estructura de carpetas `Butterscotch/` y `tools/`.

#### Builder de APPX para escritorio

Requisitos: Windows 10/11 de 64 bits y Python 3.13 con tkinter.

Ejecuta desde la raíz del archivo de código fuente extraído:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r Butterscotch/windowsphone81/builder/requirements.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm --onefile --console --name UndertaleWPBuilder Butterscotch/windowsphone81/builder/builder.py
```

El ejecutable se creará en `dist/UndertaleWPBuilder.exe`.

Copia la carpeta `runtime` completa de la versión publicada del builder dentro de `dist`, junto al ejecutable. Contiene el motor ARM precompilado, manifiesto, iconos y nombres de los archivos de audio necesarios, sin archivos del juego.

Reconstruir el builder de escritorio no requiere un SDK de Windows. La firma de APPX utiliza las API de Windows.

#### Motor del juego para ARM

Reconstruir el motor requiere herramientas antiguas adicionales:

- Visual C++ 2013 / MSVC v120, incluido el compilador de x86 a ARM y las bibliotecas ARM de ejecución para Store.
- Cabeceras, bibliotecas y metadatos de Windows del SDK de Windows Phone 8.1.
- Cabeceras y bibliotecas ARM del SDK de Windows 8.1.
- Las fuentes modificadas de SDL 2.0.8 incluidas.
- ANGLE.WindowsStore.win81 2.1.10, incluidas sus DLL y bibliotecas de enlace para Phone ARM.

El compilador y los SDK de Microsoft no están incluidos en el archivo de código fuente.

Configura las rutas al principio de `Butterscotch/windowsphone81/build.py` según tu instalación o las herramientas extraídas. Coloca los archivos Phone ARM de ANGLE en `tools/angle-win81/bin/Phone/ARM/`, como espera `link.py`.

Desde la raíz del código fuente, ejecuta:

```powershell
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/build.py engine
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/build.py sdl
.\.venv\Scripts\python.exe Butterscotch/windowsphone81/link.py
```

El resultado será `build-wp81/ButterscotchWP.exe`. Reemplaza `dist/runtime/template/ButterscotchWP.exe` por ese archivo y ejecuta el builder de escritorio para empaquetar tus propios archivos del juego.

Utiliza las fuentes de SDL incluidas: contienen las correcciones de audio y pantalla para Phone.

`package.py` es una herramienta interna de preparación con rutas específicas del equipo de desarrollo. Para el empaquetado público, utiliza `builder/builder.py` o el ejecutable de escritorio reconstruido.

### Créditos y licencia

- **Toby Fox, Temmie Chang y el equipo de UNDERTALE:** juego, música y arte originales.
- **MrPowerGamerBR y los colaboradores de Butterscotch:** motor de código abierto en el que se basa este port.
- **Daniel:** Le dije a ChatGPT que hacer xd
- **OpenAI ChatGPT:** asistencia de desarrollo con el port, depuración, controles, configuración y builder de APPX.
- **SDL, ANGLE, miniaudio, stb, Selawik y los autores de las demás dependencias:** bibliotecas y herramientas utilizadas. La lista completa está en `CREDITS.md` y en los avisos de licencia incluidos.

El motor y las modificaciones del port se distribuyen bajo **GNU AGPL v3**. Los componentes de terceros conservan sus propias licencias. Mantén disponibles los avisos de licencia y el código fuente correspondiente al redistribuir el builder y el motor.

La licencia de este proyecto no concede derechos para redistribuir UNDERTALE, parches de traducción ni el arte original de los marcos de consola. Comparte el builder vacío y su código fuente, **no el APPX generado con los archivos del juego**.

Este es un proyecto no oficial, sin respaldo de Toby Fox, Microsoft, Nokia, YoYo Games ni los proyectos originales.
