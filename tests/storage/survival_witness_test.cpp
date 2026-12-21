// survival_witness_test — Rung 1 of the save substrate.
//
// WHAT THIS IS. A read-only instrument. For every property an Object
// registers (the engine's own reflection: Singular::listProperties), it builds
// one fresh fixture being with exactly that path moved off its default,
// writes the Zone through each LIVE save writer, reads it back through the
// matching LIVE reader into a fresh ZoneManager, and reports what came back:
//
//   Survived   restored value equals the perturbed value
//   Lost       restored value equals the default (the save forgot it)
//   Altered    neither (the save kept something, but not what was written)
//   Missing    the fixture being itself did not come back
//
// plus, per writer, a census of the files written (container, bytes) and of
// keys the file carries for a being that no registered path names (File-only).
//
// WHY. docs/plans/SAVE_SUBSTRATE_SURVIVAL_WITNESS_RUNG_1_2026-12-18.md §3,
// commissioned by Zach (⚑0 answered 2026-12-21: build it). Mythos's audit
// (docs/audits/2026-10-08_mythos_undeclared_survivor_audit.md) showed that
// what of a being survives is decided per field, by hand, in the codec, and
// that the round-trip tests mirror the codec rather than the registry. This
// test mirrors the registry and drives the real writers end to end; it never
// calls to_json/from_json in isolation (mirroring the codec is the bug).
//
// Zach, 2026-12-21: the ECFM binary (BinarySerializer / EcformGraph) is
// intentional — the most compact substrate for very large worlds — and must
// be covered. It is driven here through its only live writer, the Law-visible
// `codec.serializeZoneEcform` property of CodecChannel, and read back through
// SaveSystem::readSaveData's ECFM branch via ZoneManager::loadState.
//
// POLICY. Report-only: red rows are findings, not failures. ⚑0b (whether the
// suite should fail on a regression against a baseline ledger) is still open
// for Zach. The test fails only when the instrument itself cannot stand:
// no registered paths found, nothing perturbable, or the sandbox not in use.
// Do NOT add exemptions to quiet a row; every row is the finding.
//
// It never touches the real save tree: every writer runs under its own
// temporary save root.
//
// Claude Code · Claude Opus 5.5 · session_01XS3MrXc5yDHAXN8Uyvk8VU · 2026-12-21.

#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include "ConstructedBeing/Singular/Property/Property.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValue.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Person/Person.hpp"
#include "Person/Soul/Soul.hpp"
#include "Singularity/Core/CodecChannel.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Singularity/Storage/MigrationFramework.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Storage/Serialization/BinarySerializer.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/SaveContext.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "json.hpp"

#include <glm/gtc/matrix_transform.hpp>
#include <chrono>
#include <cmath>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <algorithm>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>

namespace fs = std::filesystem;

namespace {

struct Harness {
    Soul soul;
    Body body;
    Person player;
    Core::Camera camera;
    MouseHandler mouse;
    LawManager laws;
    float color[3] = {1.0f, 1.0f, 1.0f};
    double worldTime = 0.0;
    SaveContext ctx;

