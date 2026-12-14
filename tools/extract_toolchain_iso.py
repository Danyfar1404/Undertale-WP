import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request
import sys
from remote_iso import RemoteISO, pycdlib, URL

ROOT = Path(__file__).resolve().parent
image = pycdlib.PyCdlib()
remote = RemoteISO()
image.open_fp(remote)
packages = json.loads((ROOT / 'vs2013-payloads.json').read_text())
selected = {'vc_compilercore86', 'vc_compilercore', 'vc_compilerx64arm',
            'vc_librarycore86', 'vc_librarycore', 'windowsphone81sdk',
            'vc_compilercore86res', 'vc_compilercoreres', 'vc_compilerx64armres'}
jobs = []
for p in packages:
    parts = p['FilePath'].split('\\')
    if len(sys.argv) > 1:
        if p['FilePath'] not in sys.argv[1:]: continue
    elif len(parts) < 3 or parts[1].lower() not in selected:
        continue
    if len(sys.argv) == 1 and p['FilePath'].endswith(('Desktop-x64.msi', '-x86.msi')):
        continue
    record = image.get_record(iso_path='/' + '/'.join(parts))
    if record.data_length != int(p['FileSize']):
        raise RuntimeError('ISO length mismatch: ' + p['FilePath'])
    jobs.append((p, record.extent_location() * 2048))

def extract(job):
    p, offset = job
    target = ROOT / 'vs2013-packages' / Path(p['FilePath'])
    target.parent.mkdir(parents=True, exist_ok=True)
    expected = p['Hash'].lower()
    if target.exists() and hashlib.sha1(target.read_bytes()).hexdigest() == expected:
        return 'CACHED ' + p['FilePath']
    end = offset + int(p['FileSize']) - 1
    req = urllib.request.Request(URL, headers={'Range': f'bytes={offset}-{end}'})
    with urllib.request.urlopen(req, timeout=120) as response:
        if response.status != 206:
            raise RuntimeError('Range request rejected')
        data = response.read()
    if len(data) != int(p['FileSize']) or hashlib.sha1(data).hexdigest() != expected:
        raise RuntimeError('SHA1 verification failed: ' + p['FilePath'])
    target.write_bytes(data)
    return 'VERIFIED ' + p['FilePath'] + ' ' + str(len(data))

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for result in pool.map(extract, jobs):
        print(result, flush=True)
