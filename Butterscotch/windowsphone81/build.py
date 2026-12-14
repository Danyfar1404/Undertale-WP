"""Experimental native ARM build using a privately extracted v120 toolchain.

No system installation or registry changes. Paths can be overridden below.
"""
from pathlib import Path
import concurrent.futures
import json
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT.parent / 'tools'
VC = TOOLS / 'toolchain/Program Files/Microsoft Visual Studio 12.0/VC'
PHONE = TOOLS / 'toolchain/Windows Phone Kits/8.1'
PHONE_INSTALLED = Path(r'C:\Program Files (x86)\Windows Phone Kits\8.1')
SDK = Path(r'C:\Program Files (x86)\Windows Kits\8.1')
SDL = TOOLS / 'sdl/SDL2-2.0.8'
ANGLE = TOOLS / 'angle-win81'
BUILD = ROOT.parent / 'build-wp81'
BUILD.mkdir(exist_ok=True)
HEADER_STAMP = max(p.stat().st_mtime for root in (ROOT / 'src', ROOT / 'vendor') for p in root.rglob('*.h'))
CC = VC / 'bin/x86_arm/cl.exe'
LINK = VC / 'bin/x86_arm/link.exe'
ENV = dict(os.environ)
ENV['PATH'] = str(VC / 'bin') + ';' + ENV['PATH']

INCLUDES = [VC / 'include', PHONE / 'Include', PHONE_INSTALLED / 'Include',
            PHONE / 'Include/abi', PHONE / 'Include/mincore', PHONE / 'Include/minwin',
            PHONE / 'Include/WinRT', PHONE / 'Include/wrl',
            SDK / 'Include/shared', SDK / 'Include/um', SDK / 'Include/winrt',
            SDL / 'include', ANGLE / 'Include']
INCLUDES += [ROOT / p for p in ('src', 'src/gl', 'src/gl_common', 'src/image',
    'src/default_font', 'src/video', 'src/audio/miniaudio', 'vendor/stb/ds', 'vendor/stb/image',
    'vendor/stb/vorbis', 'vendor/md5', 'vendor/sha1', 'vendor/base64',
    'vendor/bzip2', 'vendor/miniz', 'vendor/miniaudio', 'vendor/glad/include',
    'compat/stdbool', 'compat/stdint', 'compat/stdio')]
DEFINES = ['WINAPI_FAMILY=WINAPI_FAMILY_PHONE_APP', '_WIN32_WINNT=0x0603',
    'WINVER=0x0603', 'NTDDI_VERSION=0x06030000', 'WIN32_LEAN_AND_MEAN', 'NOMINMAX',
    '_CRT_SECURE_NO_WARNINGS', 'NDEBUG', 'PLATFORM_WINPHONE81', 'USE_SDL2',
    'ENABLE_WAD16', 'ENABLE_MODERN_GL', 'USE_MINIAUDIO', 'USE_STB_IMGDEC',
    'NO_STRINGS_H', 'NO_STRCASECMP', 'NO_STRTOK_R', 'NO_SNPRINTF',
    'MINIZ_NO_ARCHIVE_APIS', 'MINIZ_NO_STDIO', 'SDL_BUILDING_WINRT=1',
    'BUTTERSCOTCH_COMMIT_HASH="windowsphone81"', 'BUTTERSCOTCH_COMMIT_DATE="experimental"',
    'MA_NO_DEVICE_IO', 'UNICODE', '_UNICODE', 'TLS_OUT_OF_INDEXES=0xFFFFFFFF']
FLAGS = ['/nologo', '/c', '/O2', '/Z7', '/MD', '/GS', '/EHsc', '/FIstdlib.h']
FLAGS += ['/I' + str(p) for p in INCLUDES if p.exists()]
FLAGS += ['/D' + d for d in DEFINES]

