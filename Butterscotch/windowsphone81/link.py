from build import BUILD, LINK, VC, PHONE, SDK, ENV
import json
import subprocess

objects = []
for phase in ('engine', 'sdl'):
    objects += json.loads((BUILD / ('objects-' + phase + '.json')).read_text())
flags = ['/NOLOGO', '/MACHINE:ARM', '/SUBSYSTEM:WINDOWS,6.03', '/APPCONTAINER',
         '/DYNAMICBASE', '/NXCOMPAT', '/OPT:REF', '/OPT:ICF', '/INCREMENTAL:NO',
         '/WINMD:NO', '/MAP:' + str(BUILD / 'ButterscotchWP.map'), '/OUT:' + str(BUILD / 'ButterscotchWP.exe'),
         '/LIBPATH:' + str(VC / 'lib/store/arm'),
         '/LIBPATH:' + str(PHONE / 'lib/ARM'),
         '/LIBPATH:' + str(SDK / 'lib/winv6.3/um/arm'),
         'vccorlib.lib', 'msvcrt.lib', 'WindowsPhoneCore.lib', 'PhoneAppModelHost.lib',
         '/LIBPATH:' + str(BUILD.parent / 'tools/angle-win81/bin/Phone/ARM'),
         'libEGL.lib', 'runtimeobject.lib', 'd3d11.lib', 'dxgi.lib',
         'dxguid.lib', 'mmdevapi.lib', 'uuid.lib', 'ole32.lib']
rsp = BUILD / 'link.rsp'
rsp.write_text('\n'.join('"' + a + '"' for a in flags + objects))
result = subprocess.run([str(LINK), '@' + str(rsp)], env=ENV, capture_output=True, text=True, errors='replace')
(BUILD / 'link.log').write_text(result.stdout + result.stderr, encoding='utf-8')
print(result.stdout + result.stderr)
raise SystemExit(result.returncode)
