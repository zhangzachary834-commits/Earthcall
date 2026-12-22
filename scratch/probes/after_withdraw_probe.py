#!/usr/bin/env python3
"""Does a withdrawn Garden Room offer keep carrying new strokes to Home?

Observation only: it asserts no expected answer, because what "Withdraw offer"
owes the painter is Zach's to author. Patches a copy of the Garden Room walk
with one extra phase, seeds a fresh throwaway room, then offers, hangs,
withdraws, keeps painting, and compares Home's wall before and after.
Never opens an inhabited room and edits no repository file.

Needs an up-to-date build/earthcall_webgpu and a desktop GPU session:
    python3 -B scratch/probes/after_withdraw_probe.py

Claude Code / Claude Opus 5.6 / session 88900045-e544-4b83-a591-edf282c1f547 / 2026-12-21
"""
import os, shlex, shutil, subprocess, sys, tempfile
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
PHASE = r'''    // SCRATCH PROBE (Claude Opus 5.6, 2026-12-21): does a withdrawn offer keep carrying new strokes?
    if (phase=="after-withdraw") {
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto& exhibit=*Session::target("atelier-exhibit");
        auto& desk=*studio.formation().findMemberByIdentifier("atelier-artwork");
        auto original=[&]() -> Singular& {
            for (auto& obj:studio.getOwnedObjects())
                if (obj && obj->hasDynamicProperty("isPainting") && read(*obj,"page")==PropertyValue(4.)) return *obj;
            throw std::runtime_error("no page four");
        };
        require(read(desk,"offeredKey")==PropertyValue(std::string{}),"offer must already be withdrawn");
        require(read(exhibit,"pin")==PropertyValue(std::string("live")),"pin must be the live one");
        const auto before=read(exhibit,"canvas");
        capture("wall-before");
        click(176,80);
        for (int i=0;i<4 && !(read(desk,"page")==PropertyValue(4.));++i) click(945,217);
        require(read(desk,"page")==PropertyValue(4.),"on the withdrawn painting");
        capture("easel-after-withdraw");
        for (int i=2;i<14;++i) { click(210+28*i,142+28*i); click(210+28*(15-i),142+28*i); }
        require(read(desk,"offeredKey")==PropertyValue(std::string{}),"still withdrawn while painting");
        capture("easel-painted");
        click(1140,610);
        require(read(desk,"offeredKey")==PropertyValue(std::string{}),"still withdrawn at Home");
        capture("wall-after");
        const auto after=read(exhibit,"canvas");
        std::cerr<<"RESULT wall_value_changed="<<!(after==before)
                 <<" wall_equals_original="<<(after==read(original(),"canvas"))
                 <<" same_cell="<<(exhibit.getPropertyCell("canvas")==original().getPropertyCell("canvas"))
                 <<" weak="<<(exhibit.getPropertyCellMode("canvas")==CellOwnershipMode::Weak)<<std::endl;
        return;
    }
'''
ANCHOR = '    if (phase.rfind("live-",0)==0) {\n'

def main():
    parent = REPO/"scratch/capture-verification"
    parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix="after-withdraw-", dir=parent))
    tree, run = stage/"tree", stage/"run"
    for d in (tree/"scripts", tree/"scratch/probes", run/"saves"): d.mkdir(parents=True)
    for n in ("garden_room_main.cpp", "checkpoint_occurrence.hpp"): shutil.copy(REPO/"scripts"/n, tree/"scripts")
    for h in (REPO/"scratch/probes").glob("*.hpp"): shutil.copy(h, tree/"scratch/probes")
    walk = tree/"scratch/probes/garden_room_walk.hpp"
    text = walk.read_text()
    if text.count(ANCHOR) != 1: raise SystemExit("The walk changed. Re-anchor the phase.")
    walk.write_text(text.replace(ANCHOR, PHASE+ANCHOR))
    # The same isolation markers make_substage() writes, so the host's guard still runs.
    (run/"AGENTS.md").write_text("Isolated Garden Room sub-trial. No inhabited saves.\n")
    for n in ("src", "imgui"): (run/n).symlink_to(REPO/n, target_is_directory=True)

    build = REPO/"build"; target = build/"CMakeFiles/earthcall_webgpu.dir"
    flags = dict(l.split(" = ", 1) for l in (target/"flags.make").read_text().splitlines() if " = " in l)
    cc = ["/usr/bin/c++", *(a for k in ("CXX_DEFINES", "CXX_INCLUDES", "CXX_FLAGS") for a in shlex.split(flags[k]))]
    storage = "src/Singularity/Storage/SaveSystem.cpp"
    link = shlex.split((target/"link.txt").read_text())
    with (stage/"build.log").open("w") as log:
        def go(c): subprocess.run(c, cwd=build, check=True, stdout=log, stderr=log)
        go([*cc, "-DGARDEN_ROOM_VERIFY", "-c", str(tree/"scripts/garden_room_main.cpp"), "-o", str(stage/"walk.o")])
        go([*cc, "-DEARTHCALL_TEST_PUBLICATION_BOUNDARY", "-c", str(REPO/storage), "-o", str(stage/"storage.o")])
        for end, obj in (("/src/entry.cpp.o", "walk.o"), ("/"+storage+".o", "storage.o")):
            link[next(i for i, a in enumerate(link) if a.endswith(end))] = str(stage/obj)
        link[link.index("-o")+1] = str(stage/"walk")
        go(link)
    sys.path.insert(0, str(REPO/"scripts"))
    import garden_room
    garden_room.seed(run/"data", source=None, **dict.fromkeys(("atelier","exhibition","pair","gallery","collection",
        "pinning","coherent","compact","deferred","archived","discovery","live"), True))
    env = {k: v for k, v in os.environ.items() if not k.startswith("EARTHCALL_")}
    env["EARTHCALL_DATA"] = str(run/"data")
    for phase in ("live-create", "live-reopen", "after-withdraw"):
        path = stage/(phase+".log")
        with path.open("w") as log:
            code = subprocess.run([str(stage/"walk"), phase], cwd=run, env=env, stdout=log, stderr=log, timeout=200).returncode
        if code: raise SystemExit(f"{phase} exited {code}. See {path}")
    print(*(l for l in path.read_text().splitlines() if l.startswith("RESULT")), sep="\n")
    print("Captures", run)

if __name__ == "__main__": main()
