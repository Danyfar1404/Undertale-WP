from pathlib import Path
import base64
import hashlib
import json
import struct
import xml.etree.ElementTree as ET
import zipfile

build = Path(__file__).resolve().parents[2] / 'build-wp81'
appx = build / 'Undertale_WP81_ARM_experimental.appx'
ns = {'b': 'http://schemas.microsoft.com/appx/2010/blockmap',
      'm': 'http://schemas.microsoft.com/appx/2010/manifest'}
blocks = 0
with zipfile.ZipFile(appx) as z:
    if z.testzip() is not None: raise RuntimeError('Bad ZIP CRC')
    manifest = ET.fromstring(z.read('AppxManifest.xml'))
    dep = manifest.find('m:Dependencies/m:PackageDependency', ns)
    assert dep.attrib['Name'] == 'Microsoft.VCLibs.120.00.Phone'
    blockmap = ET.fromstring(z.read('AppxBlockMap.xml'))
    for f in blockmap.findall('b:File', ns):
        data = z.read(f.attrib['Name'].replace('\\', '/'))
        assert len(data) == int(f.attrib['Size'])
        listed = f.findall('b:Block', ns)
        assert len(listed) == (len(data) + 65535) // 65536
        for i, b in enumerate(listed):
            assert hashlib.sha256(data[i * 65536:(i + 1) * 65536]).digest() == base64.b64decode(b.attrib['Hash'])
            blocks += 1
    for name in ('ButterscotchWP.exe', 'libEGL.dll', 'libGLESv2.dll'):
        data = z.read(name)
        offset = struct.unpack_from('<I', data, 0x3c)[0]
        assert data[offset:offset + 4] == b'PE\0\0'
        assert struct.unpack_from('<H', data, offset + 4)[0] == 0x1c4
        assert struct.unpack_from('<H', data, offset + 24 + 70)[0] & 0x1000
    assert z.read('gamedata/data.win') == (build.parent / 'prepared/data.win').read_bytes()
    assert len([n for n in z.namelist() if n.lower().endswith('.ogg')]) == 212
    assert z.read('AppxSignature.p7x')[:4] == b'PKCX'
    assert not any('private-key' in n or n.endswith('.pfx') for n in z.namelist())
report = {'appx_sha256': hashlib.sha256(appx.read_bytes()).hexdigest(),
          'appx_bytes': appx.stat().st_size, 'validated_blocks': blocks,
          'all_native_binaries_ARMNT_AppContainer': True, 'ogg_files': 212,
          'original_steam_data_unmodified': hashlib.sha256(Path(r'C:\Program Files (x86)\Steam\steamapps\common\Undertale\data.win').read_bytes()).hexdigest()
              == '9ddea87c0612725ec7357916e35636a658a9e26d498ba2f1f8acd6070299be47',
          'physical_device_tested': False}
assert report['original_steam_data_unmodified']
(build / 'verification.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
