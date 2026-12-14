"""End-to-end portable EXE test with synthetic data, no purchased game assets."""
from pathlib import Path
import json
import os
import struct
import subprocess
import tempfile
import zipfile
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from builder import verify_appx

root = Path(__file__).resolve().parents[3]
exe = root / 'public-release/builder/UndertaleWPBuilder.exe'
runtime = root / 'public-release/builder/runtime'
tests = root / 'device-debug'
with tempfile.TemporaryDirectory(prefix='frozen-signing-', dir=tests) as temp:
    work = Path(temp).resolve()
    assert work.is_relative_to(tests.resolve())
    game = work / 'game'
    game.mkdir()
    data = game / 'data.win'
    chunk = b'GEN8' + struct.pack('<I', 2) + b'\0\x10'
    data.write_bytes(b'FORM' + struct.pack('<I', len(chunk)) + chunk)
    for name in json.loads((runtime / 'required-audio.json').read_text()):
        (game / name).write_bytes(b'OggS\0\0')
    pfx = work / 'private.pfx'
    command = [str(exe), '--data', str(data), '--sign', '--pfx', str(pfx), '--password-stdin']
    for name, create in [('first', True), ('update', False)]:
        output = work / (name + '_SDK.appx')
        args = command + ['--output', str(output)] + (['--create-certificate'] if create else [])
        result = subprocess.run(args, input=b'2468\n', capture_output=True, timeout=90)
        if result.returncode:
            raise RuntimeError(result.stdout.decode(errors='replace') + result.stderr.decode(errors='replace'))
        signed = work / (name + '_Signed.appx')
        cer = signed.with_suffix('.cer')
        assert verify_appx(output)
        assert verify_appx(signed, signed=True)
        with zipfile.ZipFile(signed) as z:
            assert 'AppxMetadata/CodeIntegrity.cat' in z.namelist()
            assert z.read('gamedata/data.win') == data.read_bytes()
        cert = x509.load_der_x509_certificate(cer.read_bytes())
        fingerprint = cert.fingerprint(hashes.SHA256())
        if create:
            first = fingerprint
        else:
            assert fingerprint == first
        shell = Path(os.environ['WINDIR']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        subprocess.run([str(shell), '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        str(Path(__file__).with_name('verify_signed.ps1')), '-Package', str(signed),
                        '-Certificate', str(cer)], check=True, capture_output=True)
    bad = work / 'bad_SDK.appx'
    result = subprocess.run(command + ['--output', str(bad)], input=b'wrong\n', capture_output=True, timeout=30)
    assert result.returncode != 0 and not bad.exists()
    assert b'wrong' not in result.stdout + result.stderr
print('PASS: portable EXE creates and reuses PFX, signs both outputs, exports matching CER and rejects wrong passwords without logging them.')
