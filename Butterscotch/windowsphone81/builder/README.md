# Undertale WP APPX Builder 1.1 (runner 0.2.2)

Unofficial Windows Phone 8.1 ARM port. No game files are included.

## Create an APPX without installing an SDK

1. Extract the entire builder ZIP on a Windows 10/11 x64 PC.
2. Run `UndertaleWPBuilder.exe`.
3. Select the original `data.win` from your purchased PC installation. The OGG
   folder defaults to the same folder; change it if your audio files are elsewhere.
4. Optional: select your own compatible border folder. No console art is supplied.
5. Leave **Also sign for phone installation** checked to create a signed copy.
6. Choose **Create new** on first use, select where to save the private PFX,
   and enter the same password twice (at least 4 characters; longer is better).
   On later builds choose **Use existing** and use the same PFX and password.
7. Click **Create APPX** and choose a new output filename.

The program works offline, uses a precompiled open-source ARM runner and writes
the APPX directly. It does not invoke a compiler or modify your game installation.
You do not need Python, Visual Studio, a GameMaker exporter, or a Windows SDK to
CREATE the package. Rebuilding the runner from source requires the old toolchain.
The portable builder targets desktop Windows, not the phone itself.

## Supported game files

The current port was tested with an older Undertale PC WAD/bytecode-16 release.
The builder checks FORM/chunk integrity, WAD version and the required external
OGG filenames. It does not promise support for newer game editions or every
translation. Use `data.win`, not the old touch-patched Phone data file. Native
touch controls do not need the old GML patch. Existing game translations remain
unchanged. Save compatibility between different game editions is not guaranteed.

The APPX is stored without ZIP compression to make SDK-free generation reliable;
it is larger than the MakeAppx-compressed equivalent. Allow room for the package,
the installed game and the phone's temporary installation files.

## Certificates and signing without an SDK

The builder creates a local RSA-2048 code-signing certificate and an encrypted
PFX, then calls the Windows SignerSignEx2 API to sign the APPX and generate its
CodeIntegrity catalog. Neither SignTool nor a Windows SDK is required to sign.
No signing service or network connection is used. Nothing is added to the PC's
certificate/trust stores; the private key is imported in memory only.

Default private certificate location:
`%LOCALAPPDATA%\UndertaleWPBuilder\signing\signing.pfx`.
Only the chosen PFX path is remembered in builder-settings.json. The password
is not saved, passed in command arguments, logged or written to temporary files.
You can select another location or reuse an existing compatible certificate.
The certificate's subject must match `CN=UndertaleWPExperimental`.

Signing produces three outputs:

| File | Purpose |
| --- | --- |
| `*_SDK.appx` | Unsigned copy for SDK USB deployment |
| `*_Signed.appx` | Signed copy for a compatible phone-side installer |
| `*_Signed.cer` | Public certificate to install/trust on the phone |

Copy the CER and Signed APPX to your phone, install the CER first, and then the
APPX using the installer available on that phone. A signature does not by itself
add an installer to WP 8.1 or remove developer-unlock/dependency requirements.
Keep the PFX and its password private, and back them up to reuse for updates.
Do not regenerate the certificate for every package. Existing PFX files are
never overwritten. Share only the public CER. New certificates are not
automatically trusted by phones, Microsoft or the Store.

To update an existing installation, reuse the certificate that signed it.
## Install via the SDK

The SDK copy ends in `_SDK.appx` and is UNSIGNED. Keep it unsigned for deployment
to a developer-unlocked Phone via Application Deployment / AppDeployCmd:

```powershell
& 'C:\Program Files (x86)\Microsoft SDKs\Windows Phone\v8.1\Tools\AppDeploy\AppDeployCmd.exe' /update 'C:\path\Undertale_WP81_SDK.appx' /targetdevice:de
```

Use `/install` only for a new installation. The old SDK can uninstall an existing
app when `/install` is used, so use `/update` for an app you already have.
Creating/signing the APPX without an SDK does not replace the SDK's USB deployment
tools. Use the generated Signed copy and matching CER for a phone-side installer.
No shared private key is supplied.
The phone must already have the Microsoft.VCLibs.120.00.Phone ARM dependency
(12.0.30113.0 or compatible) and support developer installation.
Windows Phone 7.x and Windows Phone 8.0 are not supported.

Do not publish the APPX you generate: it contains your game data and music.
Share this empty builder and the accompanying source instead.

## App settings

Open the **...** menu and choose **app language** to switch English / Espanol.
This translates only the port's settings and control-test page, not Undertale.
New installs default to English; legacy settings retain Spanish. Controls,
language and border preference are saved separately from Undertale save files.

Optional borders: supply 160 x 480 PNGs named `ruins.png`, `snowdin.png`,
`waterfall.png`, `hotland.png`, `castle.png`, `truelab.png`. The left 80 pixels
are the left border; the right 80 are the right border. Missing areas stay black.

## CLI and source

```powershell
.\UndertaleWPBuilder.exe --data 'C:\Games\Undertale\data.win' --output 'C:\Output\Undertale_WP81_SDK.appx'
```

To generate a new certificate and signed copy (password is prompted privately):

```powershell
.\UndertaleWPBuilder.exe --data 'C:\Games\Undertale\data.win' --output 'C:\Output\Undertale_WP81_SDK.appx' --sign --pfx 'C:\MyCertificates\signing.pfx' --create-certificate
```

Omit `--create-certificate` to reuse an existing PFX. Omit `--sign` for unsigned
output only. There is deliberately no command-line password parameter.

Use `--audio`, `--borders` and `--runtime` to override the corresponding folders.
Output files are never overwritten. Python users need the dependencies listed
in requirements.txt and can run `builder.py` directly;
its runtime folder must be beside the script, or passed with `--runtime`.
The portable EXE wraps the same script using PyInstaller. It is not code-signed.
See the included source ZIP, CREDITS.md and licenses for third-party terms.
