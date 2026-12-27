"""Compile an isolated native picker witness from the built production app.
Codex / GPT-6 / 01a2b46a-b608-7d02-8ce3-8ea91a63df7d / 2026-12-26.
No inhabited saves, launcher changes, installation or human identity keys.
"""
import json
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import hashlib
import argparse
from datetime import datetime, timezone

root=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser(description=__doc__)
mode=parser.add_mutually_exclusive_group()
mode.add_argument('--eyelet',action='store_true',help='Also test Carbon’s eyelet, decorative slit and delayed plate')
mode.add_argument('--hold',action='store_true',help='Keep the isolated native ring open for a Person after verification')
args=parser.parse_args()
build=root/'build'
stage=Path(tempfile.mkdtemp(prefix='earthcall-interaction-region-'))
for name in ('src','imgui'):
    (stage/name).symlink_to(root/name,target_is_directory=True)
(stage/'AGENTS.md').write_text('Disposable native picker first seed.\n')
flags={}
for line in (build/'CMakeFiles/earthcall_webgpu.dir/flags.make').read_text().splitlines():
    if ' = ' in line:
        key,value=line.split(' = ',1);flags[key]=shlex.split(value)
obj=stage/'probe.o'
subprocess.run(['/usr/bin/c++',*flags['CXX_DEFINES'],*flags['CXX_INCLUDES'],*flags['CXX_FLAGS'],
    '-x','objective-c++','-c',str(root/'scratch/probes/interaction_region_native.cpp'),'-o',str(obj)],check=True)
link=shlex.split((build/'CMakeFiles/earthcall_webgpu.dir/link.txt').read_text())
link[next(i for i,v in enumerate(link) if v.endswith('/src/entry.cpp.o'))]=str(obj)
link[link.index('-o')+1]=str(stage/'probe')
subprocess.run(link,cwd=build,check=True)
env={k:v for k,v in os.environ.items() if not k.startswith('EARTHCALL_')}
env['EARTHCALL_DATA']=str(stage/'data')
env['EARTHCALL_TERMINAL_HISTORY']=str(stage/'history.txt')
print('Native evidence:',stage,flush=True)
with (stage/'native.log').open('w') as log:
    result=subprocess.run([str(stage/'probe'),str(root),*(['--hold'] if args.hold else ['--eyelet'] if args.eyelet else [])],cwd=stage,env=env,stdout=log,stderr=subprocess.STDOUT)
if (stage/'result.json').exists():
    evidence=json.loads((stage/'result.json').read_text())
    evidence.update(capturedAt=datetime.now(timezone.utc).isoformat(),
        head=subprocess.check_output(['git','-c','core.fsmonitor=false','rev-parse','HEAD'],cwd=root,text=True).strip(),
        sources={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
            root/'src/Singularity/Input/Interaction/InteractionChannel.cpp',
            root/'src/Singularity/Input/Interaction/InteractionChannel.hpp',
            root/'scratch/probes/interaction_region_native.cpp',root/'tests/support/interaction_region_fixture.hpp']})
    (stage/'result.json').write_text(json.dumps(evidence,indent=2)+'\n')
print('\n'.join(line for line in (stage/'native.log').read_text().splitlines() if line.startswith(('PASS','FAIL','COST','Native region'))))
raise SystemExit(result.returncode)
