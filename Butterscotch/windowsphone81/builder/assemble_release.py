"""Developer-only assembly of public archives; excludes all user game files."""
from pathlib import Path
import difflib
import hashlib
import json
import shutil
import sys
import zipfile
import importlib.metadata

REPO = Path(__file__).resolve().parents[2]
ROOT = REPO.parent
OUT = ROOT / 'public-release'
BUILDER = OUT / 'builder'
BUILD = ROOT / 'build-wp81'
PYTHON = Path(sys.base_prefix)
RELEASE = '022_Signing'


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main():
    OUT.mkdir(exist_ok=True)
    template = BUILDER / 'runtime/template'
    template.mkdir(parents=True, exist_ok=True)
    stage = BUILD / 'package'
    for name in ('ButterscotchWP.exe', 'libEGL.dll', 'libGLESv2.dll', 'AppxManifest.xml'):
        copy(stage / name, template / name)
    for p in (stage / 'Assets').glob('*.png'):
        copy(p, template / 'Assets' / p.name)
    audio_names = sorted(p.name for p in (stage / 'gamedata').glob('*.ogg'))
    assert len(audio_names) == 212
    (BUILDER / 'runtime/required-audio.json').write_text(json.dumps(audio_names, indent=2), encoding='utf-8')
    copy(REPO / 'windowsphone81/builder/README.md', BUILDER / 'README.md')
    copy(REPO / 'windowsphone81/CREDITS.md', BUILDER / 'CREDITS.md')
    copy(REPO / 'LICENSE', BUILDER / 'LICENSE')
    copy(REPO / 'windowsphone81/builder/builder.py', BUILDER / 'builder.py')
    for name in ('signing.py', 'requirements.txt', 'verify_signed.ps1'):
        copy(REPO / 'windowsphone81/builder' / name, BUILDER / name)
    licenses = BUILDER / 'licenses'
    for src, name in (
        (ROOT / 'tools/sdl/SDL2-2.0.8/COPYING.txt', 'SDL.txt'),
        (ROOT / 'tools/angle-win81/LICENSE', 'ANGLE.txt'),
        (ROOT / 'tools/angle-win81/AUTHORS', 'ANGLE-AUTHORS.txt'),
        (ROOT / 'tools/angle-win81/CONTRIBUTORS', 'ANGLE-CONTRIBUTORS.txt'),
        (REPO / 'windowsphone81/assets/font/LICENSE.txt', 'Selawik-OFL.txt'),
        (REPO / 'src/default_font/OFL.txt', 'JetBrainsMono-OFL.txt'),
        (REPO / 'vendor/bzip2/LICENSE', 'bzip2.txt'),
        (REPO / 'vendor/miniz/LICENSE', 'miniz.txt'),
        (REPO / 'vendor/glad/LICENSE', 'glad.txt'),
        (PYTHON / 'LICENSE.txt', 'Python.txt'),
        (ROOT / 'tools/pyinstaller/pyinstaller-6.22.3.dist-info/licenses/COPYING.txt', 'PyInstaller.txt'),
        (ROOT / 'tools/pyinstaller/pyinstaller_hooks_contrib-2026.11.dist-info/licenses/LICENSE', 'PyInstaller-hooks.txt'),
    ):
        copy(src, licenses / name)
    # These single-file libraries carry their complete notices within the file.
    for relative in ('vendor/miniaudio/miniaudio.h', 'vendor/stb/image/stb_image.h',
                     'vendor/stb/vorbis/stb_vorbis.c', 'vendor/stb/ds/stb_ds.h',
                     'vendor/md5/md5.c', 'vendor/sha1/sha1.c', 'vendor/base64/base64.c',
                     'compat/stdio/printf.c'):
        copy(REPO / relative, licenses / 'source-notices' / relative)
    tk_notices = list((PYTHON / 'tcl').rglob('license.terms'))
    if not tk_notices:
        raise RuntimeError('Tcl/Tk license notices not found')
    for p in tk_notices:
        copy(p, licenses / 'TclTk' / p.relative_to(PYTHON / 'tcl'))
    for p in (REPO / 'windowsphone81/builder/licenses').glob('*'):
        copy(p, licenses / p.name)
    for dist in (ROOT / 'tools/builder-python').glob('*.dist-info'):
        for p in (dist / 'licenses').rglob('*'):
            if p.is_file():
                copy(p, licenses / dist.name / p.relative_to(dist / 'licenses'))
        for p in (dist / 'sboms').glob('*.json'):
            copy(p, licenses / dist.name / 'sboms' / p.name)
    for package in ('typing_extensions', 'bcrypt'):
        dist = importlib.metadata.distribution(package)
        for p in dist.files:
            if 'license' in str(p).lower():
                copy(dist.locate_file(p), licenses / (package + '-' + dist.version) / Path(p).name)
    copy(REPO / 'LICENSE', template / 'LICENSE.txt')
    copy(REPO / 'windowsphone81/CREDITS.md', template / 'CREDITS.txt')
    notices = []
    for p in sorted(licenses.glob('*.txt')):
        if p.name.startswith(('Python', 'PyInstaller', 'OpenSSL')):
            continue # Desktop builder dependencies, not Phone runner dependencies.
        notices.append('\n==== ' + p.name + ' ====\n' + p.read_text(encoding='utf-8', errors='replace'))
    for relative in ('vendor/miniaudio/miniaudio.h', 'vendor/stb/image/stb_image.h',
                     'vendor/stb/vorbis/stb_vorbis.c', 'vendor/stb/ds/stb_ds.h'):
        text = (REPO / relative).read_text(encoding='utf-8')
        start = max(text.rfind('ALTERNATIVE A'), text.rfind('ALTERNATIVE 1'))
        if start < 0:
            raise RuntimeError('License marker not found: ' + relative)
        notices.append('\n==== ' + relative + ' ====\n' + text[start:])
    for relative in ('vendor/md5/md5.c', 'vendor/sha1/sha1.c', 'vendor/base64/base64.c', 'compat/stdio/printf.c'):
        text = (REPO / relative).read_text(encoding='utf-8')
        # All initial comments include their complete license; MD5 has two.
        end = text.find('#include')
        notices.append('\n==== ' + relative + ' ====\n' + text[:end])
    (template / 'THIRD_PARTY_NOTICES.txt').write_text('\n'.join(notices), encoding='utf-8')
    # Modified SDL source and a patch against the pristine downloaded archive.
    sdl = ROOT / 'tools/sdl/SDL2-2.0.8'
    patch = []
    with zipfile.ZipFile(ROOT / 'tools/sdl2.zip') as original:
        for name in original.namelist():
            rel = Path(name)
            if rel.parts[0] != 'SDL2-2.0.8' or name.endswith('/'):
                continue
            p = sdl.joinpath(*rel.parts[1:])
            if p.is_file() and original.read(name) != p.read_bytes():
                a = original.read(name).decode('utf-8')
                b = p.read_text(encoding='utf-8')
                patch.extend(difflib.unified_diff(a.splitlines(True), b.splitlines(True),
                    fromfile='a/' + '/'.join(rel.parts[1:]), tofile='b/' + '/'.join(rel.parts[1:])))
    (REPO / 'windowsphone81/sdl-phone.patch').write_text(''.join(patch), encoding='utf-8')
    source = OUT / ('UndertaleWP_' + RELEASE + '_Source.zip')
    forbidden = {'.win', '.wim', '.ogg', '.appx', '.pfx', '.cer', '.dmp', '.obj', '.pdb', '.log', '.dll', '.exe', '.lib', '.a', '.pyc'}
    skip_dirs = {'.git', '__pycache__', '.vs', '.gradle', '.cxx', 'node_modules'}
    def add_tree(z, base, prefix):
        for p in sorted(base.rglob('*')):
            rel = p.relative_to(base)
            if not p.is_file() or any(n in skip_dirs for n in rel.parts) or p.suffix.lower() in forbidden:
                continue
            if base == REPO and rel.as_posix().startswith('windowsphone81/assets/borders/') and p.suffix.lower() == '.png':
                continue
            z.write(p, prefix + '/' + rel.as_posix())
    with zipfile.ZipFile(source, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        add_tree(z, REPO, 'Butterscotch')
        add_tree(z, sdl, 'tools/sdl/SDL2-2.0.8')
        add_tree(z, ROOT / 'tools/angle-win81/Include', 'tools/angle-win81/Include')
        for n in ('LICENSE', 'AUTHORS', 'CONTRIBUTORS', 'ANGLE.githash.txt', 'ANGLE.WindowsStore.win81.nuspec'):
            z.write(ROOT / 'tools/angle-win81' / n, 'tools/angle-win81/' + n)
        with zipfile.ZipFile(ROOT / 'tools/angle-source.zip') as angle:
            for name in angle.namelist():
                if name.endswith('/'):
                    continue
                rel = '/'.join(name.split('/')[1:])
                if Path(rel).suffix.lower() not in forbidden and '.git' not in Path(rel).parts:
                    z.writestr('tools/angle-source/' + rel, angle.read(name))
        for name in ('remote_iso.py', 'extract_toolchain_iso.py', 'fetch_toolchain.py'):
            z.write(ROOT / 'tools' / name, 'tools/' + name)
        add_tree(z, ROOT / 'tools/signing-sources', 'tools/signing-sources')
        z.write(ROOT / 'PrepareTouchControls.csx', 'historical/PrepareTouchControls.csx')
        z.write(REPO / 'windowsphone81/PUBLIC_SOURCE.md', 'README.md')
        z.write(REPO / 'windowsphone81/CREDITS.md', 'CREDITS.md')
    copy(source, BUILDER / source.name)
    # Public runtime must be empty of game data, music and console art.
    for p in template.rglob('*'):
        if p.is_file():
            rel = p.relative_to(template).as_posix()
            assert rel in {'ButterscotchWP.exe', 'libEGL.dll', 'libGLESv2.dll', 'AppxManifest.xml', 'LICENSE.txt', 'CREDITS.txt', 'THIRD_PARTY_NOTICES.txt'} or rel.startswith('Assets/')
    assert (BUILDER / 'UndertaleWPBuilder.exe').is_file()
    archive = OUT / ('UndertaleWP_' + RELEASE + '_Builder.zip')
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(BUILDER.rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts:
                if p.suffix.lower() == '.zip' and p.name != source.name:
                    continue
                z.write(p, 'UndertaleWPBuilder/' + p.relative_to(BUILDER).as_posix())
    reports = []
    for p in (source, archive):
        with zipfile.ZipFile(p) as z:
            assert z.testzip() is None
            for n in z.namelist():
                assert Path(n).suffix.lower() not in {'.win', '.wim', '.ogg', '.pfx', '.cer', '.dmp', '.appx'}
        reports.append({'file': p.name, 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
    (OUT / 'public-release-verification.json').write_text(json.dumps(reports, indent=2), encoding='utf-8')
    print(json.dumps(reports, indent=2))


if __name__ == '__main__':
    main()
