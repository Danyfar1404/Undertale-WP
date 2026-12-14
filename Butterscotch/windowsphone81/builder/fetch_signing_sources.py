"""Developer helper: preserve exact upstream certificate-library sources.

Downloads only public package sources from their official PyPI releases and
checks each release's SHA-256. Does not read any game data or private keys.
"""
from pathlib import Path
import hashlib
import json
import urllib.request

root = Path(__file__).resolve().parents[3]
out = root / 'tools/signing-sources'
out.mkdir(parents=True, exist_ok=True)
records = []
for package, version in [('cryptography', '51.0.1'), ('cffi', '2.1.1'), ('pycparser', '3.12'),
                         ('typing_extensions', '4.13.2'), ('bcrypt', '5.0.0')]:
    url = 'https://pypi.org/pypi/%s/%s/json' % (package, version)
    release = json.load(urllib.request.urlopen(url, timeout=30))
    source = next(x for x in release['urls'] if x['packagetype'] == 'sdist')
    path = out / source['filename']
    data = path.read_bytes() if path.exists() else urllib.request.urlopen(source['url'], timeout=60).read()
    if hashlib.sha256(data).hexdigest() != source['digests']['sha256']:
        raise ValueError('Source SHA-256 mismatch: ' + source['filename'])
    path.write_bytes(data)
    records.append({'package': package, 'version': version, 'filename': source['filename'],
                    'url': source['url'], 'sha256': source['digests']['sha256']})
(out / 'sources.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
print('Verified sources:', ', '.join(x['filename'] for x in records))
