"""Disposable regression fixtures. No user room is opened by these tests."""
from pathlib import Path
import fcntl
import sys
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
import garden_continuity as bridge
import garden_room as room


class Continuity(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source=Path(tmp.name).resolve()/"v17/data"
        self.dest=self.source.parents[1]/"v19/data"
        self.source.parent.mkdir()
        self.dest.parent.mkdir()
        self.lock=self.source.parent/".lock"
        self.lock.touch()
        room.seed(self.source,atelier=True,exhibition=True,pair=True,gallery=True,collection=True,
                  pinning=True,coherent=True,compact=True,deferred=True,archived=True,
                  discovery=True,live=True,rotation=True,providers=True,scoped=True,
                  catalogs=True,projections=True)
        for path in (bridge.HOME,Path("zones/PixelAtelier/zone.ecform")):
            seed=(self.source/path).with_suffix(".json")
            bridge.store(self.source/path,bridge.load(seed))
            seed.unlink()

    def transfer(self,verify=room.verify_history):
        bridge.fork(self.source,self.dest,room.seed,room.sw.AUTHOR,verify)

    def test_identity_history_and_no_repeat(self):
        name=bridge.law_file("room-stamp")
        law=bridge.load(self.source/name)
        law["law"]["applicationLog"]=[{"retained":True}]
        bridge.store(self.source/name,law)
        before=bridge.inventory(self.source)
        self.transfer()
        self.assertEqual(before,bridge.inventory(self.source))
        self.assertEqual(bridge.stamp(self.source),bridge.stamp(self.dest))
        after=bridge.load(self.dest/name)["law"]
        self.assertEqual(after["applicationLog"],law["law"]["applicationLog"])
        self.assertEqual(after["actionModel"]["children"][-1]["path"],"targetRotation")
        home=bridge.load(self.dest/bridge.HOME)
        self.assertTrue(set(bridge.NOTICES).issubset(home["lawRefs"]))
        saved=bridge.inventory(self.dest)
        with self.assertRaises(ValueError):
            self.transfer()
        self.assertEqual(saved,bridge.inventory(self.dest))

    def test_checked_only_patches_search_and_preserves_edition(self):
        self.transfer()
        (self.dest.parent/".lock").touch()
        target = self.dest.parents[1]/"v20/data"
        target.parent.mkdir()
        before = bridge.inventory(self.dest)
        def upgrade():
            bridge.fork(self.dest, target, room.seed, room.sw.AUTHOR, room.verify_history, checked=True)
        upgrade()
        self.assertEqual(before, bridge.inventory(self.dest))
        self.assertEqual(bridge.stamp(self.dest), bridge.stamp(target))
        after = bridge.inventory(target)
        self.assertEqual(before.keys(), after.keys())
        self.assertEqual({key for key in before if before[key] != after[key]},
                         {bridge.HOME, Path("garden-room.json"), bridge.law_file("room-solid-search")})
        with self.assertRaises(ValueError):
            upgrade()
        self.assertEqual(after, bridge.inventory(target))

    def test_distinct_preserves_local_accounting_and_changes_only_manifest(self):
        self.transfer()
        (self.dest.parent/".lock").touch()
        checked = self.dest.parents[1]/"v20/data"
        target = self.dest.parents[1]/"v21/data"
        checked.parent.mkdir()
        target.parent.mkdir()
        bridge.fork(self.dest,checked,room.seed,room.sw.AUTHOR,room.verify_history,checked=True)
        (checked.parent/".lock").touch()

        def upgrade():
            bridge.fork(checked,target,room.seed,room.sw.AUTHOR,room.verify_history,distinct=True)

        path = checked/bridge.MANIFEST
        original = path.read_bytes()
        doc = bridge.load(path)
        account, = (r for r in doc["templates"][room.ROOM] if r["identifier"].startswith("room-solid-account-"))
        account["triggers"] = ["local-event"]
        bridge.store(path,doc)
        with self.assertRaisesRegex(ValueError, "reconciliation"):
            upgrade()
        self.assertFalse(target.exists())
        self.assertEqual(bridge.load(path),doc)
        path.write_bytes(original)
        home_path = checked/bridge.HOME
        saved_home = home_path.read_bytes()
        home = bridge.load(home_path)
        selector, = (o for o in home["world"]["objects"] if o["objectID"]=="room-next-solid")
        selector["authoredProperties"]["counted-local"] = dict(t="double",v=12.)
        bridge.store(home_path,home)
        with self.assertRaisesRegex(ValueError,"occupied"):
            upgrade()
        self.assertFalse(target.exists())
        home_path.write_bytes(saved_home)
        before = bridge.inventory(checked)
        upgrade()
        after = bridge.inventory(target)
        self.assertEqual(before,bridge.inventory(checked))
        self.assertEqual(before.keys(),after.keys())
        self.assertEqual([k for k in before if before[k]!=after[k]],[bridge.MANIFEST])
        with self.assertRaises(ValueError):
            upgrade()
        self.assertEqual(after,bridge.inventory(target))

    def test_recheck_refuses_changed_search_and_preserves_work_marks(self):
        self.transfer()
        def advance(source,edition,**options):
            target = source.parents[1]/f"v{edition}/data"
            target.parent.mkdir(exist_ok=True)
            (source.parent/".lock").touch()
            bridge.fork(source,target,room.seed,room.sw.AUTHOR,room.verify_history,**options)
            return target

        checked = advance(self.dest,20,checked=True)
        source = advance(checked,21,distinct=True)
        def props(root):
            return next(o for o in root["world"]["objects"]
                        if o["objectID"]=="room-next-solid")["authoredProperties"]
        home = bridge.load(source/bridge.HOME)
        props(home)["counted-local"] = dict(t="double",v=1.)
        bridge.store(source/bridge.HOME,home)
        path = source/bridge.law_file("room-solid-search")
        original = path.read_bytes()
        doc = bridge.load(path)
        doc["law"]["actionModel"]["children"].pop()
        bridge.store(path,doc)
        with self.assertRaisesRegex(ValueError,"reconciliation"):
            advance(source,22,recheck=True)
        self.assertEqual(bridge.load(path),doc)
        path.write_bytes(original)
        before = bridge.inventory(source)
        target = advance(source,22,recheck=True)
        self.assertEqual(bridge.inventory(source),before)
        after = bridge.inventory(target)
        self.assertEqual(before.keys(),after.keys())
        self.assertEqual({k for k in before if before[k]!=after[k]},
                         {bridge.MANIFEST,bridge.HOME,bridge.law_file("room-solid-search")})
        updated = props(bridge.load(target/bridge.HOME))
        self.assertEqual(updated.pop("spent")["v"],0.)
        self.assertEqual(updated.pop("rechecked")["v"],-1.)
        self.assertEqual(updated,props(home))
        with self.assertRaises(ValueError):
            advance(source,22,recheck=True)
        self.assertEqual(bridge.inventory(target),after)

    def test_atomic_upgrade_scopes_only_the_rotating_candidate(self):
        self.transfer()
        source = self.dest
        for version,flags in [(20,dict(checked=True)),(21,dict(distinct=True)),(22,dict(recheck=True))]:
            dest = self.dest.parents[1]/f"v{version}/data"
            dest.parent.mkdir()
            (source.parent/".lock").touch()
            bridge.fork(source,dest,room.seed,room.sw.AUTHOR,room.verify_history,**flags)
            source = dest
        (source.parent/".lock").touch()
        target = source.parents[1]/"v23/data"
        target.parent.mkdir()
        def upgrade():
            bridge.fork(source,target,room.seed,room.sw.AUTHOR,room.verify_history,atomic=True)
        path = source/bridge.MANIFEST
        original = path.read_bytes()
        changed = bridge.load(path)
        changed["routes"][0]["event"] = "local-route"
        bridge.store(path,changed)
        with self.assertRaisesRegex(ValueError,"reconciliation"):
            upgrade()
        self.assertFalse(target.exists())
        path.write_bytes(original)
        before = bridge.inventory(source)
        upgrade()
        self.assertEqual(before,bridge.inventory(source))
        after = bridge.inventory(target)
        self.assertEqual(before.keys(),after.keys())
        self.assertEqual([k for k in before if before[k]!=after[k]],[bridge.MANIFEST])
        doc = bridge.load(target/bridge.MANIFEST)
        self.assertEqual(doc["schema"],5)
        route, = [r for r in doc["routes"] if "readSet" in r]
        self.assertEqual(route["button"],"room-next-solid")
        records = doc["templates"][room.ROOM]
        old = bridge.load(path)["templates"][room.ROOM]
        candidate, = [r for r,prior in zip(records,old) if r!=prior]
        self.assertEqual(candidate["identifier"],"room-solid-candidate-"+room.W)
        group = candidate["law"]["actionModel"]["children"][0]["afterWrite"][0]
        self.assertEqual(set(group),{"kind","validatedTogether"})
        self.assertEqual(group["validatedTogether"]["scope"],route["readSet"]["scope"])
        self.assertEqual(len(group["validatedTogether"]["writes"]),7)
        with self.assertRaises(ValueError):
            upgrade()
        self.assertEqual(bridge.inventory(target),after)

    def test_busy_source(self):
        with self.lock.open("a") as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            with self.assertRaisesRegex(SystemExit,"Close"):
                self.transfer()
        self.assertFalse(self.dest.exists())

    def test_local_law_edit_survives(self):
        name=self.source/bridge.law_file("room-solid-search")
        doc=bridge.load(name)
        doc["law"]["enabled"]=False
        bridge.store(name,doc)
        before=bridge.inventory(self.source)
        with self.assertRaisesRegex(ValueError,"locally changed"):
            self.transfer()
        self.assertEqual(before,bridge.inventory(self.source))
        self.assertFalse(self.dest.exists())

    def test_late_failure_publishes_nothing(self):
        def fail(*args):
            raise ValueError("archive refused")
        before=bridge.inventory(self.source)
        with self.assertRaisesRegex(ValueError,"archive refused"):
            self.transfer(fail)
        self.assertEqual(before,bridge.inventory(self.source))
        self.assertFalse(list(self.dest.parent.iterdir()))

    def test_source_changes_outside_lock(self):
        def change(*args):
            (self.source/"extra").write_text("new work")
        with self.assertRaisesRegex(ValueError,"Unexpected file change"):
            self.transfer(change)
        self.assertFalse(self.dest.exists())

    def test_redirected_file(self):
        (self.source/"alias").symlink_to(self.source/bridge.MANIFEST)
        with self.assertRaisesRegex(ValueError,"Unexpected file"):
            self.transfer()
        self.assertFalse(self.dest.exists())


if __name__=="__main__":
    unittest.main()
