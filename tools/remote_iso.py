"""Read selected official ISO files with verified HTTP range requests."""
import io
import sys
import urllib.request
from collections import OrderedDict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'pylibs'))
import pycdlib

URL = 'https://download.microsoft.com/download/A/A/D/AAD1AA11-FF9A-4B3C-8601-054E89260B78/vs2013.5_ce_enu.iso'

class RemoteISO(io.RawIOBase):
    def __init__(self):
        self.pos = 0
        self.length = 5115258880
        self.cache = OrderedDict()
        self.block = 1024 * 1024
        self.transferred = 0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, offset, whence=0):
        self.pos = offset if whence == 0 else (self.pos if whence == 1 else self.length) + offset
        if self.pos < 0: raise ValueError('negative seek')
        return self.pos
    def read(self, size=-1):
        if size < 0: size = self.length - self.pos
        size = min(size, self.length - self.pos)
        result = bytearray()
        while size > 0:
            index, within = divmod(self.pos, self.block)
            if index not in self.cache:
                start = index * self.block
                end = min(start + self.block, self.length) - 1
                req = urllib.request.Request(URL, headers={'Range': f'bytes={start}-{end}'})
                with urllib.request.urlopen(req, timeout=60) as response:
                    if response.status != 206:
                        raise RuntimeError('Server did not honor the byte range; refusing full ISO download')
                    data = response.read()
                    if len(data) != end - start + 1:
                        raise RuntimeError('Invalid range length')
                self.cache[index] = data
                self.transferred += len(data)
                if len(self.cache) > 128: self.cache.popitem(last=False)
            data = self.cache[index]
            count = min(size, len(data) - within)
            result.extend(data[within:within + count])
            self.pos += count
            size -= count
        return bytes(result)

if __name__ == '__main__':
    remote = RemoteISO()
    image = pycdlib.PyCdlib()
    image.open_fp(remote)
    print('UDF:', image.has_udf(), 'Joliet:', image.has_joliet(), flush=True)
    kwargs = {'iso_path': '/packages/vc_compilerCore86'}
    for child in image.list_children(**kwargs):
        print(child.file_identifier().decode('utf-8', errors='replace'), flush=True)
    print('Transferred bytes:', remote.transferred)