def compile_one(job):
    source, cx = job
    rel = str(source.relative_to(ROOT)) if source.is_relative_to(ROOT) else str(source.relative_to(TOOLS))
    obj = BUILD / 'obj' / (rel.replace('\\', '_').replace('/', '_') + '.obj')
    obj.parent.mkdir(exist_ok=True)
    if obj.exists() and obj.stat().st_mtime > max(source.stat().st_mtime, Path(__file__).stat().st_mtime, HEADER_STAMP):
        return obj, ''
    flags = list(FLAGS)
    if cx:
        flags += ['/TP', '/ZW', '/AI' + str(VC / 'vcpackages')]
        for metadata in ('Windows.winmd', 'platform.winmd'):
            paths = list(PHONE_INSTALLED.rglob(metadata)) if metadata == 'Windows.winmd' else []
            if not paths: paths = list((TOOLS / 'toolchain').rglob(metadata))
            if paths: flags += ['/FU' + str(paths[0]), '/AI' + str(paths[0].parent)]
    elif source.suffix == '.cpp' or source.is_relative_to(ROOT):
        flags += ['/TP']
    else:
        flags += ['/TC', '/Dinline=__inline']
    if source.is_relative_to(SDL):
        flags += ['/D_CRT_STDIO_LEGACY_WIDE_SPECIFIERS']
    rsp = obj.with_suffix('.rsp')
    rsp.write_text('\n'.join('"' + a.replace('"', '\\"') + '"' for a in flags + ['/Fo' + str(obj), str(source)]))
    result = subprocess.run([str(CC), '@' + str(rsp)], env=ENV, capture_output=True, text=True, errors='replace')
    log = obj.with_suffix('.log')
    log.write_text(result.stdout + result.stderr, encoding='utf-8')
    if result.returncode:
        return None, rel + '\n' + (result.stdout + result.stderr)[-7000:]
    return obj, ''

def engine_sources():
    files = list((ROOT / 'src').glob('*.c'))
    for p in ('src/gl', 'src/gl_common', 'src/image', 'src/default_font', 'src/audio/miniaudio'):
        files += list((ROOT / p).glob('*.c'))
    files += [ROOT / p for p in ('src/backends/sdl2.c', 'src/winphone81/main.c',
        'src/winphone81/touch.c', 'src/winphone81/options.c', 'src/cli/stb_impl.c', 'src/physics/physics.c',
        'src/physics/disabled/physics_disabled.c', 'src/video/null_video.c',
        'vendor/md5/md5.c', 'vendor/sha1/sha1.c', 'vendor/base64/base64.c',
        'vendor/glad/src/glad.c', 'vendor/miniz/miniz.c',
        'vendor/miniz/miniz_tdef.c', 'vendor/miniz/miniz_tinfl.c', 'compat/stdio/printf.c')]
    files += list((ROOT / 'vendor/bzip2').glob('*.c'))
    return [(p, False) for p in files] + [(ROOT / 'src/winphone81/diagnostics.cpp', True), (ROOT / 'src/winphone81/present.cpp', True)]

def sdl_sources():
    tree = ET.parse(SDL / 'VisualC-WinRT/WinPhone81_VS2013/SDL-WinPhone81.vcxproj')
    ns = {'m': 'http://schemas.microsoft.com/developer/msbuild/2003'}
    files = []
    for item in tree.findall('.//m:ClCompile', ns):
        path = item.get('Include')
        if path:
            source = (SDL / 'VisualC-WinRT/WinPhone81_VS2013' / path).resolve()
            files.append((source, source.suffix == '.cpp'))
    # Native entrypoint for CoreApplication (the engine provides SDL_main).
    files.append((SDL / 'src/main/winrt/SDL_winrt_main_NonXAML.cpp', True))
    return files

if __name__ == '__main__':
    phase = sys.argv[1] if len(sys.argv) > 1 else 'all'
    jobs = engine_sources() if phase == 'engine' else sdl_sources() if phase == 'sdl' else engine_sources() + sdl_sources()
    errors, objects = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for obj, error in pool.map(compile_one, jobs):
            if error: errors.append(error)
            else: objects.append(str(obj))
    (BUILD / ('objects-' + phase + '.json')).write_text(json.dumps(objects, indent=2))
    (BUILD / ('errors-' + phase + '.log')).write_text('\n\n'.join(errors), encoding='utf-8')
    print('Compiled:', len(objects), 'Failed:', len(errors), flush=True)
    for error in errors[:5]: print(error, flush=True)
    sys.exit(bool(errors))
