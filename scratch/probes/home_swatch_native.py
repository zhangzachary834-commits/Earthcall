"""After building earthcall_webgpu in build/, run a disposable native Home swatch walk.

Adapted from Sixth-One's Shape Garden probe. Codex / GPT-6.3 Astra /
01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:45 PST
"""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

repo = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(repo / "scripts"))
from home_swatch_trial import add_tool, seed, INJECTOR


def main():
    build = repo / "build"
    target = build / "CMakeFiles/earthcall_webgpu.dir"
    stage = Path(tempfile.mkdtemp(prefix="home-swatch-native-")).resolve()
    print(stage, flush=True)
    (stage / "AGENTS.md").write_text("Isolated native rendering probe. No inhabited saves.\n")
    for name in ("src", "imgui"):
        (stage / name).symlink_to(repo / name, target_is_directory=True)
    flags = dict(line.split(" = ", 1) for line in (target / "flags.make").read_text().splitlines()
                 if " = " in line)
    obj = stage / "probe.o"
    exe = stage / "probe"
    with (stage / "build.log").open("w") as log:
        subprocess.run(["/usr/bin/c++", *shlex.split(flags["CXX_DEFINES"]),
                        *shlex.split(flags["CXX_INCLUDES"]), "-I" + str(repo / "tests"),
                        *shlex.split(flags["CXX_FLAGS"]), "-c", str(Path(__file__).with_suffix(".cpp")),
                        "-o", str(obj)], check=True, stdout=log, stderr=subprocess.STDOUT)
        link = shlex.split((target / "link.txt").read_text())
        link[next(i for i, arg in enumerate(link) if arg.endswith("/src/entry.cpp.o"))] = str(obj)
        link[link.index("-o") + 1] = str(exe)
        subprocess.run(link, cwd=build, check=True, stdout=log, stderr=subprocess.STDOUT)

    run(stage, exe, baseline=True)
    run(stage, exe, baseline=False)
    print(stage / "report")


def run(stage, exe, *, baseline):
    data = stage / ("baseline" if baseline else "data")
    seed(data)
    add_tool(repo / "saves", data, "BasicPixelChanger", baseline=baseline)
    add_tool(repo / "examples/law_line_shape_garden_bundle", data, "ShapeGarden", baseline=baseline)
    (data / ".home-swatch-trial").touch()
    (data / "data-home.json").write_text(json.dumps(dict(schema=1, injected_by=INJECTOR)))
    (data / "persons").mkdir()
    (data / "persons/Zach.json").write_text(json.dumps(dict(
        displayName="Zach", soulName="Zach", position=[0, 0, 6], velocity=[0, 0, 0],
        body=dict(shape="humanoid", height=1.8), injected_by=INJECTOR)))
    env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
    for phase in (["baseline"] if baseline else ["first", "return"]):
        with (stage / (phase + ".log")).open("w") as log:
            subprocess.run([str(exe),phase], env=dict(env, EARTHCALL_DATA=str(data)), cwd=stage,
                           check=True, timeout=60, stdout=log, stderr=subprocess.STDOUT)


if __name__ == "__main__":
    main()
