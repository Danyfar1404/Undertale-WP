"""Local, SDK-free APPX packager. AGPL-3.0; see LICENSE and CREDITS.md.

Uses an already compiled ARM runner. Does not download or patch game files.
Run without arguments for a GUI, or --data PATH --output PATH for the CLI.
"""
from pathlib import Path
import argparse
import base64
import hashlib
import json
import os
import struct
import sys
import tempfile
import threading
import xml.etree.ElementTree as ET
import zipfile
from signing import create_certificate, load_certificate, sign_package

BASE = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent
BLOCK_NS = 'http://schemas.microsoft.com/appx/2010/blockmap'
CONTENT_NS = 'http://schemas.openxmlformats.org/package/2006/content-types'


def check_data(data):
    """Conservative gate: this Phone build has only been tested with WAD 16."""
    with data.open('rb') as f:
        head = f.read(8)
        if len(head) != 8 or head[:4] != b'FORM':
            raise ValueError('Select a GameMaker data.win file (FORM header required).')
        total = data.stat().st_size
        if struct.unpack('<I', head[4:])[0] != total - 8:
            raise ValueError('The data.win file is incomplete or has an invalid FORM size.')
        found = False
        while f.tell() < total:
            h = f.read(8)
            if len(h) != 8:
                raise ValueError('Truncated GameMaker chunk header.')
            tag, length = struct.unpack('<4sI', h)
            end = f.tell() + length
            if end > total:
                raise ValueError('Truncated GameMaker chunk.')
            if tag == b'GEN8':
                version = f.read(2)
                if len(version) != 2 or version[1] != 16:
                    raise ValueError('This experimental Phone build requires GameMaker WAD 16. Newer Undertale editions are not verified.')
                found = True
            f.seek(end)
        if not found:
            raise ValueError('GEN8 metadata is missing.')
    # Legacy preparation added a GML overlay. Native controls now own this UI.
    if b'obj_wp_controls\0' in data.read_bytes():
        raise ValueError('Use the original PC data.win, not a previous Phone touch-patched file.')


def payload_files(data, audio, runtime, borders=None):
    check_data(data)
    required = json.loads((runtime / 'required-audio.json').read_text(encoding='utf-8'))
    missing = [n for n in required if not (audio / n).is_file()]
    if missing:
        raise ValueError('Missing original OGG files: ' + ', '.join(missing[:6]) +
                         (' ...' if len(missing) > 6 else '') + '\nChoose the PC game installation folder for audio.')
    files = {p.relative_to(runtime / 'template').as_posix(): p
             for p in (runtime / 'template').rglob('*') if p.is_file()}
    for name in ('ButterscotchWP.exe', 'libEGL.dll', 'libGLESv2.dll', 'AppxManifest.xml'):
        if name not in files:
            raise ValueError('Incomplete runtime: ' + name)
    files['gamedata/data.win'] = data
    for name in required:
        files['gamedata/' + name] = audio / name
    if (audio / 'credits.txt').is_file():
        files['gamedata/credits.txt'] = audio / 'credits.txt'
    if borders:
        for name in ('ruins', 'snowdin', 'waterfall', 'hotland', 'castle', 'truelab'):
            p = borders / (name + '.png')
            if p.is_file():
                with p.open('rb') as f:
                    h = f.read(24)
                if len(h) != 24 or h[:8] != b'\x89PNG\r\n\x1a\n' or struct.unpack('>II', h[16:24]) != (160, 480):
                    raise ValueError('Optional borders must be 160 x 480 PNG files: ' + p.name)
                files['gamedata/wp/borders/' + p.name] = p
    return files


