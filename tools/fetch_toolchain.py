import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
packages = json.loads((ROOT / 'vs2013-payloads.json').read_text())
selected = {'vc_compilercore86', 'vc_compilercore', 'vc_compilerx64arm',
            'vc_librarycore86', 'vc_librarycore', 'windowsphone81sdk'}
payloads = [p for p in packages if len(p['FilePath'].split('\\')) > 2
            and p['FilePath'].split('\\')[1].lower() in selected
            and not p['FilePath'].endswith(('Desktop-x64.msi', '-x86.msi'))]

def fetch(p):
    target = ROOT / 'vs2013-packages' / Path(p['FilePath'])
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = p['Hash'].lower()
    if target.exists() and hashlib.sha1(target.read_bytes()).hexdigest() == expected:
        return 'CACHED ' + str(target.relative_to(ROOT))
    url = p['DownloadUrl'].replace('http:', 'https:', 1)
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read()
    if len(data) != int(p['FileSize']) or hashlib.sha1(data).hexdigest() != expected:
        raise RuntimeError('Payload verification failed: ' + p['FilePath'])
    target.write_bytes(data)
    return 'OK ' + p['FilePath'] + ' ' + str(len(data))

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    for result in pool.map(fetch, payloads):
        print(result, flush=True)
