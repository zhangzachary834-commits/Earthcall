#!/usr/bin/env python3
"""Opt-in coordinate study: additive seeds, never a game-state migration.

Ported and hardened for current-main schemas (.ecform/.json), rollback-safe
publication under TransferPolicy denials, and interactive study actions:
Publish study, View in 2D, View in 3D, and Edit note.

Origination:
- Initial bridge & laws: Codex / GPT-6 / Sixth-One Sun (2026-11-28)
- Current-main port (.ecform support, atomic commit/rollback, study controls):
  Antigravity / Gemini 4 Hydrogen / session 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from author_basic_material_color_picker import object_2d  # noqa: E402
from law_projections import any_object, snapshot, unverified
from law_transfers import cell  # noqa: E402
from home_swatch_trial import tool_document  # noqa: E402

AUTHOR = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga"
INJECTOR = ("Antigravity / Gemini 4 Hydrogen / 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13"
            " with Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-18")
OWNER = "chess-study-record"
RECORD = "chess-study-position"
PIECE_FIELDS = ("chessColor", "chessRole", "gridX", "gridY", "hasMoved", "onBoard")
STATE_FIELDS = ("turn", "selectedX", "selectedY", "selectionActive")
SOURCES = (("3d", "Chess", "state.chess"), ("2d", "Chess2D", "state.chess2d"))


def value(v):
    return {"t": "bool" if isinstance(v, bool) else "int" if isinstance(v, int)
            else "string", "v": v}


def set_value(path, v):
    return {"kind": 0, "path": path, "operand": value(v)}


def all_of(*children):
    return {"kind": 3, "children": list(children)}


def readable(path):
    return {"kind": 0, "path": path, "op": 0, "operandPath": path}


def identity(identifier):
    return {"kind": 8, "otherId": identifier}


def relation(a, b, kind):
    return {"entityA": a, "entityB": b, "type": kind, "directed": True,
            "weight": 1.0, "authors": [AUTHOR], "injected_by": INJECTOR}


def data_object(identifier, properties):
    return {"objectID": identifier, "shapeKind": 12, "shapeParams": [0.0] * 11,
            "x2D": -10000.0, "y2D": -10000.0,
            "authors": [AUTHOR], "injected_by": INJECTOR,
            "authoredProperties": {k: value(v) for k, v in {
                **properties, "authoring.person": AUTHOR, "authoring.firstMover": INJECTOR}.items()}}


def law(identifier, subject, condition, actions, *, event=None, continuous=False):
    return {"identifier": identifier, "authors": [AUTHOR], "injected_by": INJECTOR,
            "law": {"id": identifier, "name": identifier, "authors": [AUTHOR],
                    "authority": 0, "enabled": True, "activation": 1 if continuous else 0,
                    "scope": 1, "drives": False, "retrigger": 0, "targets": [subject],
                    "conditionModel": condition,
                    "actionModel": {"kind": 5, "children": actions}},
            "triggers": [event] if event else []}


def zone(identifier, objects, refs, relations):
    return {"identifier": identifier, "name": identifier, "owner": AUTHOR,
            "authors": [AUTHOR], "injected_by": INJECTOR,
            "parentZone": "", "scope": "Local", "qualities": {"ownerKind": "person"},
            "lawRefs": refs, "materials": [], "formationRelations": relations,
            "world": {"objects": objects}}


def source_schema(root):
    """Validate both concrete sources (reading .ecform first via tool_document)."""
    schemas = []
    pieces = None
    for _, zid, state_id in SOURCES:
        folder = root / "zones" / zid
        record = tool_document(folder)
        if record.get("identifier") != zid:
            raise ValueError(f"Wrong source identity: {folder}")
        objects = record["world"]["objects"]
        by_id = {o["objectID"]: o for o in objects}
        if len(by_id) != len(objects):
            raise ValueError(f"Duplicate source identifier in {zid}")
        ids = sorted(o["objectID"] for o in objects
                     if "chessRole" in o.get("authoredProperties", {}))
        if len(ids) != 32 or (pieces is not None and ids != pieces):
            raise ValueError("Study requires 32 explicitly corresponding piece identities in both sources")
        pieces = ids
        fields = []
        for p in STATE_FIELDS:
            v = by_id[state_id]["authoredProperties"][p]
            if v["t"] not in ("int", "bool"):
                raise ValueError(f"Unsupported source state predicate {zid}/{p}")
            fields.append((p, f"@{zid}.{state_id}.{p}", v["v"]))
        for index, pid in enumerate(ids):
            for p in PIECE_FIELDS:
                v = by_id[pid]["authoredProperties"][p]
                if v["t"] not in ("int", "bool"):
                    raise ValueError(f"Unsupported source piece predicate {zid}/{pid}/{p}")
                fields.append((f"p{index}.{p}", f"@{zid}.{pid}.{p}", v["v"]))
        schemas.append(fields)
    return pieces, schemas


def build(root):
    pieces, schemas = source_schema(root)
    fields = {key: False if isinstance(v, bool) else -1 for key, _, v in schemas[0]}
    metadata = {"ready": False, "revision": 0, "sourceZone": "", "note": ""}
    canonical = {**fields, **metadata,
                 "draftNote": "", "noteRequest": "",
                 "activeViewLane": "",
                 "scopeDescription": "Coordinates only; not a legal game position"}
    canonical.update({f"pieceIdentity.{i}": pid for i, pid in enumerate(pieces)})
    outputs = {}
    owner_relations = []
    for _, zid, _ in SOURCES:
        owner_relations.append(relation(RECORD, zid, "chess-study-can-observe"))

    # Interactive study controls inside chess-study-record (and triggers for First Mover navigation).
    owner_objs = [data_object(RECORD, canonical)]
    controls = [
        ("study-publish-3d", 40, 24, 150, 34, "Publish 3D study", {"studyAction": "publish-3d"}),
        ("study-publish-2d", 202, 24, 150, 34, "Publish 2D study", {"studyAction": "publish-2d"}),
        ("study-view-3d", 364, 24, 120, 34, "View in 3D", {"studyAction": "view-3d", "targetZone": "Chess"}),
        ("study-view-2d", 496, 24, 120, 34, "View in 2D", {"studyAction": "view-2d", "targetZone": "Chess2D"}),
        ("study-edit-note", 628, 24, 130, 34, "Edit note", {"studyAction": "edit-note"}),
    ]
    for cid, cx, cy, cw, ch, clabel, extra in controls:
        btn = object_2d(
            cid, cx, cy, cw, ch, "", clabel, color=(0.20, 0.34, 0.48), z=42,
            properties={
                **{k: value(v) for k, v in extra.items()},
                "authoring.person": value(AUTHOR),
                "authoring.firstMover": value(INJECTOR),
            },
        )
        btn["authors"] = [AUTHOR]
        btn["injected_by"] = INJECTOR
        owner_objs.append(btn)

    owner_laws = []
    # Publish buttons delegate cleanly to the requested lane adapter.
    for lane_id in ("3d", "2d"):
        btn_id = f"study-publish-{lane_id}"
        lid = f"chess-study-control-publish-{lane_id}"
        rec = law(
            lid, btn_id, identity(btn_id),
            [{"kind": 10, "eventType": f"chess-study-{lane_id}-requested",
              "publishSubject": f"chess-study-{lane_id}-adapter"}],
            event="object-clicked",
        )
        rec["law"]["scope"] = 0
        outputs[f"laws/{lid}/law.json"] = rec
        owner_laws.append(lid)

        view_btn = f"study-view-{lane_id}"
        view_target = "Chess" if lane_id == "3d" else "Chess2D"
        vlid = f"chess-study-control-view-{lane_id}"
        vrec = law(
            vlid, view_btn, identity(view_btn),
            [
                set_value(f"@{OWNER}.{RECORD}.activeViewLane", lane_id),
                {"kind": 10, "eventType": "presentation-requested", "publishObject": view_target},
            ],
            event="object-clicked",
        )
        vrec["law"]["scope"] = 0
        outputs[f"laws/{vlid}/law.json"] = vrec
        owner_laws.append(vlid)

    note_lid = "chess-study-control-edit-note"
    note_rec = law(
        note_lid, "study-edit-note", identity("study-edit-note"),
        # Request evidence alone. A later failed write can still leave this
        # ID, so a consumer must verify the result separately.
        [cell(f"@{OWNER}.{RECORD}.noteRequest", "@event.occurrenceId", "copy"),
         cell(f"@{OWNER}.{RECORD}.note", f"@{OWNER}.{RECORD}.draftNote", "copy")],
        event="object-clicked",
    )
    note_rec["law"]["scope"] = 0
    outputs[f"laws/{note_lid}/law.json"] = note_rec
    owner_laws.append(note_lid)

    outputs[f"zones/{OWNER}/zone.json"] = zone(OWNER, owner_objs, owner_laws, owner_relations)

    for (lane, zid, state_id), schema in zip(SOURCES, schemas):
        adapter_zone = f"chess-study-{lane}"
        adapter = f"chess-study-{lane}-adapter"
        artifact = f"chess-study-{lane}-artifact"
        canonical_path = lambda key: f"@{OWNER}.{RECORD}.{key}"
        artifact_path = lambda key: f"@{adapter_zone}.{artifact}.{key}"
        properties = {
            **{f"observed.{key}": default for key, default in fields.items()},
            **{f"shared.{key}": default for key, default in {**fields, **metadata}.items()},
            **{f"backup.{key}": default for key, default in fields.items()},
            "backup.ready": False,
            "backup.sourceZone": "",
            "status": "not-invoked",
        }
        other_state = next(state for _, other, state in SOURCES if other != zid)
        active_state = lambda name: any_object(identity(name))
        available = all_of(
            active_state(state_id),
            {"kind": 5, "children": [active_state(other_state)]},
            *(readable(src) for _, src, _ in schema),
            *(readable(canonical_path(key)) for key in {**fields, **metadata}),
        )
        subject = all_of(identity(adapter), {"kind": 2, "relationType": "chess-study-publishes-into", "otherId": RECORD})
        bindings = [cell(f"observed.{key}", src, "weak") for key, src, _ in schema]
        bindings += [cell(f"shared.{key}", canonical_path(key), "share") for key in {**fields, **metadata}]

        bind_id = f"chess-study-{lane}-bind"
        publish_id = f"chess-study-{lane}-publish"
        commit_id = f"chess-study-{lane}-commit"
        rollback_id = f"chess-study-{lane}-rollback"
        unavailable_id = f"chess-study-{lane}-unavailable"
        consume_id = f"chess-study-{lane}-consume"

        outputs[f"laws/{bind_id}/law.json"] = law(
            bind_id, adapter,
            all_of(subject, *(readable(canonical_path(key)) for key in {**fields, **metadata})),
            [cell(f"shared.{key}", canonical_path(key), "share") for key in {**fields, **metadata}] +
            [set_value("status", "record-bound")], event=f"chess-study-{lane}-bound")

        # Snapshot prior complete canonical record before writing observed fields,
        # then verify every field landed before committing revision + ready.
        snapshot_actions = (
            bindings
            + [cell(f"backup.{key}", f"shared.{key}", "copy") for key in fields]
            + [cell("backup.ready", "shared.ready", "copy"),
               cell("backup.sourceZone", "shared.sourceZone", "copy"),
               set_value("shared.ready", False)]
            + [cell(f"shared.{key}", f"observed.{key}", "copy") for key in fields]
            + [set_value("shared.sourceZone", zid),
               {"kind": 10, "eventType": f"chess-study-{lane}-verify", "publishSubject": adapter}]
        )
        outputs[f"laws/{publish_id}/law.json"] = law(
            publish_id, adapter, all_of(subject, available),
            snapshot_actions, event=f"chess-study-{lane}-requested")

        all_fields_match = all_of(
            *({"kind": 0, "path": f"shared.{key}", "op": 0, "operandPath": f"observed.{key}"}
              for key in fields),
            {"kind": 0, "path": "shared.sourceZone", "op": 0, "operand": value(zid)},
        )
        outputs[f"laws/{commit_id}/law.json"] = law(
            commit_id, adapter, all_of(subject, all_fields_match),
            [set_value("shared.ready", True),
             {"kind": 1, "path": "shared.revision", "operand": value(1)},
             set_value("status", "published-coordinate-snapshot"),
             {"kind": 10, "eventType": "chess-study-snapshot-published"}],
            event=f"chess-study-{lane}-verify")

        outputs[f"laws/{rollback_id}/law.json"] = law(
            rollback_id, adapter, all_of(subject, {"kind": 5, "children": [all_fields_match]}),
            [cell(f"shared.{key}", f"backup.{key}", "copy") for key in fields] +
            [cell("shared.ready", "backup.ready", "copy"),
             cell("shared.sourceZone", "backup.sourceZone", "copy"),
             set_value("status", "publication-denied-or-partial")],
            event=f"chess-study-{lane}-verify")

        outputs[f"laws/{unavailable_id}/law.json"] = law(
            unavailable_id, adapter, unverified(subject, evidence=available),
            [set_value("status", "source-or-record-unavailable")],
            event=f"chess-study-{lane}-requested")

        consumer_condition = all_of(
            subject,
            {"kind": 0, "path": canonical_path("ready"), "op": 0, "operand": value(True)},
            {"kind": 0, "path": canonical_path("revision"), "op": 1,
             "operandPath": artifact_path("revision")},
        )
        outputs[f"laws/{consume_id}/law.json"] = law(
            consume_id, adapter, consumer_condition,
            # Each lane can refuse independently. A blocked revision must not
            # leave new coordinates behind under the previous revision.
            [snapshot({**fields, **metadata}, artifact_path, canonical_path)],
            event="chess-study-snapshot-published")

        outputs[f"laws/{consume_id}/law.json"]["injected_by"] += (
            " / Codex GPT-6.3 Astra 01a1fc29-5539-7f12-bc32-783dde165cfc 2026-12-28 21:33 PST")
        relations = [relation(adapter, RECORD, "chess-study-publishes-into"),
                     relation(adapter, zid, "chess-study-observes-zone"),
                     relation(artifact, RECORD, "chess-study-artifact-of")]
        outputs[f"zones/{adapter_zone}/zone.json"] = zone(
            adapter_zone,
            [data_object(adapter, properties), data_object(artifact, {**fields, **metadata})],
            [bind_id, publish_id, commit_id, rollback_id, unavailable_id, consume_id],
            relations,
        )
    return outputs


def install(root):
    root = Path(root).expanduser().resolve()
    live = (Path.home() / "Library/Application Support/Earthcall").resolve()
    if root == live or live in root.parents:
        raise ValueError("This pass only installs into an explicitly isolated root; live data home refused")
    outputs = build(root)
    pending = []
    for relative, record in outputs.items():
        path = root / relative
        if not path.resolve().is_relative_to(root):
            raise ValueError(f"Output escapes isolated root through a symlink: {path}")
        for suffix in (".ecsave", ".ecform"):
            if path.with_suffix(suffix).exists():
                raise ValueError(f"Higher-priority identity exists; preserved without writing: {path.with_suffix(suffix)}")
        if path.exists():
            if json.loads(path.read_text()) != record:
                raise ValueError(f"Existing authored study identity differs; preserved without writing: {path}")
        else:
            pending.append((path, record))
    staged = []
    try:
        for path, record in pending:
            path.parent.mkdir(parents=True, exist_ok=True)
            data = json.dumps(record, indent=2, ensure_ascii=False) + "\n"
            fd, name = tempfile.mkstemp(prefix=".chess-study-", dir=path.parent)
            with os.fdopen(fd, "w") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            assert json.loads(Path(name).read_text()) == record
            staged.append((path, Path(name)))
        staged.sort(key=lambda pair: (pair[0].parts[-3] == "zones", str(pair[0])))
        for path, stage in staged:
            os.link(stage, path)
        return [str(path) for path, _ in staged]
    finally:
        for _, stage in staged:
            stage.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path, help="isolated save root containing both original Zone identities")
    args = parser.parse_args()
    changed = install(args.root)
    print(json.dumps({"created": changed, "authors": [AUTHOR], "injected_by": INJECTOR,
                      "original_games_modified": False}, indent=2))


if __name__ == "__main__":
    main()