def write_appx(files, output):
    """APPX stored ZIP: SHA-256 per 64 KiB block; no SDK executable needed.

    Stored entries omit Block.Size, as required by the APPX block-map schema.
    Writing to a seekable file avoids ZIP data descriptors. ASCII package paths
    give exact LfhSize = 30 + filename bytes, with no local extra field.
    """
    if output.exists():
        raise FileExistsError('Output already exists. Choose a new filename: ' + str(output))
    if any(not n.isascii() or '\\' in n or '..' in Path(n).parts for n in files):
        raise ValueError('Invalid package path.')
    blockmap = ET.Element('BlockMap', xmlns=BLOCK_NS,
                          HashMethod='http://www.w3.org/2001/04/xmlenc#sha256')
    types = ET.Element('Types', xmlns=CONTENT_NS)
    mime = {'exe': 'application/x-msdownload', 'dll': 'application/x-msdownload',
            'png': 'image/png', 'txt': 'text/plain', 'xml': 'application/vnd.ms-appx.manifest+xml'}
    for ext in sorted({Path(n).suffix[1:] for n in files}):
        ET.SubElement(types, 'Default', Extension=ext, ContentType=mime.get(ext, 'application/octet-stream'))
    ET.SubElement(types, 'Override', PartName='/AppxBlockMap.xml', ContentType='application/vnd.ms-appx.blockmap+xml')
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix='undertale-', suffix='.partial', dir=output.parent)
    os.close(fd)
    tmp = Path(name)
    def info(n):
        zi = zipfile.ZipInfo(n, (2026, 12, 14, 0, 0, 0))
        zi.create_system = 0
        zi.external_attr = 0x20
        zi.compress_type = zipfile.ZIP_STORED
        return zi
    try:
        with zipfile.ZipFile(tmp, 'w', allowZip64=False) as z:
            for n, path in sorted(files.items()):
                entry = ET.SubElement(blockmap, 'File', Name=n.replace('/', '\\'),
                                      Size=str(path.stat().st_size), LfhSize=str(30 + len(n.encode('ascii'))))
                with path.open('rb') as source, z.open(info(n), 'w') as dest:
                    while True:
                        block = source.read(65536)
                        if not block:
                            break
                        dest.write(block)
                        ET.SubElement(entry, 'Block', Hash=base64.b64encode(hashlib.sha256(block).digest()).decode('ascii'))
            z.writestr(info('AppxBlockMap.xml'), ET.tostring(blockmap, encoding='utf-8', xml_declaration=True))
            z.writestr(info('[Content_Types].xml'), ET.tostring(types, encoding='utf-8', xml_declaration=True))
        verify_appx(tmp)
        # Do not overwrite an existing output, including concurrent builders.
        with output.open('xb') as dest, tmp.open('rb') as source:
            import shutil
            shutil.copyfileobj(source, dest)
    finally:
        tmp.unlink(missing_ok=True)
    return output


def verify_appx(path, signed=False):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP integrity check failed.')
        if not signed and 'AppxSignature.p7x' in z.namelist():
            raise ValueError('SDK output must remain unsigned.')
        root = ET.fromstring(z.read('AppxBlockMap.xml'))
        for f in root.findall('{%s}File' % BLOCK_NS):
            n = f.attrib['Name'].replace('\\', '/')
            data = z.read(n)
            if len(data) != int(f.attrib['Size']):
                raise ValueError('APPX size mismatch: ' + n)
            blocks = f.findall('{%s}Block' % BLOCK_NS)
            if len(blocks) != (len(data) + 65535) // 65536:
                raise ValueError('APPX block count mismatch: ' + n)
            for i, block in enumerate(blocks):
                actual = hashlib.sha256(data[i * 65536:(i + 1) * 65536]).digest()
                if actual != base64.b64decode(block.attrib['Hash']):
                    raise ValueError('APPX hash mismatch: ' + n)
    return True


def build(data, output, audio=None, runtime=None, borders=None):
    data, output = Path(data).resolve(), Path(output).resolve()
    runtime = Path(runtime) if runtime else BASE / 'runtime'
    audio = Path(audio) if audio else data.parent
    return write_appx(payload_files(data, audio, runtime, Path(borders) if borders else None), output)


def signed_paths(output):
    output = Path(output)
    stem = output.stem[:-4] if output.stem.lower().endswith('_sdk') else output.stem
    signed = output.with_name(stem + '_Signed.appx')
    return signed, signed.with_suffix('.cer')


def build_signed(data, output, pfx, password, create=False, audio=None, runtime=None, borders=None):
    """Return unsigned APPX, signed APPX and public CER; retain the private PFX."""
    runtime = Path(runtime) if runtime else BASE / 'runtime'
    files = payload_files(Path(data), Path(audio) if audio else Path(data).parent,
                          runtime, Path(borders) if borders else None)
    identity = ET.parse(files['AppxManifest.xml']).getroot().find('{http://schemas.microsoft.com/appx/2010/manifest}Identity')
    subject = identity.attrib['Publisher']
    output = Path(output).resolve()
    signed, cer = signed_paths(output)
    if output.exists() or signed.exists():
        raise FileExistsError('Choose a new output filename; existing APPX files are preserved.')
    if create:
        create_certificate(pfx, password, subject)
    key, cert, chain = load_certificate(pfx, password, subject)
    # Validate the public output before making the potentially large package.
    from cryptography.hazmat.primitives import serialization
    if cer.exists() and cer.read_bytes() != cert.public_bytes(serialization.Encoding.DER):
        raise FileExistsError('A different public certificate already exists: ' + str(cer))
    write_appx(files, output)
    try:
        sign_package(output, signed, pfx, password, cer)
        verify_appx(signed, signed=True)
    except Exception as exc:
        raise RuntimeError('Signing failed. The unsigned APPX is preserved at: ' + str(output) + '\n' + str(exc)) from exc
    return output, signed, cer


