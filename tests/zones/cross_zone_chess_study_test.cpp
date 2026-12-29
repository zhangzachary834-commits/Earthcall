// Zach's cross-Zone sharing request: coordinates are studied, games stay separate.
// Origination: Codex / GPT-6 / Sixth-One Sun / 01a223de-4df4-7d11-bea8-00897703cd70 / 2026-11-28 PST.
// Ported & hardened for current-main .ecform/.json schemas, TransferPolicy denial/partial
// rollback, and Publish / View-2D / View-3D / Edit-note controls:
// Antigravity / Gemini 4 Hydrogen / session 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13.
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "support/test_harness.hpp"

#include "../../scripts/checkpoint_occurrence.hpp"
#include <chrono>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>

namespace {
namespace fs = std::filesystem;
using Json = nlohmann::json;
constexpr auto ownerId = "chess-study-record";
constexpr auto recordId = "chess-study-position";
constexpr auto authorId = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga";
int checks = 0;

void require(bool condition, const std::string& message) {
    ++checks;
    if (!condition) throw std::runtime_error(message);
}

std::string quote(const std::string& value) {
    std::string out = "'";
    for (const auto c : value) out += c == '\'' ? "'\\''" : std::string(1, c);
    return out + "'";
}

struct Scratch {
    std::string previous = SaveSystem::saveRoot();
    fs::path path = fs::temp_directory_path() / ("earthcall-chess-study-" +
        std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    fs::path repo = fs::path(__FILE__).parent_path().parent_path().parent_path();
    std::map<fs::path, std::string> originals;
    Scratch() {
        for (const auto* zid : {"Chess", "Chess2D"}) {
            const auto srcDir = repo / "saves" / "zones" / zid;
            const auto dstDir = path / "zones" / zid;
            fs::create_directories(dstDir);
            for (const auto& entry : fs::directory_iterator(srcDir)) {
                if (entry.is_regular_file()) {
                    fs::copy_file(entry.path(), dstDir / entry.path().filename());
                }
            }
            const auto zoneJson = dstDir / "zone.json";
            if (fs::exists(zoneJson)) {
                const auto root = SaveSystem::readSaveData(zoneJson.string());
                for (const auto& ref : root.at("lawRefs")) {
                    const auto law = fs::path("laws") / ref.get<std::string>() / "law.json";
                    fs::create_directories((path / law).parent_path());
                    fs::copy_file(repo / "saves" / law, path / law);
                }
            }
        }
        for (const auto& entry : fs::recursive_directory_iterator(path)) {
            if (!entry.is_regular_file()) continue;
            std::ifstream stream(entry.path(), std::ios::binary);
            originals[entry.path()] = std::string(std::istreambuf_iterator<char>(stream), {});
        }
        const auto command = "python3 " + quote((repo / "scripts/author_cross_zone_chess_study.py").string()) +
            " --root " + quote(path.string()) + " > /dev/null";
        require(std::system(command.c_str()) == 0, "additive installer executes against current .ecform/.json schemas");
        SaveSystem::setSaveRoot(path.string());
    }
    void checkOriginalFiles() {
        for (const auto& [filePath, bytes] : originals) {
            std::ifstream stream(filePath, std::ios::binary);
            require(std::string(std::istreambuf_iterator<char>(stream), {}) == bytes,
                    "original source/law/ecform file unchanged: " + filePath.string());
        }
    }
    ~Scratch() {
        SaveSystem::setSaveRoot(previous);
        std::error_code error;
        fs::remove_all(path, error);
    }
};

Zone& zone(TestSupport::BootedEngineHarness& app, const char* id) {
    const auto index = app.zones.findZoneIndex(id);
    require(index < app.zones.zones().size(), std::string("Zone exists: ") + id);
    return *app.zones.zones()[index];
}

Object& object(Zone& zone, const std::string& id) {
    for (const auto& candidate : zone.getOwnedObjects()) {
        if (candidate && candidate->getIdentifier() == id) return *candidate;
    }
    throw std::runtime_error("Missing Object " + id);
}

PropertyValue read(Singular& subject, const std::string& path) {
    PropertyValue value;
    require(PropertyPath::parse(path).getValue(subject, value) == PropertyPath::PathResult::Ok,
            "read " + subject.getIdentifier() + "." + path);
    return value;
}

int integer(Singular& subject, const std::string& path) {
    auto value = read(subject, path);
    double number = 0;
    require(propertyValueToNumber(value, number), "numeric " + path);
    return static_cast<int>(number);
}

Json sourceState(Zone& source) {
    auto snapshot = zoneToJson(source).at("world").at("objects");
    for (auto& entry : snapshot) {
        entry.erase("propertyCellBindings");
        entry.erase("stakeholders");
    }
    return snapshot;
}

void tick(TestSupport::BootedEngineHarness& app) {
    for (int i = 0; i < 6; ++i) app.lawManager.tick();
}

std::string request(TestSupport::BootedEngineHarness& app, Object& adapter, const std::string& event) {
    ECA::Event edge{event, &adapter, nullptr, std::time(nullptr)};
    Core::EventBus::instance().publish(edge);
    tick(app);
    return edge.occurrenceId();
}

void prepare(TestSupport::BootedEngineHarness& app, bool companions = true) {
    TransferPolicy::instance().syncRegisterMemoryLaws(app.lawManager);
    require(app.player.setPersonId(Identity::SingularId::parse(authorId)), "real author DID attached");
    Universe::instance().bumpStructuralRevision();
    Universe::instance().setClock(0.0, 1.0 / 60.0);
    require(app.zones.switchTo(app.zones.findZoneIndex(ownerId)), "canonical owner selected");
    if (companions) {
        require(app.zones.mountZone("chess-study-3d") && app.zones.mountZone("chess-study-2d"),
                "both independent companion closures mounted");
    }
}

void verifyArtifacts(TestSupport::BootedEngineHarness& app, Object& canonical, Zone& source,
                     const char* sourceStateId, int revision) {
    std::vector<Object*> pieces;
    for (const auto& candidate : source.getOwnedObjects()) {
        if (candidate && candidate->hasDynamicProperty("chessRole")) pieces.push_back(candidate.get());
    }
    std::sort(pieces.begin(), pieces.end(), [](auto* a, auto* b) {
        return a->getIdentifier() < b->getIdentifier();
    });
    require(pieces.size() == 32, "all 32 original pieces present");
    for (const auto* lane : {"3d", "2d"}) {
        const auto zid = std::string("chess-study-") + lane;
        auto& artifact = object(zone(app, zid.c_str()), zid + "-artifact");
        require(integer(artifact, "revision") == revision, "cooperating consumer advanced " + zid);
        for (const auto* field : {"turn", "selectedX", "selectedY", "selectionActive"}) {
            require(read(artifact, field) == read(object(source, sourceStateId), field),
                    "artifact agrees with source state");
        }
        for (size_t i = 0; i < pieces.size(); ++i) {
            for (const auto* field : {"chessColor", "chessRole", "gridX", "gridY", "hasMoved", "onBoard"}) {
                const auto key = "p" + std::to_string(i) + "." + field;
                require(read(artifact, key) == read(*pieces[i], field), "32-piece typed snapshot agrees");
            }
        }
        require(read(artifact, "sourceZone") == read(canonical, "sourceZone"), "artifact retains source identity");
    }
}

void saveCompanions(TestSupport::BootedEngineHarness& app) {
    for (const auto* id : {ownerId, "chess-study-3d", "chess-study-2d"}) {
        require(app.zones.persistZone(app.zones.findZoneIndex(id)), "native Save Zone preserves Law closure and provenance");
    }
}

void exercise(const std::string& mode) {
    struct PolicyGuard {
        ~PolicyGuard() { TransferPolicy::instance().clearPolicyRules(); }
    } policyGuard;

    TestSupport::BootedEngineHarness app("Zach");
    prepare(app);
    auto& owner = zone(app, ownerId);
    auto& chess = zone(app, "Chess");
    auto& chess2d = zone(app, "Chess2D");
    auto& canonical = object(owner, recordId);
    const auto stamp = PropertyPath::parse("noteRequest");
    const auto evidence = fs::path(SaveSystem::rootPath()) / "expected-note";
    if (mode == "--2d" || mode == "--reload") {
        std::string expected, stale;
        std::ifstream(evidence) >> expected >> stale;
        require(CheckpointOccurrence::matches(canonical, stamp, expected), "cold note matches exact edit");
        if (mode == "--reload")
            require(!stale.empty() && !CheckpointOccurrence::matches(canonical, stamp, stale),
                    "earlier edit cannot confirm current note");
    }

    // Current-main Chess schema check: zone.ecform includes object-1006 alongside all 32 pieces.
    require(chess.getOwnedObjects().size() == 61, "Chess loaded from authoritative .ecform (61 objects including object-1006)");

    const bool use3d = mode == "--3d" || mode == "--unmount-probe" || mode == "--denied-publish";
    auto& source = use3d ? chess : chess2d;
    const auto* sourceId = use3d ? "Chess" : "Chess2D";
    const auto* stateId = use3d ? "state.chess" : "state.chess2d";
    auto& adapter = object(zone(app, use3d ? "chess-study-3d" : "chess-study-2d"),
                           use3d ? "chess-study-3d-adapter" : "chess-study-2d-adapter");
    const std::string prefix = use3d ? "chess-study-3d" : "chess-study-2d";
    const auto initialRevision = integer(canonical, "revision");
    const auto chessBefore = sourceState(chess);
    const auto chess2dBefore = sourceState(chess2d);

    if (mode == "--missing-piece") {
        require(source.removeObjectById("piece-white-pawn-4-1"), "missing-piece control removes source bearer");
    }

    // Exercise View in 3D / View in 2D button click request -> mount intended game alone.
    auto& viewBtn = object(owner, use3d ? "study-view-3d" : "study-view-2d");
    std::vector<std::string> viewTargets;
    const auto viewSub = Core::EventBus::instance().subscribe<ECA::Event>([&](const ECA::Event& ev) {
        if (ev.type == "presentation-requested" && ev.object) viewTargets.push_back(ev.object->getIdentifier());
    });
    try {
        request(app, viewBtn, "object-clicked");
    } catch (...) {
        Core::EventBus::instance().unsubscribe(viewSub);
        throw;
    }
    Core::EventBus::instance().unsubscribe(viewSub);
    require(viewTargets.size() == 1 && viewTargets[0] == sourceId, "View button requests exact source Zone");
    require(read(canonical, "activeViewLane") == PropertyValue(std::string(use3d ? "3d" : "2d")),
            "activeViewLane records selected view");

    require(app.zones.mountZone(viewTargets[0]), "only intended original game mounted");
    tick(app);
    require(!(ActiveZones::instance().isActive(&chess) && ActiveZones::instance().isActive(&chess2d)),
            "legacy games are never simultaneously active");

    if (mode == "--missing-piece") {
        const auto before = sourceState(owner);
        request(app, adapter, prefix + "-requested");
        require(sourceState(owner) == before, "missing piece preserves complete previous canonical record");
        require(read(adapter, "status") == PropertyValue(std::string("source-or-record-unavailable")),
                "missing piece reports explicit refusal");
        std::cout << checks << " missing-piece checks passed\n";
        return;
    }

    // Zach's cross-Zone projection pass. Deny a late destination while a
    // coordinate changes. The other lane may still accept the publication.
    // Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-28 21:32 PST.
    if (mode == "--denied-consumer") {
        request(app, adapter, prefix + "-requested");
        auto& blocked = object(zone(app, "chess-study-3d"), "chess-study-3d-artifact");
        auto& peer = object(zone(app, "chess-study-2d"), "chess-study-2d-artifact");
        const auto revision = integer(canonical, "revision");
        const auto x = integer(blocked, "p0.gridX");
        require(revision == initialRevision + 1 && integer(blocked, "revision") == revision,
                "consumer received the baseline");
        auto& piece = object(source, std::get<std::string>(read(canonical, "pieceIdentity.0")));
        const int moved = (x + 1) % 8;
        require(PropertyPath::parse("gridX").setValue(piece, PropertyValue(moved)) == PropertyPath::PathResult::Ok,
                "change a source coordinate on the scratch game");
        PolicyRule deny;
        deny.targetBearer = &blocked;
        deny.pathPattern = "revision";
        deny.op = AccessOp::Write;
        deny.allow = false;
        TransferPolicy::instance().addPolicyRule(deny);
        request(app, adapter, prefix + "-requested");
        require(integer(canonical, "revision") == revision + 1 &&
                integer(peer, "revision") == revision + 1 && integer(peer, "p0.gridX") == moved,
                "canonical publication and independent peer advanced");
        require(integer(blocked, "revision") == revision && integer(blocked, "p0.gridX") == x,
                "denied revision preserves previous coordinates");
        TransferPolicy::instance().clearPolicyRules();
        request(app, adapter, prefix + "-requested");
        verifyArtifacts(app, canonical, source, stateId, revision + 2);
        std::cout << checks << " denied-consumer checks passed\n";
        return;
    }

    if (mode == "--denied-publish") {
        // Publish valid baseline revision first, then deny writing one canonical field via TransferPolicy.
        request(app, adapter, prefix + "-requested");
        require(integer(canonical, "revision") == initialRevision + 1, "baseline publication succeeds");
        const auto completeBeforeDeny = sourceState(owner);
        const int baselineRev = integer(canonical, "revision");
        // Advance p0 (piece-black-bishop-2-7) gridX in source so re-publish attempts a real change that TransferPolicy refuses.
        auto& p0Piece = object(source, std::get<std::string>(read(canonical, "pieceIdentity.0")));
        require(PropertyPath::parse("gridX").setValue(p0Piece, PropertyValue(5)) == PropertyPath::PathResult::Ok,
                "simulate moved piece p0 before denied publish");
        auto deniedCell = canonical.getPropertyCell("p0.gridX");
        if (!deniedCell.valid()) {
            deniedCell = PropertyCellTable::instance().allocateCell(
                read(canonical, "p0.gridX"), CellOwnershipMode::Shared, &canonical,
                Earthcall::StringInterner::intern("p0.gridX"));
            canonical.bindPropertyCell("p0.gridX", deniedCell, CellOwnershipMode::Shared);
        }
        Law denyLaw("deny-chess-publish");
        denyLaw.addAuthor(app.player);
        denyLaw.grantAuthority(10);
        PolicyRule rule;
        rule.cellId = deniedCell;
        rule.op = AccessOp::Write;
        rule.allow = false;
        rule.governingLaw = &denyLaw;
        TransferPolicy::instance().addPolicyRule(rule);

        request(app, adapter, prefix + "-requested");
        require(integer(canonical, "revision") == baselineRev,
                "denied/partial publication never increments revision");
        require(read(adapter, "status") == PropertyValue(std::string("publication-denied-or-partial")),
                "denied/partial publication reports explicit rollback status");
        require(read(canonical, "ready") == PropertyValue(true),
                "rollback restores prior ready state");
        require(sourceState(owner) == completeBeforeDeny,
                "rollback retains complete prior canonical snapshot on partial TransferPolicy denial");
        std::cout << checks << " denied-publish rollback checks passed\n";
        return;
    }

    require(sourceState(chess) == chessBefore && sourceState(chess2d) == chess2dBefore,
            "view mount preserves source gameplay, authorship and geometry");
    if (mode == "--reload") {
        require(read(canonical, "note") == PropertyValue(std::string("Shared study annotation revision 2")),
                "annotation survives fresh process");
        require(adapter.getPropertyCell("shared.turn") != canonical.getPropertyCell("turn"),
                "independent Zone hydration is not canonical sharing");
        request(app, adapter, prefix + "-bound");
        require(adapter.getPropertyCell("shared.turn") == canonical.getPropertyCell("turn"),
                "authored bind restores canonical live cell after fresh-process restart");
    }

    for (const auto* lane : {"3d", "2d"}) {
        const auto id = std::string("chess-study-") + lane;
        auto& handle = object(zone(app, id.c_str()), id + "-adapter");
        request(app, handle, id + "-bound");
        require(handle.getPropertyCell("shared.turn") == canonical.getPropertyCell("turn"),
                "both companions deliberately bind same canonical cell even with one source inactive");
    }

    // Trigger publication via the authored Publish study button!
    auto& publishBtn = object(owner, use3d ? "study-publish-3d" : "study-publish-2d");
    request(app, publishBtn, "object-clicked");
    const int revision = initialRevision + 1;
    require(integer(canonical, "revision") == revision, "Publish button advances canonical coordinate position");
    require(adapter.getPropertyCell("shared.turn") == canonical.getPropertyCell("turn"), "publisher aliases canonical live cell");
    require(adapter.getPropertyCell("observed.turn") == object(source, stateId).getPropertyCell("turn"),
            "source observation is source live cell");
    require(adapter.getPropertyCellMode("observed.turn") == CellOwnershipMode::Weak, "source observation is weak");
    require(PropertyPath::parse("observed.turn").setValue(adapter, PropertyValue(1)) == PropertyPath::PathResult::ReadOnly,
            "weak observation refuses source mutation");
    verifyArtifacts(app, canonical, source, stateId, revision);
    require(sourceState(chess) == chessBefore && sourceState(chess2d) == chess2dBefore,
            "publication and both consumers preserve source gameplay, authorship and geometry");

    // Partial missing predicate test.
    const auto completeRecord = sourceState(owner);
    auto& pawn = object(source, "piece-white-pawn-4-1");
    const auto savedX = read(pawn, "gridX");
    require(pawn.removeDynamicProperty("gridX"), "missing-predicate control");
    request(app, adapter, prefix + "-requested");
    require(sourceState(owner) == completeRecord, "missing predicate preserves entire record and previous revision");
    require(read(adapter, "status") == PropertyValue(std::string("source-or-record-unavailable")), "explicit unavailable status");
    pawn.setDynamicProperty("gridX", savedX);

    auto& other = object(zone(app, use3d ? "chess-study-2d" : "chess-study-3d"),
                         use3d ? "chess-study-2d-adapter" : "chess-study-3d-adapter");
    request(app, other, use3d ? "chess-study-2d-requested" : "chess-study-3d-requested");
    require(sourceState(owner) == completeRecord, "inactive source cannot publish despite stored qualified reach");
    require(read(other, "status") == PropertyValue(std::string("source-or-record-unavailable")), "inactive source explicitly refused");

    // Edit note via authored Edit note button!
    const auto annotation = std::string("Shared study annotation revision ") + std::to_string(revision);
    require(PropertyPath::parse("draftNote").setValue(canonical, PropertyValue(annotation)) == PropertyPath::PathResult::Ok,
            "author draftNote");
    const auto previous = std::get<std::string>(read(canonical, "noteRequest"));
    const auto edit = request(app, object(owner, "study-edit-note"), "object-clicked");
    require(read(canonical, "note") == PropertyValue(annotation) && read(other, "shared.note") == PropertyValue(annotation),
            "Edit note shares live through canonical and both companions");
    require(sourceState(chess) == chessBefore && sourceState(chess2d) == chess2dBefore,
            "unavailable requests and Edit note do not mutate either game");
    require(CheckpointOccurrence::matches(canonical, stamp, edit), "authored Law recorded edit request");
    std::ofstream(evidence) << edit << ' ' << previous;
    saveCompanions(app);
    std::cout << checks << " " << mode << " production EventBus/LawManager checks passed\n";
}

void gesture(const std::string& mode, const fs::path& root) {
    const bool use3d = mode.find("3d") != std::string::npos;
    const bool bridge = mode.find("bridge") != std::string::npos;
    TestSupport::BootedEngineHarness app("Zach");
    prepare(app, bridge);
    const auto* sourceId = use3d ? "Chess" : "Chess2D";
    const auto* stateId = use3d ? "state.chess" : "state.chess2d";
    auto& source = zone(app, sourceId);
    auto& inactive = zone(app, use3d ? "Chess2D" : "Chess");
    const auto inactiveBefore = sourceState(inactive);
    require(app.zones.mountZone(sourceId), "legacy gesture source mounted alone");
    tick(app);
    auto& pawn = object(source, "piece-white-pawn-4-1");
    if (bridge) {
        const std::string prefix = use3d ? "chess-study-3d" : "chess-study-2d";
        auto& handle = object(zone(app, prefix.c_str()), prefix + "-adapter");
        request(app, handle, prefix + "-requested");
    }
    require(app.interaction != nullptr, "pointer channel is registered");
    app.interaction->pointerWorld = pawn.getPosition();
    request(app, pawn, "object-clicked");
    require(read(pawn, "isSelected") == PropertyValue(true), "legacy pawn click remains responsive");
    require(read(object(source, stateId), "selectionActive") == PropertyValue(true), "legacy selection latch responds");
    require(integer(object(source, stateId), "selectedX") == 4 && integer(object(source, stateId), "selectedY") == 1,
            "legacy click selects intended coordinates");
    require(sourceState(inactive) == inactiveBefore, "gesture leaves other original game untouched");
    std::ofstream(root / (mode.substr(2) + ".json")) << sourceState(source).dump();
    std::cout << checks << " " << mode << " gesture checks passed\n";
}
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc == 3) {
            SaveSystem::setSaveRoot(argv[2]);
            if (std::string(argv[1]).find("--gesture-") == 0) gesture(argv[1], argv[2]);
            else exercise(argv[1]);
            return 0;
        }
        Scratch scratch;
        for (const auto* mode : {"--3d", "--2d", "--reload", "--missing-piece", "--denied-publish", "--denied-consumer",
                                 "--gesture-baseline-3d", "--gesture-bridge-3d",
                                 "--gesture-baseline-2d", "--gesture-bridge-2d"}) {
            const auto command = quote(fs::absolute(argv[0]).string()) + " " + mode + " " + quote(scratch.path.string());
            require(std::system(command.c_str()) == 0, std::string("isolated fresh-process phase passed: ") + mode);
            scratch.checkOriginalFiles();
        }
        for (const auto* lane : {"3d", "2d"}) {
            require(SaveSystem::readSaveData((scratch.path / (std::string("gesture-baseline-") + lane + ".json")).string()) ==
                    SaveSystem::readSaveData((scratch.path / (std::string("gesture-bridge-") + lane + ".json")).string()),
                    "baseline and study-enabled legacy click produce identical complete gameplay/visual state");
        }
        std::cout << checks << " original-file and phase checks passed\n";
        return 0;
    } catch (const std::exception& error) {
        std::cerr << "cross_zone_chess_study_test: " << error.what() << '\n';
        return 1;
    }
}
