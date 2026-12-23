"""Build and run the isolated native WebGPU probe for Atelier v2.
Antigravity / Gemini Helium / session 2d5c1371-3a61-42a8-a353-152d8a2614a0 / 2026-12-22.
"""
from pathlib import Path
import os, shlex, subprocess, tempfile, shutil

root = Path(__file__).resolve().parents[2]
build = root / "build"
stage = Path(tempfile.mkdtemp(prefix="earthcall-atelier-v2-"))
(stage / "AGENTS.md").write_text("Isolated Atelier v2 fixture.\n")
for name in ("src", "imgui"):
    (stage / name).symlink_to(root / name, target_is_directory=True)

flags = {}
for line in (build / "CMakeFiles/earthcall_webgpu.dir/flags.make").read_text().splitlines():
    if " = " in line:
        name, value = line.split(" = ", 1)
        flags[name] = shlex.split(value)

obj = stage / "probe.o"
subprocess.run(
    [
        "/usr/bin/c++",
        *flags["CXX_DEFINES"],
        *flags["CXX_INCLUDES"],
        *flags["CXX_FLAGS"],
        "-c",
        str(root / "scratch/probes/law_line_canvas_v2_probe.cpp"),
        "-o",
        str(obj),
    ],
    check=True,
)
link = shlex.split((build / "CMakeFiles/earthcall_webgpu.dir/link.txt").read_text())
link[next(i for i, x in enumerate(link) if x.endswith("/src/entry.cpp.o"))] = str(obj)
link[link.index("-o") + 1] = str(stage / "probe")
subprocess.run(link, cwd=build, check=True)
print("Native witness directory:", stage, flush=True)

env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
env["EARTHCALL_TERMINAL_HISTORY"] = str(stage / "history.txt")
env["EARTHCALL_DATA"] = str(stage / "saves")
subprocess.run([str(stage / "probe"), str(root)], cwd=stage, env=env, check=True)

report = root / "scratch/verification/atelier-v2-2026-12-22"
report.mkdir(parents=True, exist_ok=True)
for name in ("v2-blank.png", "v2-sym.png", "v2-light-grid.png"):
    shutil.copy2(stage / name, report / name)
print("Retained captures:", report)
