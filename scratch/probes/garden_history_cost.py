"""macOS test-only, with the WebGPU target already built. No inhabited saves."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

repo = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo/"scripts"))
import garden_room

def main():
    build = repo/"build"
    target = build/"CMakeFiles/earthcall_webgpu.dir"
    flags = dict(line.split(" = ",1) for line in (target/"flags.make").read_text().splitlines() if " = " in line)
    with tempfile.TemporaryDirectory(dir=repo/"scratch/capture-verification") as tmp:
        stage = Path(tmp)
        obj = stage/"probe.o"
        exe = stage/"probe"
        compiler = ["/usr/bin/c++", *shlex.split(flags["CXX_DEFINES"]),
                    *shlex.split(flags["CXX_INCLUDES"]), *shlex.split(flags["CXX_FLAGS"])]
        subprocess.run([*compiler,"-c",Path(__file__).resolve().with_suffix(".cpp"),"-o",obj],cwd=build,check=True)
        link = shlex.split((target/"link.txt").read_text())
        link[next(i for i,arg in enumerate(link) if arg.endswith("/src/entry.cpp.o"))] = obj
        link[link.index("-o")+1] = exe
        subprocess.run(link,cwd=build,check=True)
        # --populated compares one live field and four full snapshots.
        # The serialized originals are identical before choosing storage.
        populated = "--populated" in sys.argv
        for version in ((10,10.1) if populated else (9,10)):
            root=stage/str(version)
            garden_room.seed(root,atelier=True,exhibition=True,pair=True,gallery=True,
                             collection=True,pinning=True,coherent=True,compact=version>=10,deferred=version>10)
            zone=json.loads((root/"zones/PixelAtelier/zone.json").read_bytes())
            sheet,=(o for o in zone["world"]["objects"] if o["objectID"]=="atelier-sheet")
            props=sheet["authoredProperties"]
            fields=[props["canvas"]]+[props[k+s] for k in ("undo","redo") for s in ("","2","3","4")]
            if populated:
                canonical=subprocess.check_output([exe,"--canonical"],input=json.dumps(fields[0]).encode(),
                                                  cwd=stage).decode()
                fields[0]=json.loads(canonical)
                for n in range(1,5):
                    fields[n] = fields[0] if version==10 else dict(
                        t="string", v=canonical)
            data=json.dumps(fields,separators=(",",":")).encode()
            print("version",version,"compact JSON field array bytes",len(data),flush=True)
            for _ in range(3):
                subprocess.run([exe],input=data,cwd=stage,check=True)

if __name__=="__main__":
    main()
