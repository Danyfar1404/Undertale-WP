from build import ROOT, BUILD, VC, SDK, FLAGS, ENV
from pathlib import Path
import subprocess
target=BUILD/'options-test'
target.mkdir(exist_ok=True)
(ROOT.parent/'device-debug/options-test').mkdir(exist_ok=True)
flags=[f for f in FLAGS if not f.startswith('/DWINAPI_FAMILY=') and 'windows phone kits' not in f.lower()]
args=flags+['/TP','/UNDEBUG','/Fo'+target.as_posix()+'/',
    str(ROOT/'src/winphone81/touch.c'),str(ROOT/'windowsphone81/test_options.cpp'),str(ROOT/'compat/stdio/printf.c')]
rsp=target/'compile.rsp'
rsp.write_text('\n'.join('"'+a.replace('"','\\"')+'"' for a in args))
subprocess.run([str(VC/'bin/cl.exe'),'@'+str(rsp)],env=ENV,check=True)
link=['/NOLOGO','/OUT:'+str(target/'test_options.exe'),'/LIBPATH:'+str(VC/'lib'),
    '/LIBPATH:'+str(SDK/'lib/winv6.3/um/x86')]+[str(target/n) for n in ('touch.obj','test_options.obj','printf.obj')]
subprocess.run([str(VC/'bin/link.exe')]+link,env=ENV,check=True)
subprocess.run([str(target/'test_options.exe')],env=ENV,check=True)
