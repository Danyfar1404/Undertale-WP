# Windows Phone 0.2.2 source bundle

This archive contains the complete Butterscotch fork, modified SDL 2.0.8 sources,
matching upstream ANGLE sources, font, licenses and the SDK-free builder source.
The parent layout is the one expected by windowsphone81/build.py:

    Butterscotch/
    tools/sdl/SDL2-2.0.8/
    tools/angle-win81/Include/
    tools/angle-win81/bin/Phone/ARM/   (obtain original NuGet import libs)
    tools/angle-source/              (reference source matching NuGet binaries)
    tools/toolchain/                 (obtain separately; not redistributed)

Upstream Butterscotch base: 9aa62ca97a422d981b66109dd694ddc89f34ae5e.
ANGLE.WindowsStore.win81 2.1.10, git 0b8d092998f8a96b36e2c22854de4181e4b4ce94.
SELawik release: https://github.com/microsoft/Selawik/releases/tag/1.01.

## Rebuild the ARM runner

Read windowsphone81/README.md for toolchain locations. The build uses MSVC v120
ARM and Phone 8.1 SDK headers/libs plus Windows 8.1 SDK headers/libs. Install or
extract those Microsoft tools under their own terms; edit build.py path constants
if necessary. Compiler, SDK, Windows metadata and import libraries are omitted.
The companion toolchain-fetch scripts are included as historical build helpers;
their remote Microsoft download URLs may not remain available indefinitely.

With the documented layout and toolchain:

```powershell
python Butterscotch/windowsphone81/build.py engine
python Butterscotch/windowsphone81/build.py sdl
python Butterscotch/windowsphone81/link.py
```

The precompiled builder runtime contains this runner, ANGLE Phone ARM DLLs,
app manifest and generated heart icons. It contains no game. To stage a new
public runtime, copy those files only, plus credits/licenses. Never copy a
private build's whole `gamedata` directory into a public release.

`package.py` is the original PRIVATE staging helper and intentionally refers to
the developer's local game, optional borders and patched data. It is not the
public packager. The SDK-free public implementation is `builder/builder.py`;
it reads the user's original data.win and OGGs without modifying them.

## Rebuild the desktop builder

On Windows x64 with Python 3.13 and tkinter, install the pinned desktop builder
dependencies, then run PyInstaller:

```powershell
python -m pip install -r Butterscotch/windowsphone81/builder/requirements.txt
python -m PyInstaller --clean --noconfirm --onefile --console --name UndertaleWPBuilder Butterscotch/windowsphone81/builder/builder.py
```

Place the EXE beside a `runtime` folder matching the distributed builder layout.
No compiler is needed to rebuild this Python-based packager executable.
Builder 1.1 signs with the Windows SignerSignEx2 API and ephemeral PFX import.
The game runner remains version 0.2.2. Signature and CodeIntegrity catalog
creation do not require any SDK tools. Certificate creation uses cryptography;
its sources and those of CFFI and pycparser are included under tools/signing-sources.
For the font atlas generator, Pillow and the included Selawik font are used;
the generated header is already supplied. No installed Windows font is needed.

See windowsphone81/CREDITS.md and each component's license. Share source together
with runner binaries. The AGPL covers this runner fork, not the purchased game.
No private key, device dump, local configuration or save file is included.
