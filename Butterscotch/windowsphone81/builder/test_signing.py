import os
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.serialization import pkcs12
from builder import write_appx, verify_appx, signed_paths
from signing import create_certificate, load_certificate, sign_package


class CertificateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.pfx = self.root / 'private.pfx'
        self.subject = 'CN=UndertaleWPExperimental'
        self.cert = create_certificate(self.pfx, '2468', self.subject)

    def tearDown(self):
        self.tmp.cleanup()

    def test_password_subject_and_reuse(self):
        original = self.pfx.read_bytes()
        key, cert, chain = load_certificate(self.pfx, '2468', self.subject)
        self.assertEqual(cert.fingerprint(hashes.SHA256()), self.cert.fingerprint(hashes.SHA256()))
        with self.assertRaisesRegex(ValueError, 'password'):
            load_certificate(self.pfx, 'wrong', self.subject)
        with self.assertRaisesRegex(ValueError, 'Publisher'):
            load_certificate(self.pfx, '2468', 'CN=Different')
        with self.assertRaises(FileExistsError):
            create_certificate(self.pfx, '1357', self.subject)
        self.assertEqual(self.pfx.read_bytes(), original)
        with self.assertRaisesRegex(ValueError, '4 characters'):
            create_certificate(self.root / 'short.pfx', '123', self.subject)
        self.assertFalse((self.root / 'short.pfx').exists())

    def test_names(self):
        self.assertEqual(signed_paths(self.root / 'Game_SDK.appx'),
                         (self.root / 'Game_Signed.appx', self.root / 'Game_Signed.cer'))

    @unittest.skipUnless(os.name == 'nt', 'Windows signing API')
    def test_native_signing_and_output_protection(self):
        # No proprietary game data: use just the public runner template.
        runtime = Path(os.environ.get('WP_BUILDER_RUNTIME', str(Path(__file__).resolve().parents[3] / 'public-release/builder/runtime')))
        template = runtime / 'template'
        if not template.is_dir():
            self.skipTest('Public precompiled runtime template is required')
        files = {p.relative_to(template).as_posix(): p for p in template.rglob('*') if p.is_file()}
        unsigned, signed = self.root / 'Game_SDK.appx', self.root / 'Game_Signed.appx'
        write_appx(files, unsigned)
        before = unsigned.read_bytes()
        result, cer = sign_package(unsigned, signed, self.pfx, '2468')
        self.assertEqual(unsigned.read_bytes(), before)
        self.assertTrue(verify_appx(unsigned))
        self.assertTrue(verify_appx(signed, signed=True))
        self.assertEqual(cer.read_bytes(), self.cert.public_bytes(serialization.Encoding.DER))
        with zipfile.ZipFile(unsigned) as a, zipfile.ZipFile(signed) as b:
            self.assertIn('AppxMetadata/CodeIntegrity.cat', b.namelist())
            self.assertTrue(b.read('AppxSignature.p7x').startswith(b'PKCX'))
            for name in files:
                self.assertEqual(a.read(name), b.read(name))
        original = signed.read_bytes()
        with self.assertRaises(FileExistsError):
            sign_package(unsigned, signed, self.pfx, '2468')
        self.assertEqual(signed.read_bytes(), original)
        bad = self.root / 'bad.appx'
        with self.assertRaisesRegex(ValueError, 'password'):
            sign_package(unsigned, bad, self.pfx, 'wrong')
        self.assertFalse(bad.exists())
        # Check both CMS signatures independently with the Windows .NET APIs.
        import subprocess
        shell = Path(os.environ['WINDIR']) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        subprocess.run([str(shell), '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                        str(Path(__file__).with_name('verify_signed.ps1')), '-Package', str(signed),
                        '-Certificate', str(cer)], check=True, capture_output=True)


if __name__ == '__main__':
    unittest.main()
