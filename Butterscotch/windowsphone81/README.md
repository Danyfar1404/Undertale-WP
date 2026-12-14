# Experimental Windows Phone 8.1 target

This private development target uses GameMaker bytecode through Butterscotch,
SDL 2.0.8 WinPhone81, ANGLE.WindowsStore.win81 2.1.10, and MSVC v120 ARM.
It produces a native ARMNT AppContainer executable. Gameplay, touch controls,
audio and saves have been tested on a Lumia 720 running WP 8.1 GDR2.

The packaged game data is supplied from the user's own Steam installation.
No original GameMaker runner, licence change, or GameMaker exporter is used.

## Build layout

The scripts expect a common parent directory containing:

- `Butterscotch/`: this repository, including `windowsphone81/`.
- `tools/toolchain/Program Files/Microsoft Visual Studio 12.0/VC/`: extracted
  v120 compiler, CRT headers/libraries, English resources, and `msvcdis120.dll`.
- `tools/toolchain/Windows Phone Kits/8.1/`: extracted native Phone SDK.
- `tools/sdl/SDL2-2.0.8/`: SDL sources. The WP target now includes two local
  change for 0.1.7: an explicit native pixel size for the ANGLE CoreWindow surface.
  From 0.1.9 the phone WASAPI path keeps the native endpoint rate and lets
  SDL_AudioStream convert the callback audio instead of setting RATEADJUST.
  The engine remains at 44100 Hz with a 1024-frame callback as in 0.1.4.
- `tools/angle-win81/`: official NuGet package (binary package not included in
  the source archive; the delivered APPX contains its two Phone ARM DLLs).
- `prepared/data.win`: copy patched using `PrepareTouchControls.csx` and
  UndertaleModCli 0.9.2.0.

`build.py` also reads the Windows 8.1 headers/libraries and WP 8.1 metadata
already installed under Program Files (x86). Update those path constants when
building elsewhere. `package.py` has explicit paths for the game and Phone CRT.

The companion tools `remote_iso.py` and `extract_toolchain_iso.py` retrieve only
selected files from Microsoft's official VS Community 2013 Update 5 ISO, with
HTTP range requests, and verify each against the signed installer's payload
manifest. They use `pycdlib`. Extract MSI packages using `lessmsi`, then merge
their `SourceDir` trees into `tools/toolchain/`. No machine-wide VS installation
was performed. The additional disassembler was extracted from the official
`professionalcore/Setup/cab3.cab`; compiler resource packages are required too.

Run using Python 3.13:

```powershell
python windowsphone81/build.py engine
python windowsphone81/build.py sdl
python windowsphone81/link.py
python windowsphone81/package.py
```

Validate the manifest with `validate_manifest.ps1` and package with Windows SDK
MakeAppx. Keep an unsigned copy for SDK deployment. Sign a separate copy for
installation from the phone using a test code-signing certificate whose subject
matches `CN=UndertaleWPExperimental`. The private signing key is deliberately
excluded from the delivered sources. `verify_package.py` verifies ARMNT,
AppContainer, copied data, music count, ZIP CRCs, and all AppxBlockMap hashes.
`verify_signature.ps1` checks the embedded CMS signature without changing trust
stores. `test_touch.c` is a host test for multitouch state and key transitions.

### SDK deployment and signed packages

The installed WP 8.1 SDK's `Utils.DeployApplication` rejects a main package when
`Microsoft.Phone.Tools.Common.WinTrust.VerifyEmbeddedSignature` returns true,
raising `InvalidPackaging` before connecting to the phone. This was reproduced
locally with the signed 0.2.1 package after its certificate was trusted on the PC.
The unsigned package passes that check; its payload matches the signed package.
This explains why direct phone installation can work while AppDeployCmd rejects
the signed file. Do not remove certificates or uninstall the game to work around
this check. Use the unsigned package with `/update` to preserve app data:

```powershell
& 'C:\Program Files (x86)\Microsoft SDKs\Windows Phone\v8.1\Tools\AppDeploy\AppDeployCmd.exe' /update 'C:\workspace\undertale-wp\build-wp81\Undertale_WP81_021_SDK.appx' /targetdevice:de
```

Do not sign the `_SDK.appx` copy. Keep the signed original for phone-side
installation. The USB update still requires verification on the connected phone.

## Platform changes

The native launcher obtains packaged resources and writable local storage
through SDL WinRT. It requests ES 2.0 and lazy resource loading. The existing
GL2 renderer path handles presentation without requiring ES3 framebuffer blits.
Depth attachments use ES2's core 16-bit format. The SDL platform bridges real
finger events to a small virtual key registry, and releases held keys on focus
loss. Native options.c draws and handles the controls and Metro settings UI.
Version 0.2.2 adds English/Spanish app settings with migration from version-1
configuration files. It leaves the game's language and saves unchanged.
The public font atlas uses the included OFL-licensed Selawik font.

Miniaudio keeps decoding, stream mixing, resource management and GML audio
semantics. For this target, its native device backend is disabled; SDL provides
float stereo output and worker threads. The modified section in miniaudio.h
is explicitly conditional on this target. Desktop-only file mapping, process
memory queries, executable-path APIs, timer period changes and environment
access have dedicated Phone branches. The existing desktop branches remain.

## Unverified

Full-game compatibility and all game editions still require testing. The 0.2.2
language changes and SDK-free packages need a fresh physical-device test. The
Lumia 920 on Windows 10 Mobile is a secondary target. This
build does not target Windows Phone 7.x or Windows Phone 8.0.