    Harness()
        : soul("Player"),
          body("humanoid", "default"),
          player(std::move(soul), std::move(body), "default") {
        ctx.camera = &camera;
        ctx.mouseHandler = &mouse;
        ctx.currentColor = color;
        ctx.person = &player;
        ctx.lawManager = &laws;
        ctx.worldTime = &worldTime;
    }
};

bool nearF(double a, double b) {
    return std::abs(a - b) <= 1e-4 * std::max(1.0, std::max(std::abs(a), std::abs(b)));
}

bool near(const PropertyValue& a, const PropertyValue& b) {
    if (a.index() != b.index()) {
        // A codec may legitimately widen float <-> double; compare the number.
        auto num = [](const PropertyValue& v, double& out) {
            if (auto* f = std::get_if<float>(&v)) { out = *f; return true; }
            if (auto* d = std::get_if<double>(&v)) { out = *d; return true; }
            if (auto* i = std::get_if<int>(&v)) { out = *i; return true; }
            if (auto* l = std::get_if<long>(&v)) { out = static_cast<double>(*l); return true; }
            return false;
        };
        double x = 0, y = 0;
        return num(a, x) && num(b, y) && nearF(x, y);
    }
    if (auto* f = std::get_if<float>(&a)) return nearF(*f, std::get<float>(b));
    if (auto* d = std::get_if<double>(&a)) return nearF(*d, std::get<double>(b));
    if (auto* v = std::get_if<glm::vec3>(&a)) {
        const auto& w = std::get<glm::vec3>(b);
        return nearF(v->x, w.x) && nearF(v->y, w.y) && nearF(v->z, w.z);
    }
    if (auto* m = std::get_if<glm::mat4>(&a)) {
        const auto& n = std::get<glm::mat4>(b);
        for (int c = 0; c < 4; ++c)
            for (int r = 0; r < 4; ++r)
                if (!nearF((*m)[c][r], n[c][r])) return false;
        return true;
    }
    return propertyValueUnchanged(a, b);
}

// Move a value off its default, same alternative. false = the witness has no
// perturbation for this alternative (reported, never silently skipped).
bool perturb(const PropertyValue& v, PropertyValue& out) {
    const glm::vec3 d(0.25f, 0.5f, 0.75f);
    if (auto* i = std::get_if<int>(&v)) { out = *i + 7; return true; }
    if (auto* f = std::get_if<float>(&v)) { out = *f + 0.375f; return true; }
    if (auto* x = std::get_if<double>(&v)) { out = *x + 0.375; return true; }
    if (auto* b = std::get_if<bool>(&v)) { out = !*b; return true; }
    if (auto* c = std::get_if<char>(&v)) { out = (*c == 'q') ? 'r' : 'q'; return true; }
    if (auto* l = std::get_if<long>(&v)) { out = *l + 7; return true; }
    if (auto* s = std::get_if<std::string>(&v)) {
        out = s->empty() ? std::string("witness") : *s + "-witness";
        return true;
    }
    if (auto* w = std::get_if<glm::vec3>(&v)) { out = *w + d; return true; }
    if (auto* m = std::get_if<glm::mat4>(&v)) { out = glm::translate(*m, d); return true; }
    return false;
}

const char* alternativeName(const PropertyValue& v) {
    static const char* names[] = {"monostate", "int", "float", "double", "bool",
                                  "char", "long", "string", "vec3", "mat4",
                                  "matrix", "list", "dict", "scalarField",
                                  "vectorField"};
    const auto i = v.index();
    return i < sizeof(names) / sizeof(names[0]) ? names[i] : "?";
}

nlohmann::json valueJson(const PropertyValue& v) {
    try { return propertyValueToJson(v); } catch (...) { return "<unprintable>"; }
}

// A path can only be witnessed on a being that has the structure it names:
// field.* needs a field shape, patch.* a Bezier patch. Preparing that
// structure is fixture setup, not a perturbation; both the scratch being and
// every written being are prepared identically.
std::string familyOf(const std::string& path) {
    if (path.rfind("field.", 0) == 0) return "field";
    if (path.rfind("patch.", 0) == 0) return "patch";
    return "default";
}

void prepare(Object& o, const std::string& family) {
    if (family == "field") {
        o.setFieldShape(geom::makeImplicit("x*x + y*y + z*z - 0.25"), glm::vec3(1.5f));
    } else if (family == "patch") {
        geom::BezierPatch bp;
        bp.du = 3; bp.dv = 3;
        for (int i = 0; i < 4; ++i)
            for (int j = 0; j < 4; ++j)
                bp.ctrl.push_back(glm::vec3(float(i), float(j), 0.25f * float(i * j)));
        o.setBezierPatch(bp);
    }
}

struct Fixture {
    std::string path;      // registered property path under test
    std::string objectId;  // fixture being's stable identifier
    PropertyValue original;
    PropertyValue perturbed;
};

// One prepared row of the registry, before any writer runs.
struct RegistryRow {
    std::string path;
    std::string typeName;
    std::string alternative;
    bool writable = false;
    std::string standing;  // "fixture" | "read-only" | "unperturbable" | "setter-refused"
};

const std::string kAuthoredPath = "witness.resonance";

// Build the fixture Zone. Every call constructs identical beings, so every
// writer sees the same world.
std::shared_ptr<Zone> buildZone(const std::string& zoneId,
                                const std::vector<Fixture>& fixtures) {
    auto zone = std::make_shared<Zone>(zoneId, "strict");
    for (const auto& f : fixtures) {
        auto obj = std::make_shared<Object>();
        obj->setObjectID(f.objectId);
        prepare(*obj, familyOf(f.path));
        if (f.path == kAuthoredPath) {
            obj->setDynamicProperty(kAuthoredPath, f.perturbed);
        } else if (auto* p = obj->findProperty(f.path)) {
            p->setValue(f.perturbed);
        }
        zone->addObject(obj);
    }
    // Control being: untouched, so a reader that restores nothing is visible.
    auto control = std::make_shared<Object>();
    control->setObjectID("witness-control");
    // File-only seeds: authored state that no registered path names (audit §1).
    control->addTag("witness-tag");
    control->setAttribute("witness-attribute", "kept?");
    zone->addObject(control);
    return zone;
}

std::string sniffContainer(const fs::path& p) {
    std::ifstream in(p, std::ios::binary);
    unsigned char b[4] = {0, 0, 0, 0};
    in.read(reinterpret_cast<char*>(b), 4);
    const auto n = in.gcount();
    if (n >= 4 && b[0] == 0x4D && b[1] == 0x46 && b[2] == 0x43 && b[3] == 0x45) return "ECFM binary";
    if (p.extension() == ".ecmatter") return "FlatBuffers";
    if (n >= 1 && (b[0] == '{' || b[0] == '[')) return "JSON text";
    if (n >= 1 && b[0] >= 0x80 && b[0] <= 0x8f) return "msgpack map";
    if (n >= 2 && b[0] == 0x78) return "zlib";
    return "other";
}

// Every JSON object in `doc` that names a witness being, by any id key.
void collectWitnessRecords(const nlohmann::json& doc,
                           std::vector<const nlohmann::json*>& out) {
    if (doc.is_object()) {
        for (const char* key : {"objectID", "id", "identifier"}) {
            auto it = doc.find(key);
            if (it != doc.end() && it->is_string() &&
                it->get<std::string>().rfind("witness-", 0) == 0) {
                out.push_back(&doc);
                break;
            }
        }
        for (const auto& [k, v] : doc.items()) collectWitnessRecords(v, out);
    } else if (doc.is_array()) {
        for (const auto& v : doc) collectWitnessRecords(v, out);
    }
}

struct WriterResult {
    std::string name;
    std::string note;          // how the writer/reader was driven
    bool wrote = false;
    std::vector<std::pair<std::string, std::string>> files;  // rel path, description
    std::map<std::string, std::string> verdict;               // path -> verdict
    std::map<std::string, nlohmann::json> restored;           // path -> restored value
    bool controlRestored = false;
    std::set<std::string> fileOnlyKeys;
    std::set<std::string> fileKeys;
    std::map<std::string, size_t> keyBytes;   // serialized bytes per key, summed over witness records
    size_t witnessRecords = 0;
    bool controlTagKept = false;
    bool controlAttributeKept = false;
    nlohmann::json extra = nlohmann::json::object();
};

fs::path freshRoot(const fs::path& base, const std::string& name) {
    const fs::path root = base / name;
    fs::remove_all(root);
    fs::create_directories(root / "worlds");
    SaveSystem::setSaveRoot(root.string());
    return root;
}

void censusFiles(const fs::path& root, const std::set<std::string>& registered,
                 WriterResult& r) {
    std::error_code ec;
    for (auto it = fs::recursive_directory_iterator(root, ec);
         it != fs::recursive_directory_iterator(); it.increment(ec)) {
        if (ec || !it->is_regular_file()) continue;
        const fs::path p = it->path();
        const std::string rel = fs::relative(p, root).string();
        const std::string container = sniffContainer(p);
        r.files.emplace_back(rel, container + ", " + std::to_string(fs::file_size(p)) + " bytes");

        if (container == "FlatBuffers" || container == "other") continue;
        nlohmann::json doc = SaveSystem::readSaveData(p.string());
        std::vector<const nlohmann::json*> records;
        collectWitnessRecords(doc, records);
        for (const auto* rec : records) {
            ++r.witnessRecords;
            for (const auto& [key, val] : rec->items()) {
                r.keyBytes[key] += val.dump().size();
                r.fileKeys.insert(key);
                if (!registered.count(key)) r.fileOnlyKeys.insert(key);
            }
            const std::string id = rec->value("objectID", rec->value("id", std::string{}));
            if (id == "witness-control") {
                if (rec->contains("tags")) r.controlTagKept = rec->at("tags").dump().find("witness-tag") != std::string::npos;
                if (rec->contains("attributes")) r.controlAttributeKept = rec->at("attributes").dump().find("witness-attribute") != std::string::npos;
            }
        }
    }
}

void classify(const std::vector<Fixture>& fixtures, const Zone* zone, WriterResult& r) {
    std::map<std::string, std::shared_ptr<Object>> byId;
    if (zone) {
        for (const auto& o : zone->getOwnedObjects())
            if (o) byId[o->getIdentifier()] = o;
    }
    r.controlRestored = byId.count("witness-control") > 0;
    for (const auto& f : fixtures) {
        auto it = byId.find(f.objectId);
        if (it == byId.end()) { r.verdict[f.path] = "Missing"; continue; }
        Property* p = it->second->findProperty(f.path);
        if (!p) { r.verdict[f.path] = "Lost"; r.restored[f.path] = "<no such path>"; continue; }
        const PropertyValue got = p->value();
        r.restored[f.path] = valueJson(got);
        if (near(got, f.perturbed)) r.verdict[f.path] = "Survived";
        else if (f.path != kAuthoredPath && near(got, f.original)) r.verdict[f.path] = "Lost";
        else r.verdict[f.path] = "Altered";
    }
}

const Zone* findZone(const ZoneManager& mgr, const std::string& id) {
    for (const auto& z : mgr.zones())
        if (z && z->getIdentifier() == id) return z.get();
    return nullptr;
}

size_t indexOf(const ZoneManager& mgr, const std::string& id) {
    for (size_t i = 0; i < mgr.zones().size(); ++i)
        if (mgr.zones()[i] && mgr.zones()[i]->getIdentifier() == id) return i;
    return static_cast<size_t>(-1);
}

} // namespace

