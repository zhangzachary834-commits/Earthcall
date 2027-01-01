"""Isolated Garden latency investigation; never builds or changes production objects.

Codex / GPT-6 / Sixth-One Sun / 01a2b435-2e2c-7761-922b-fa413e778fe6.
Copies selected translation units, adds inclusive timers, and relinks those copies
against the existing Release app objects. All room writes go to disposable copies.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shlex
import shutil
import statistics
import subprocess
import sys
import time

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'scripts'))
import garden_continuity as room
import garden_living_ink_walk as walk
import garden_radiance as radiance

OUT = REPO / 'scratch/capture-verification/sun-garden-latency-20261226'
SOURCE = REPO / 'scratch/capture-verification/latency-check-43/restored1'
HEADER = r'''
#pragma once
#include <chrono>
#include <map>
#include <string>
#include "json.hpp"
namespace SunTrace {
inline bool enabled=false;
struct Row { double total=0, peak=0; unsigned count=0; };
inline std::map<std::string,Row> rows;
inline std::map<std::string,nlohmann::json> programs;
struct Scope {
    std::string key; bool active;
    std::chrono::steady_clock::time_point start;
    explicit Scope(std::string k):key(std::move(k)),active(enabled) {
        if(active) start=std::chrono::steady_clock::now();
    }
    ~Scope() { if(active) {
        const double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count();
        auto& r=rows[key]; r.total+=ms; r.peak=std::max(r.peak,ms); ++r.count;
    }}
};
inline nlohmann::json take() {
    nlohmann::json out=nlohmann::json::object();
    for(const auto& [k,r]:rows) out[k]={{"ms",r.total},{"count",r.count},{"peak",r.peak}};
    rows.clear(); enabled=true; return out;
}
}
'''

def instrument(text, needle, label):
    assert text.count(needle) == 1, (needle, text.count(needle))
    start = text.index('{', text.index(needle)) + 1
    return text[:start] + '\n SunTrace::Scope sunScope(' + label + ');\n' + text[start:]

def build():
    host = OUT / 'host'
    host.mkdir(parents=True, exist_ok=True)
    (host / 'sun_trace.hpp').write_text(HEADER)
    sources = {
        'src/ZonesOfEarth/ZoneManager.cpp': [
            ('bool ZoneManager::switchTo(', '"zone.switch"'),
            ('bool ZoneManager::prepareZoneLawClosure(', '"zone.prepareLaws"'),
            ('bool ZoneManager::prepareZoneMaterialClosure(', '"zone.prepareMaterials"')],
        'src/ZonesOfEarth/ZoneNativePersistence.cpp': [
            ('bool ZoneManager::prepareZoneSave(', '"save.prepare"'),
            ('bool ZoneManager::persistZone(size_t', '"save.one"'),
            ('bool ZoneManager::persistZoneGroup(', '"save.group"')],
        'src/ZonesOfEarth/AuthorsOfLaw/Law.cpp': [
            ('std::shared_ptr<Law> Law::fromJson(', '"law.decode"'),
            ('std::vector<Law::ApplicationRecord> LawManager::tick()', '"law.tick"'),
            ('void ReteNetwork::refillAlphaMemory(', '"rete.refill"'),
            ('void LawManager::seedStateFacts(', '"law.seedFacts"'),
            ('void LawManager::refreshVocabularyIndex()', '"law.vocabulary"'),
            ('void LawManager::revalidateRelationStateFacts()', '"law.relations"'),
            ('void LawManager::syncProphetic()', '"law.prophetic"'),
            ('Law::ApplicationResult Law::applyToImpl(', '"apply:"+getIdentifier()'),
            ('void LawManager::add(const', '"law.add"'),
            ('bool LawManager::remove(', '"law.remove"'),
            ('void LawManager::compileConditionsToRete(', '"law.compileRete"')],
        'src/ConstructedBeing/Singular/Object/ObjectRender.cpp': [
            ('void Object::drawObject() const', '"object:"+getIdentifier()')],
        'src/Singularity/Core/EngineRender.cpp': [('void Engine::render()', '"engine.render"')],
        'src/Singularity/Core/EngineUpdate.cpp': [('void Engine::update(float', '"engine.update"')],
        'src/Singularity/Screen/WebGPU/WebGpuRenderer.cpp': [
            ('void WebGpuRenderer::drawImplicit(', '"renderer.implicit"'),
            ('void WebGpuRenderer::drawMesh(', '"renderer.mesh"'),
            ('void WebGpuRenderer::composeVolumes()', '"renderer.volumes"')],
        'src/Singularity/Storage/SaveSystem.cpp': [
            ('nlohmann::json readHomeIdentity(', '"io.readHome"'),
            ('nlohmann::json readZoneIdentity(', '"io.readZone"'),
            ('nlohmann::json readLawIdentity(', '"io.readLaw"'),
            ('nlohmann::json readMaterialIdentity(', '"io.readMaterial"'),
            ('bool writeHomeIdentity(', '"io.writeHome"'),
            ('bool writeZoneIdentity(', '"io.writeZone"'),
            ('bool writeLawIdentity(', '"io.writeLaw"'),
            ('bool writeMaterialIdentity(', '"io.writeMaterial"'),
            ('bool publishIdentityGroup(', '"io.publishGroup"')],
    }
    main = (REPO / 'scripts/garden_room_main.cpp').read_text()
    for needle, key in [('void finish(bool', 'session.finish'), ('void bind()', 'session.bind'),
                        ('void clear()', 'session.clear'), ('void settle()', 'session.settle')]:
        main = instrument(main, needle, json.dumps(key))
    main = main.replace('#include "../scratch/probes/garden_room_walk.hpp"', '#include "sun_hand.hpp"')
    (host / 'main.cpp').write_text(main)
    hand = (REPO / 'scratch/probes/garden_ink_hand.hpp').read_text()
    hand = hand.replace('} else if (verb == "read")', '} else if (verb == "profile") answer(SunTrace::take());\n else if (verb == "read")')
    assert hand.count('else if (verb == "read")') == 1
    hand = hand.replace('else if (verb == "read")', '''else if (verb == "programs") {
        Json out=Json::object();
        for (const auto& o:mgr.active().getOwnedObjects()) if(o) {
            auto it=SunTrace::programs.find(std::to_string(o->getMemoId()));
            if(it!=SunTrace::programs.end()) out[o->getIdentifier()]=it->second;
        }
        answer(out);
    } else if (verb == "read")''')
    hand = hand.replace('session.app.tick(.016f);', '{ SunTrace::Scope t("frame.appTick"); session.app.tick(.016f); }')
    hand = hand.replace('wgpuDevicePoll(target.gpu.device, true, nullptr);', '{ SunTrace::Scope t("frame.wait"); wgpuDevicePoll(target.gpu.device, true, nullptr); }')
    hand = hand.replace('input->observePending(s, reachable);', '{ SunTrace::Scope t("hand.observe"); input->observePending(s, reachable); }')
    hand = hand.replace('session.laws.tick();', '{ SunTrace::Scope t("hand.laws"); session.laws.tick(); }')
    (host / 'sun_hand.hpp').write_text(hand)
    flags_file = REPO / 'build/CMakeFiles/earthcall_webgpu.dir/flags.make'
    flags = dict(line.split(' = ', 1) for line in flags_file.read_text().splitlines() if ' = ' in line)
    cc = ['/usr/bin/c++', *(v for k in ('CXX_DEFINES', 'CXX_INCLUDES', 'CXX_FLAGS') for v in shlex.split(flags[k])),
          '-w', '-include', str(host / 'sun_trace.hpp'), '-I' + str(REPO / 'scratch/probes')]
    link = shlex.split((flags_file.parent / 'link.txt').read_text())
    with (host / 'build.log').open('w') as log:
        for name, hooks in sources.items():
            dst = host / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            text = (REPO / name).read_text()
            for needle, label in hooks:
                text = instrument(text, needle, label)
            if name.endswith('/ZoneManager.cpp'):
                text = text.replace('if (id.empty()) return nullptr;',
                    'SunTrace::Scope sunResolve("zone.resolveReference");\n        if (id.empty()) return nullptr;')
            if name.endswith('/ZoneNativePersistence.cpp'):
                text = text.replace('try { doc=ZoneStoreGraph::document(*zone,_zones); }',
                    'try { SunTrace::Scope t("save.serializeZoneGraph"); doc=ZoneStoreGraph::document(*zone,_zones); }')
            if name.endswith('/WebGpuRenderer.cpp'):
                needle = 'const float damping = prog->needsGradientStep ? 0.25f : 1.0f;'
                assert text.count(needle) == 1
                text = text.replace(needle, '''if (!SunTrace::programs.count(std::to_string(memoId))) {
                    SunTrace::programs[std::to_string(memoId)]={
                        {"wgslBytes",prog->wgsl.size()}, {"parameters",prog->params.size()},
                        {"gradientStep",prog->needsGradientStep},
                        {"analyticGradient",prog->wgsl.find("const kHasAnalyticGrad: bool = true;")!=std::string::npos}};
                }
                '''+needle)
            obj = dst.with_suffix('.o')
            stamp = dst.with_suffix('.input-sha256')
            digest = hashlib.sha256((HEADER + json.dumps(cc) + text).encode()).hexdigest()
            # Reuse only this probe's own object, including its header and flags.
            if not (obj.exists() and stamp.exists() and stamp.read_text() == digest):
                dst.write_text(text)
                print('compile', name, flush=True)
                subprocess.run([*cc, '-iquote', str((REPO / name).parent), '-c', str(dst), '-o', str(obj)],
                               stdout=log, stderr=subprocess.STDOUT, check=True)
                stamp.write_text(digest)
            ix, = [i for i, v in enumerate(link) if v.endswith('/' + name + '.o')]
            link[ix] = str(obj)
        obj = host / 'main.o'
        subprocess.run([*cc, '-iquote', str(REPO / 'scripts'), '-DGARDEN_ROOM_VERIFY', '-c', str(host/'main.cpp'), '-o', str(obj)], stdout=log, stderr=subprocess.STDOUT, check=True)
        ix, = [i for i, v in enumerate(link) if v.endswith('/src/entry.cpp.o')]
        link[ix] = str(obj)
        link[link.index('-o') + 1] = str(host / 'hand')
        subprocess.run(link, cwd=REPO / 'build', stdout=log, stderr=subprocess.STDOUT, check=True)
    print('built', host/'hand', flush=True)

def change_scene(data, variant):
    if variant == 'full':
        return
    for rel in ['homes/SwatchHouse/home.ecform', 'zones/PixelAtelier/zone.ecform']:
        path = data / rel
        doc = room.load(path)
        if variant in ('without-fields', 'without-scene'):
            doc['spatialFields'] = [x for x in doc.get('spatialFields', []) if not radiance.ours(x)]
        if variant == 'without-scene':
            doc['materials'] = [x for x in doc.get('materials', []) if not radiance.ours(x)]
            doc['world']['objects'] = [x for x in doc['world']['objects'] if not radiance.ours(x)]
        if variant.startswith('drop:') or variant.startswith('only:'):
            names = variant.split(':', 1)[1].split(',')
            doc['world']['objects'] = [x for x in doc['world']['objects'] if not radiance.ours(x) or
                ((x.get('objectID') in names) == variant.startswith('only:'))]
        if variant.startswith(('no-color:', 'no-env:', 'no-paint:')):
            kind, bearer = variant.split(':', 1)
            for mat in doc.get('materials', []):
                if mat.get('name') != bearer:
                    continue
                if kind in ('no-color', 'no-paint'): mat.pop('colorExpr', None)
                if kind in ('no-env', 'no-paint'): mat.pop('environmentResponseExpr', None)
        room.store(path, doc)

def stage_copy(variant, label):
    root = OUT / label
    if root.exists():
        raise RuntimeError('refusing to overwrite '+str(root))
    root.mkdir(parents=True)
    (root / 'saves').mkdir()
    (root / 'AGENTS.md').write_text('Disposable Sun latency probe only. No inhabited saves.\n')
    for name in ('src', 'imgui'):
        (root/name).symlink_to(REPO/name)
    before = room.inventory(SOURCE)
    shutil.copytree(SOURCE, root/'data')
    assert before == room.inventory(root/'data') == room.inventory(SOURCE)
    change_scene(root/'data', variant)
    return root, before

def run(variant, label, scene_only=False, target='both'):
    root, before = stage_copy(variant, label)
    rows = []
    with (root/'room.log').open('w') as log:
        h = walk.Hand(OUT/'host/hand', root, log)
        (root/'process.json').write_text(json.dumps({'pid':h.run.pid}))
        def record(label, work):
            h.ask('profile')
            start = time.perf_counter()
            value = work()
            elapsed = 1000*(time.perf_counter()-start)
            profile = h.ask('profile')
            row = dict(label=label, elapsed=elapsed, result=value, profile=profile)
            rows.append(row)
            (root/'measurements.json').write_text(json.dumps(rows, indent=2))
            print(json.dumps(dict(variant=variant, label=label, elapsed=round(elapsed,2),
                 result=value, top=sorted(((k,round(v['ms'],2)) for k,v in profile.items()), key=lambda x:-x[1])[:12])), flush=True)
        try:
            assert h.ask('zone') == 'SwatchHouse'
            if target != 'atelier':
                record('home-frames', lambda: h.ask('ticks'))
                record('home-warm', lambda: h.ask('ticks'))
                (root/'home-programs.json').write_text(json.dumps(h.ask('programs'),indent=2))
            if scene_only and target == 'home':
                return
            record('edit', lambda: h.click(176,80,settle=0))
            assert h.ask('zone') == 'PixelAtelier'
            record('atelier-frames', lambda: h.ask('ticks'))
            record('atelier-warm', lambda: h.ask('ticks'))
            (root/'atelier-programs.json').write_text(json.dumps(h.ask('programs'),indent=2))
            if scene_only:
                return
            for i, (x,y) in enumerate([(110,177),(110,218)]*3):
                prior_brush = h.value('@PixelAtelier.atelier-artwork.brush')
                record('swatch-'+str(i), lambda x=x,y=y: h.click(x,y,settle=0))
                brush = h.value('@PixelAtelier.atelier-artwork.brush')
                assert i == 0 or brush != prior_brush, 'alternating swatch did not change brush'
            for i in range(6):
                prior = h.value('@PixelAtelier.atelier-artwork.canvas')['astDefinition']['pieces']
                ink = h.value('@PixelAtelier.atelier-artwork.brush')['astDefinition']['pieces'][0]['mathNode']
                record('pixel-'+str(i), lambda i=i: h.click(220+28*i,142,settle=0))
                after = h.value('@PixelAtelier.atelier-artwork.canvas')['astDefinition']['pieces']
                assert len(prior) == len(after) and after[i]['mathNode'] == ink
                assert all(a == b for j,(a,b) in enumerate(zip(prior,after)) if j != i), 'unrelated cell changed'
            (root/'input-verification.json').write_text(json.dumps(dict(alternating_swatches=5,exact_cell_writes=6,other_pieces_preserved=True),indent=2))
            record('save-home', lambda: h.click(1140,610,settle=0))
            assert h.ask('zone') == 'SwatchHouse'
            record('home-after-save', lambda: h.ask('ticks'))
            record('reopen', lambda: h.click(176,80,settle=0))
            for i in range(2):
                record('save-home-'+str(i+2), lambda: h.click(1140,610,settle=0))
                record('edit-'+str(i+2), lambda: h.click(176,80,settle=0))
        finally:
            h.close()
            assert room.inventory(SOURCE) == before, 'snapshot changed'
    assert room.inventory(SOURCE) == before, 'snapshot changed'

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['build', 'run', 'scene'])
    parser.add_argument('variant', nargs='?', default='full')
    parser.add_argument('label', nargs='?', default='full-1')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.command == 'build': build()
    else: run(args.variant, args.label, args.command == 'scene')