def gui():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox
    root = tk.Tk()
    root.title('Undertale WP - APPX Builder 1.1')
    root.geometry('790x660')
    root.configure(bg='#151515')
    root.resizable(False, False)
    lang = tk.StringVar(value='English')
    data, audio, borders = tk.StringVar(), tk.StringVar(), tk.StringVar()
    status = tk.StringVar()
    sign_enabled = tk.BooleanVar(value=True)
    preferences = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'UndertaleWPBuilder'
    settings_file = preferences / 'builder-settings.json'
    saved = {}
    try:
        saved = json.loads(settings_file.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        pass
    default_pfx = str(preferences / 'signing/signing.pfx')
    pfx = tk.StringVar(value=saved.get('pfx', default_pfx))
    mode = tk.StringVar(value='Use existing / Usar existente' if Path(pfx.get()).is_file() else 'Create new / Crear nuevo')
    password, confirmation = tk.StringVar(), tk.StringVar()
    busy = False
    def tr(en, es):
        return es if lang.get() == 'Espanol' else en
    tk.Label(root, text='UNDERTALE / WINDOWS PHONE', bg='#151515', fg='#50aaff', font=('Segoe UI', 22)).pack(anchor='w', padx=24, pady=(20, 8))
    ttk.Combobox(root, textvariable=lang, values=('English', 'Espanol'), state='readonly', width=12).place(x=630, y=68)
    tk.Label(root, text='data.win + original OGG files / archivos originales', bg='#151515', fg='white', font=('Segoe UI', 12)).pack(anchor='w', padx=24, pady=14)
    def row(label, variable, callback):
        frame = tk.Frame(root, bg='#151515')
        frame.pack(fill='x', padx=24, pady=7)
        tk.Label(frame, text=label, width=16, anchor='w', bg='#151515', fg='#dddddd').pack(side='left')
        tk.Entry(frame, textvariable=variable, width=62).pack(side='left', padx=5)
        tk.Button(frame, text='...', command=callback).pack(side='left')
    def choose_data():
        p = filedialog.askopenfilename(title=tr('Select your PC data.win', 'Elige el data.win de PC'), filetypes=[('GameMaker data', '*.win *.wim'), ('All files', '*.*')])
        if p:
            data.set(p)
            audio.set(str(Path(p).parent))
    row('Game / Juego', data, choose_data)
    row('OGG folder', audio, lambda: audio.set(filedialog.askdirectory() or audio.get()))
    row('Borders (optional)', borders, lambda: borders.set(filedialog.askdirectory() or borders.get()))
    tk.Checkbutton(root, text='Also sign for phone installation / Firmar para instalar desde el celular', variable=sign_enabled,
                   bg='#151515', fg='white', selectcolor='#151515', activebackground='#151515', activeforeground='white').pack(anchor='w', padx=24, pady=(14, 4))
    ttk.Combobox(root, textvariable=mode, values=('Create new / Crear nuevo', 'Use existing / Usar existente'), state='readonly', width=32).pack(anchor='w', padx=24, pady=4)
    def choose_pfx():
        creating = mode.get().startswith('Create')
        if creating:
            chosen = filedialog.asksaveasfilename(title=tr('Save private certificate', 'Guardar certificado privado'), defaultextension='.pfx', initialfile='signing.pfx', filetypes=[('Private certificate', '*.pfx')])
        else:
            chosen = filedialog.askopenfilename(title=tr('Select private certificate', 'Elegir certificado privado'), filetypes=[('Private certificate', '*.pfx')])
        if chosen:
            pfx.set(chosen)
    row('PFX certificate', pfx, choose_pfx)
    frame = tk.Frame(root, bg='#151515')
    frame.pack(fill='x', padx=24, pady=7)
    tk.Label(frame, text='Password / Clave', bg='#151515', fg='white', width=16, anchor='w').pack(side='left')
    tk.Entry(frame, textvariable=password, show='*', width=25).pack(side='left', padx=5)
    tk.Label(frame, text='Confirm (new PFX)', bg='#151515', fg='white').pack(side='left', padx=5)
    tk.Entry(frame, textvariable=confirmation, show='*', width=25).pack(side='left')
    tk.Label(root, text='New password: 4+ characters. Keep the PFX private; share only the CER.\nClave nueva: minimo 4 caracteres. Conserva el PFX; comparte solo el CER.', bg='#151515', fg='#aaaaaa', justify='left').pack(anchor='w', padx=24, pady=8)
    tk.Label(root, text='No game files included / Sin archivos del juego incluidos', bg='#151515', fg='#aaaaaa').pack(anchor='w', padx=24, pady=4)
    def finish(path=None, error=None):
        nonlocal busy
        busy = False
        button.configure(state='normal')
        if error:
            status.set(tr('Build failed.', 'No se pudo crear.'))
            messagebox.showerror('APPX Builder', str(error))
        else:
            if isinstance(path, tuple):
                status.set(str(path[1]))
                password.set('');confirmation.set('')
                mode.set('Use existing / Usar existente')
                try:
                    preferences.mkdir(parents=True, exist_ok=True)
                    settings_file.write_text(json.dumps({'pfx': pfx.get()}), encoding='utf-8')
                except OSError:
                    pass
                messagebox.showinfo('APPX Builder', tr('Created: unsigned APPX, signed APPX and public CER.\nInstall the CER on the phone, then the Signed APPX.\nUse the unsigned APPX for SDK deployment.', 'Creados: APPX sin firma, APPX firmado y CER publico.\nInstala el CER en el celular y luego el APPX Signed.\nUsa el APPX sin firma para desplegar con el SDK.'))
            else:
                status.set(str(path))
                messagebox.showinfo('APPX Builder', tr('Unsigned APPX created and verified for SDK deployment.', 'APPX sin firma creado y verificado para instalar con el SDK.'))
    def start():
        nonlocal busy
        if busy:
            return
        if not data.get():
            choose_data()
            if not data.get():
                return
        signing = sign_enabled.get()
        creating = mode.get().startswith('Create')
        secret = password.get()
        if signing:
            if not pfx.get():
                choose_pfx()
                if not pfx.get():
                    return
            if creating and (len(secret)<4 or secret!=confirmation.get()):
                messagebox.showerror('APPX Builder', tr('Enter matching passwords with at least 4 characters.', 'Escribe dos claves iguales de al menos 4 caracteres.'))
                return
        target = filedialog.asksaveasfilename(defaultextension='.appx', initialfile='Undertale_WP81_SDK.appx', filetypes=[('APPX', '*.appx')])
        if not target:
            return
        if Path(target).exists():
            messagebox.showerror('APPX Builder', tr('Choose a new filename; existing files are preserved.', 'Elige un nombre nuevo; se conservan los archivos existentes.'))
            return
        args = (data.get(), target, audio.get() or None, None, borders.get() or None)
        certificate_path = pfx.get()
        busy = True
        button.configure(state='disabled')
        status.set(tr('Building and checking APPX...', 'Creando y verificando APPX...'))
        def worker():
            try:
                if signing:
                    path = build_signed(args[0], args[1], certificate_path, secret, creating, args[2], args[3], args[4])
                else:
                    path = build(*args)
                root.after(0, lambda: finish(path=path))
            except Exception as exc:
                root.after(0, lambda error=exc: finish(error=error))
        threading.Thread(target=worker, daemon=True).start()
    button = tk.Button(root, text='Create APPX / Crear APPX', command=start, bg='#0078d7', fg='white', relief='flat', font=('Segoe UI', 14), padx=20, pady=10)
    button.pack(anchor='w', padx=24)
    tk.Label(root, textvariable=status, bg='#151515', fg='#aaaaaa', wraplength=680, justify='left').pack(anchor='w', padx=24, pady=10)
    root.mainloop()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--version', action='version', version='Undertale WP Builder 1.1 / runner 0.2.2 / Windows native signing')
    p.add_argument('--data', type=Path)
    p.add_argument('--audio', type=Path)
    p.add_argument('--borders', type=Path)
    p.add_argument('--output', type=Path)
    p.add_argument('--runtime', type=Path)
    p.add_argument('--sign', action='store_true', help='Also create a signed APPX and public CER (password prompted privately).')
    p.add_argument('--pfx', type=Path, help='Existing or new local private certificate.')
    p.add_argument('--create-certificate', action='store_true', help='Create a new PFX; existing certificates are never overwritten.')
    p.add_argument('--password-stdin', action='store_true', help='Read the signing password once from stdin instead of an interactive prompt.')
    args = p.parse_args()
    if args.data or args.output:
        if not args.data or not args.output:
            p.error('--data and --output are both required')
        try:
            if args.sign:
                if not args.pfx:
                    p.error('--sign requires --pfx')
                from getpass import getpass
                secret = sys.stdin.buffer.readline().rstrip(b'\r\n').decode('utf-8') if args.password_stdin else getpass('Certificate password: ')
                if args.create_certificate and not args.password_stdin and secret != getpass('Confirm password: '):
                    raise ValueError('Passwords do not match.')
                for output in build_signed(args.data, args.output, args.pfx, secret, args.create_certificate, args.audio, args.runtime, args.borders):
                    print(output)
            else:
                if args.pfx or args.create_certificate or args.password_stdin:
                    p.error('--pfx, --create-certificate and --password-stdin require --sign')
                print(build(args.data, args.output, args.audio, args.runtime, args.borders))
        except Exception as exc:
            print(str(exc), file=sys.stderr)
            sys.exit(1)
    else:
        gui()
