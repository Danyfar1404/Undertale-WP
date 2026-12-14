"""Stage the private game copy and native ARM binaries; generate exact PNG icons."""
from pathlib import Path
import json
import shutil
import struct
import zipfile
import zlib
from build import ROOT, TOOLS, BUILD, ANGLE

STAGE = BUILD / 'package'
STAGE.mkdir(exist_ok=True)
DATA = STAGE / 'gamedata'
DATA.mkdir(exist_ok=True)
ORIGINAL = Path(r'C:\Program Files (x86)\Steam\steamapps\common\Undertale')
shutil.copy2(BUILD / 'ButterscotchWP.exe', STAGE)
shutil.copy2(ROOT / 'windowsphone81/AppxManifest.xml', STAGE)
for name in ('libEGL.dll', 'libGLESv2.dll'):
    shutil.copy2(ANGLE / 'bin/Phone/ARM' / name, STAGE)

# Include the original signed Phone framework alongside the application.
runtime = Path(r'C:\Program Files (x86)\Microsoft SDKs\Windows Phone\v8.1\ExtensionSDKs\Microsoft.VCLibs\12.0\AppX\Retail\ARM\Microsoft.VCLibs.arm.12.00.Phone.appx')
dependencies = BUILD / 'Dependencies'
dependencies.mkdir(exist_ok=True)
shutil.copy2(runtime, dependencies)
for name in ('msvcr120_app.dll', 'msvcp120_app.dll', 'vccorlib120_app.dll'):
    old = STAGE / name
    if old.exists(): old.unlink()

shutil.copy2(ROOT.parent / 'prepared/data-options.win', DATA / 'data.win')
ui_assets = DATA / 'wp/borders'
ui_assets.mkdir(parents=True, exist_ok=True)
for p in (ROOT / 'windowsphone81/assets/borders').glob('*.png'):
    shutil.copy2(p, ui_assets)
shutil.copy2(ROOT / 'windowsphone81/assets/borders/SOURCES.txt', ui_assets)
for p in ORIGINAL.iterdir():
    if p.suffix.lower() == '.ogg' or p.name.lower() == 'credits.txt': shutil.copy2(p, DATA)

def png(path, w, h):
    shape = ('01100110','11111111','11111111','01111110','00111100','00011000')
    scale = max(1, min(w, h) // 12)
    ox, oy = (w - 8 * scale) // 2, (h - 6 * scale) // 2
    rows = bytearray()
    for y in range(h):
        rows.append(0)
        for x in range(w):
            sx, sy = (x - ox) // scale, (y - oy) // scale
            heart = 0 <= sx < 8 and 0 <= sy < 6 and shape[sy][sx] == '1'
            rows.extend((255, 32, 48) if heart else (0, 0, 0))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data))
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                    + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))

assets = STAGE / 'Assets'
assets.mkdir(exist_ok=True)
for name, size in [('StoreLogo.png', 50), ('Logo150.png', 150), ('Logo44.png', 44), ('Logo71.png', 71)]:
    png(assets / name, size, size)
png(assets / 'Splash.png', 480, 800)

checks = []
for p in STAGE.glob('*'):
    if p.suffix.lower() not in ('.dll', '.exe'): continue
    data = p.read_bytes()
    pe = struct.unpack_from('<I', data, 0x3c)[0]
    machine = struct.unpack_from('<H', data, pe + 4)[0]
    if machine != 0x1c4: raise RuntimeError('Not ARM Thumb-2: ' + str(p))
    opt = pe + 24
    flags = struct.unpack_from('<H', data, opt + 70)[0]
    checks.append({'name': p.name, 'machine': hex(machine), 'bytes': len(data),
                   'appcontainer': bool(flags & 0x1000)})
assert len(list(DATA.glob('*.ogg'))) == 212
(BUILD / 'binary-checks.json').write_text(json.dumps({'binaries': checks, 'ogg_count': 212,
    'device_tested': False}, indent=2))
print('Staged:', STAGE, 'all binaries ARMNT, 212 OGG files; physical-device test pending.')