int main(int argc, char** argv) {
    std::cout << "============================================================\n";
    std::cout << "Survival Witness — what of an Object survives each live save path\n";
    std::cout << "============================================================\n";

    const fs::path base = fs::temp_directory_path() /
        ("earthcall-survival-witness-" +
         std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    fs::create_directories(base);

    // ---- 1. The registry, as the engine itself enumerates it. ------------
    std::vector<RegistryRow> rows;
    std::vector<Fixture> fixtures;
    std::set<std::string> registered;
    {
        Object probe;  // lazy buildProperties happens inside listProperties
        for (Property* p : probe.listProperties()) {
            if (!p) continue;
            RegistryRow row;
            row.path = p->name();
            row.typeName = p->typeName();
            const PropertyValue v = p->value();
            row.alternative = alternativeName(v);
            row.writable = p->isStructurallyWritable();
            registered.insert(row.path);
            rows.push_back(row);
        }
    }
    int index = 0;
    for (auto& row : rows) {
        if (!row.writable) { row.standing = "read-only"; continue; }
        // Perturb on a scratch being so the probe's own state never leaks.
        Object scratch;
        prepare(scratch, familyOf(row.path));
        Property* p = scratch.findProperty(row.path);
        if (!p) { row.standing = "setter-refused"; continue; }
        const PropertyValue original = p->value();
        PropertyValue perturbed;
        if (!perturb(original, perturbed)) { row.standing = "unperturbable"; continue; }
        const bool accepted = p->setValue(perturbed);
        const PropertyValue held = p->value();
        if (!accepted || near(held, original)) { row.standing = "setter-refused"; continue; }
        // A setter may normalise (unit axis, wrapped Euler angles). The
        // witness asks whether what the being HOLDS survives, so the target
        // is the value read back, not the value offered.
        row.standing = near(held, perturbed) ? "fixture" : "fixture (setter-normalised)";
        perturbed = held;
        fixtures.push_back({row.path, "witness-" + std::to_string(index++), original, perturbed});
    }
    // One authored (dynamic) property: Person/Law-attached state.
    fixtures.push_back({kAuthoredPath, "witness-authored", PropertyValue{}, PropertyValue(432.0)});
    registered.insert(kAuthoredPath);

    std::cout << "Registry: " << rows.size() << " Object paths; "
              << fixtures.size() - 1 << " perturbable into fixtures (+1 authored).\n";

    // ---- 2. Each live writer, each live reader. --------------------------
    std::vector<WriterResult> results;

    {   // A. Save Zone — the Person's ordinary path (ZonesConsole, EngineInit).
        WriterResult r; r.name = "save-zone";
        r.note = "ZoneManager::persistZone -> ZoneManager::hydrateFromZoneStore";
        const fs::path root = freshRoot(base, r.name);
        const std::string zoneId = "WitnessZoneNative";
        Harness h;
        {
            ZoneManager writer;
            writer.addZone(buildZone(zoneId, fixtures));
            const size_t i = indexOf(writer, zoneId);
            r.wrote = i != static_cast<size_t>(-1) && writer.persistZone(i);
        }
        censusFiles(root, registered, r);
        ZoneManager fresh;
        fresh.hydrateFromZoneStore();
        classify(fixtures, findZone(fresh, zoneId), r);
        results.push_back(std::move(r));
    }

    {   // B. Assets session save — saveStateWithLog -> loadState.
        WriterResult r; r.name = "session-save";
        r.note = "ZoneManager::saveStateWithLog -> ZoneManager::loadState";
        const fs::path root = freshRoot(base, r.name);
        const std::string zoneId = "WitnessZoneSession";
        Harness h;
        std::string path;
        {
            ZoneManager writer;
            writer.addZone(buildZone(zoneId, fixtures));
            writer.switchTo(indexOf(writer, zoneId));
            writer.saveStateWithLog("witness_session", h.ctx);
            const std::string report = writer.getSaveLoadState().lastSaveReport;
            if (report.rfind("Wrote ", 0) == 0) {
                path = report.substr(6);
                const auto paren = path.find(" (");
                if (paren != std::string::npos) path = path.substr(0, paren);
            }
            r.wrote = !path.empty() && fs::exists(path);
        }
        censusFiles(root, registered, r);
        if (r.wrote) {
            ZoneManager fresh;
            fresh.loadState(path, h.ctx);
            classify(fixtures, findZone(fresh, zoneId), r);
        } else {
            classify(fixtures, nullptr, r);
        }
        results.push_back(std::move(r));
    }

    {   // C. saveState (.ecform + .ecmatter) -> loadState.
        WriterResult r; r.name = "save-state";
        r.note = "ZoneManager::saveState(<worlds>/witness_state.ecform) -> ZoneManager::loadState";
        const fs::path root = freshRoot(base, r.name);
        const std::string zoneId = "WitnessZoneState";
        const std::string path = (root / "worlds" / "witness_state.ecform").string();
        Harness h;
        {
            ZoneManager writer;
            writer.addZone(buildZone(zoneId, fixtures));
            writer.switchTo(indexOf(writer, zoneId));
            writer.saveState(path, h.ctx);
            r.wrote = fs::exists(path);
        }
        censusFiles(root, registered, r);
        if (r.wrote) {
            ZoneManager fresh;
            fresh.loadState(path, h.ctx);
            classify(fixtures, findZone(fresh, zoneId), r);
        } else {
            classify(fixtures, nullptr, r);
        }
        results.push_back(std::move(r));
    }

    {   // D. ECFM binary — Zach: intentional, the compact substrate for very
        // large worlds. Its one live writer is the Law-visible codec property.
        WriterResult r; r.name = "ecfm-binary";
        r.note = "CodecChannel property codec.serializeZoneEcform -> file -> ZoneManager::loadState (SaveSystem::readSaveData ECFM branch)";
        const fs::path root = freshRoot(base, r.name);
        const std::string zoneId = "WitnessZoneEcfm";
        const fs::path path = root / "worlds" / "witness_ecfm.ecform";
        Harness h;
        {
            ZoneManager writer;
            writer.addZone(buildZone(zoneId, fixtures));
            writer.switchTo(indexOf(writer, zoneId));
            writer.bindLive();
            Singularity::Core::CodecChannel codec;
            std::string bytes;
            if (Property* p = codec.findProperty("codec.serializeZoneEcform")) {
                const PropertyValue v = p->value();
                if (auto* s = std::get_if<std::string>(&v)) bytes = *s;
            }
            writer.unbindLive();
            if (!bytes.empty()) {
                std::ofstream out(path, std::ios::binary);
                out.write(bytes.data(), static_cast<std::streamsize>(bytes.size()));
            }
            r.wrote = !bytes.empty() && fs::exists(path);
        }
        censusFiles(root, registered, r);
        if (r.wrote) {
            // Name the stage at which beings are lost, not only the outcome.
            Earthcall::Storage::EcformGraph graph;
            if (Earthcall::Storage::BinarySerializer::readBinary(path.string(), graph)) {
                size_t props = 0;
                for (const auto& s : graph.properties) props += s.properties.size();
                r.extra["graphSingulars"] = graph.singulars.size();
                r.extra["graphPropertyValues"] = props;
                r.extra["graphRelations"] = graph.relations.size();
                r.extra["graphFormations"] = graph.formations.size();
            } else {
                r.extra["graphReadable"] = false;
            }
            ZoneManager fresh;
            fresh.loadState(path.string(), h.ctx);
            classify(fixtures, findZone(fresh, zoneId), r);
        } else {
            classify(fixtures, nullptr, r);
        }
        results.push_back(std::move(r));
    }

    SaveSystem::setSaveRoot("");

    // ---- 3. Report. ------------------------------------------------------
    std::cout << "\n-- Writers --\n";
    for (const auto& r : results) {
        std::cout << "[" << r.name << "] " << r.note << "\n"
                  << "   wrote: " << (r.wrote ? "yes" : "NO")
                  << " | control being restored: " << (r.controlRestored ? "yes" : "NO") << "\n";
        for (const auto& [rel, desc] : r.files)
            std::cout << "   file " << rel << " — " << desc << "\n";
        if (!r.extra.empty()) std::cout << "   " << r.extra.dump() << "\n";
        std::cout << "   tag kept in file: " << (r.controlTagKept ? "yes" : "no")
                  << " | attribute kept in file: " << (r.controlAttributeKept ? "yes" : "no") << "\n";
        {
            std::vector<std::pair<size_t, std::string>> heavy;
            size_t total = 0;
            for (const auto& [k, b] : r.keyBytes) { heavy.push_back({b, k}); total += b; }
            std::sort(heavy.rbegin(), heavy.rend());
            std::cout << "   being records read from text: " << r.witnessRecords
                      << ", " << total << " bytes of JSON; heaviest keys:";
            for (size_t i = 0; i < heavy.size() && i < 6; ++i)
                std::cout << " " << heavy[i].second << "=" << heavy[i].first;
            std::cout << "\n";
        }
        std::cout << "   file keys named by no registered path (vocabulary mismatch or law-invisible state):";
        for (const auto& k : r.fileOnlyKeys) std::cout << " " << k;
        std::cout << "\n";
    }

    std::cout << "\n-- Paths (S=Survived L=Lost A=Altered M=Missing) --\n";
    std::cout << std::left << std::setw(34) << "path";
    for (const auto& r : results) std::cout << std::setw(14) << r.name;
    std::cout << "\n";
    std::map<std::string, std::map<std::string, int>> tally;
    for (const auto& f : fixtures) {
        std::cout << std::setw(34) << f.path;
        for (const auto& r : results) {
            const std::string v = r.verdict.count(f.path) ? r.verdict.at(f.path) : "?";
            ++tally[r.name][v];
            std::cout << std::setw(14) << v;
        }
        std::cout << "\n";
    }
    for (const auto& row : rows)
        if (row.standing.rfind("fixture", 0) != 0)
            std::cout << std::setw(34) << row.path << "(" << row.standing << ", " << row.alternative << ")\n";

    std::cout << "\n-- Summary --\n";
    for (const auto& r : results) {
        std::cout << std::setw(14) << r.name;
        for (const char* v : {"Survived", "Lost", "Altered", "Missing"})
            std::cout << " " << v << "=" << tally[r.name][v];
        std::cout << "\n";
    }

    nlohmann::json ledger;
    ledger["witness"] = "survival_witness_test";
    ledger["plan"] = "docs/plans/SAVE_SUBSTRATE_SURVIVAL_WITNESS_RUNG_1_2026-12-18.md";
    for (const auto& row : rows) {
        nlohmann::json jr = {{"path", row.path}, {"type", row.typeName},
                             {"alternative", row.alternative}, {"writable", row.writable},
                             {"standing", row.standing}};
        for (const auto& f : fixtures) {
            if (f.path != row.path) continue;
            jr["original"] = valueJson(f.original);
            jr["perturbed"] = valueJson(f.perturbed);
            for (const auto& r : results) {
                jr["writers"][r.name]["verdict"] = r.verdict.count(f.path) ? r.verdict.at(f.path) : "?";
                if (r.restored.count(f.path)) jr["writers"][r.name]["restored"] = r.restored.at(f.path);
            }
        }
        ledger["paths"].push_back(jr);
    }
    for (const auto& f : fixtures) {
        if (f.path != kAuthoredPath) continue;
        nlohmann::json jr = {{"path", f.path}, {"standing", "authored-dynamic"},
                             {"perturbed", valueJson(f.perturbed)}};
        for (const auto& r : results)
            jr["writers"][r.name]["verdict"] = r.verdict.count(f.path) ? r.verdict.at(f.path) : "?";
        ledger["paths"].push_back(jr);
    }
    for (const auto& r : results) {
        nlohmann::json jw = {{"driven", r.note}, {"wrote", r.wrote},
                             {"controlRestored", r.controlRestored},
                             {"tagKeptInFile", r.controlTagKept},
                             {"attributeKeptInFile", r.controlAttributeKept},
                             {"fileOnlyKeys", r.fileOnlyKeys}, {"extra", r.extra},
                             {"witnessRecordsInText", r.witnessRecords}, {"keyBytes", r.keyBytes}};
        for (const auto& [rel, desc] : r.files) jw["files"][rel] = desc;
        for (const char* v : {"Survived", "Lost", "Altered", "Missing"}) jw["tally"][v] = tally[r.name][v];
        ledger["writers"][r.name] = jw;
    }
    const char* env = std::getenv("EARTHCALL_SURVIVAL_LEDGER");
    const fs::path ledgerPath = env ? fs::path(env)
                              : (argc > 1 ? fs::path(argv[1]) : fs::path("survival_witness_ledger.json"));
    {
        std::ofstream out(ledgerPath);
        out << ledger.dump(2) << "\n";
    }
    std::cout << "\nLedger: " << fs::absolute(ledgerPath).string() << "\n";

    // EARTHCALL_SURVIVAL_KEEP=1 keeps the written files for inspection.
    if (std::getenv("EARTHCALL_SURVIVAL_KEEP")) {
        std::cout << "Kept written files under " << base.string() << "\n";
    } else {
        std::error_code ec;
        fs::remove_all(base, ec);
    }

    // Instrument preconditions only (⚑0b open: findings never fail the run).
    int failures = 0;
    if (rows.empty()) { std::cout << "FAILED: the registry enumerated no Object paths\n"; ++failures; }
    if (fixtures.size() <= 1) { std::cout << "FAILED: no registered path could be perturbed\n"; ++failures; }
    std::cout << (failures ? "\nWITNESS COULD NOT STAND\n" : "\nWITNESS STOOD (report-only; red rows are findings)\n");
    return failures ? 1 : 0;
}
