import json
from pathlib import Path
import struct
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from builder import build, check_data, verify_appx, BLOCK_NS


class BuilderTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.data = self.root / 'data.win'
        chunk = b'GEN8' + struct.pack('<I', 2) + b'\0\x10'
        self.original = b'FORM' + struct.pack('<I', len(chunk)) + chunk
        self.data.write_bytes(self.original)
        self.runtime = self.root / 'runtime'
        template = self.runtime / 'template'
        template.mkdir(parents=True)
        for n in ('ButterscotchWP.exe', 'libEGL.dll', 'libGLESv2.dll', 'AppxManifest.xml'):
            (template / n).write_bytes(b'x' * 70000)
        (self.runtime / 'required-audio.json').write_text(json.dumps(['mus_test.ogg']))
        (self.root / 'mus_test.ogg').write_bytes(b'OggS\0\0')
        self.output = self.root / 'result.appx'

    def tearDown(self):
        self.tmp.cleanup()

    def test_roundtrip_and_local_headers(self):
        build(self.data, self.output, runtime=self.runtime)
        self.assertTrue(verify_appx(self.output))
        self.assertEqual(self.data.read_bytes(), self.original)
        with zipfile.ZipFile(self.output) as z, self.output.open('rb') as f:
            root = ET.fromstring(z.read('AppxBlockMap.xml'))
            for entry in root.findall('{%s}File' % BLOCK_NS):
                name = entry.attrib['Name'].replace('\\', '/')
                info = z.getinfo(name)
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                self.assertFalse(info.flag_bits & 8)  # No data descriptor.
                f.seek(info.header_offset)
                h = f.read(30)
                n, extra = struct.unpack_from('<HH', h, 26)
                self.assertEqual(30 + n + extra, int(entry.attrib['LfhSize']))
            self.assertNotIn('AppxSignature.p7x', z.namelist())

    def test_missing_audio_and_existing_output(self):
        (self.root / 'mus_test.ogg').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing original OGG'):
            build(self.data, self.output, runtime=self.runtime)
        (self.root / 'mus_test.ogg').write_bytes(b'OggS')
        self.output.write_bytes(b'preserve me')
        with self.assertRaises(FileExistsError):
            build(self.data, self.output, runtime=self.runtime)
        self.assertEqual(self.output.read_bytes(), b'preserve me')

    def test_invalid_and_unsupported_data(self):
        self.data.write_bytes(b'no game')
        with self.assertRaisesRegex(ValueError, 'FORM'):
            check_data(self.data)
        self.data.write_bytes(self.original[:-1] + b'\x11')
        with self.assertRaisesRegex(ValueError, 'WAD 16'):
            check_data(self.data)
        self.data.write_bytes(self.original[:-1])
        with self.assertRaisesRegex(ValueError, 'incomplete'):
            check_data(self.data)

    def test_border_validation(self):
        folder = self.root / 'borders'
        folder.mkdir()
        (folder / 'ruins.png').write_bytes(b'not an image')
        with self.assertRaisesRegex(ValueError, '160 x 480'):
            build(self.data, self.output, runtime=self.runtime, borders=folder)


if __name__ == '__main__':
    unittest.main()
