#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ECA.hpp"
#include "json.hpp"
#include "support/test_harness.hpp"

#include <chrono>
#include <ctime>
#include <filesystem>
#include <iostream>
#include <string>

namespace {
namespace fs = std::filesystem;

int checks = 0;
int failures = 0;

void check(bool ok, const std::string& message) {
    ++checks;
    std::cout << (ok ? "  ok: " : "  FAILED: ") << message << '\n';
    if (!ok) ++failures;
}

Object* findObject(Zone& zone, const std::string& id) {
    for (const auto& obj : zone.getOwnedObjects()) {
        if (obj && obj->getIdentifier() == id) return obj.get();
    }
    return nullptr;
}

Object* findAnyObject(TestSupport::BootedEngineHarness& h, const std::string& id) {
    for (const auto& z : h.zones.zones()) {
        if (!z) continue;
        if (auto* o = findObject(*z, id)) return o;
    }
    return nullptr;
}

int asInt(Singular& s, const char* name, int fallback = -999) {
    PropertyValue v;
    if (!s.getDynamicProperty(name, v)) return fallback;
    if (const int* i = std::get_if<int>(&v)) return *i;
    double d = 0.0;
    return propertyValueToNumber(v, d) ? static_cast<int>(d) : fallback;
}

bool asBool(Singular& s, const char* name) {
    PropertyValue v;
    if (!s.getDynamicProperty(name, v)) return false;
    if (const bool* b = std::get_if<bool>(&v)) return *b;
    double d = 0.0;
    return propertyValueToNumber(v, d) && d != 0.0;
}

std::string asString(Singular& s, const char* name) {
    PropertyValue v;
    if (!s.getDynamicProperty(name, v)) return "";
    if (const std::string* st = std::get_if<std::string>(&v)) return *st;
    return "";
}

void fire(LawManager& laws, const std::string& eventType, Singular* subject = nullptr) {
    Core::EventBus::instance().publish(ECA::Event{eventType, subject, nullptr, std::time(nullptr)});
    for (int i = 0; i < 4; ++i) {
        laws.tick();
    }
}

struct Scratch {
    fs::path path;
    ~Scratch() {
        SaveSystem::setSaveRoot("");
        std::error_code ec;
        fs::remove_all(path, ec);
    }
};
} // namespace

int main() {
    std::cout << "Running chess_conservatory_test (Chess + Chess2D + Chess3D unified)...\n";

    fs::path saves = "saves";
    if (!fs::exists(saves / "zones/ChessConservatory/zone.json")) {
        saves = fs::path("..") / "saves";
    }
    saves = fs::absolute(saves);

    // 1. Validate Conservatory hygiene (zero cubes, zero negative Y, zero Player forge, zero Zach Plush)
    const auto consPath = saves / "zones/ChessConservatory/zone.json";
    check(fs::exists(consPath), "ChessConservatory zone.json exists");
    if (!fs::exists(consPath)) return 1;

    nlohmann::json consJson = SaveSystem::readSaveData(consPath.string());
    int cubes = 0, negY = 0;
    bool playerForge = false, zachPlush = false;
    for (const auto& obj : consJson["world"]["objects"]) {
        if (obj.value("shapeKind", -1) == 0) ++cubes;
        if (obj.contains("center") && obj["center"].is_array() && obj["center"].size() == 3) {
            if (obj["center"][1].get<double>() < 0.0) ++negY;
        }
        if (obj.value("objectID", std::string{}) == "Zach") zachPlush = true;
        if (obj.contains("authors")) {
            for (const auto& a : obj["authors"]) {
                if (a.is_string() && a.get<std::string>() == "Player") playerForge = true;
            }
        }
    }
    check(cubes == 0, "ZERO ShapeKind::Cube anywhere in ChessConservatory");
    check(negY == 0, "ZERO negative-Y buried objects anywhere in ChessConservatory");
    check(!playerForge, "ZERO forged 'Player' authorship in ChessConservatory");
    check(!zachPlush, "ZERO fake 'Zach' Plush Object in ChessConservatory");
    check(consJson["lawRefs"].size() == 12, "all 12 Conservatory Law roots referenced");

    // 2. Copy all 4 Zones + their Law roots into isolated Scratch SaveRoot
    Scratch scratch{fs::temp_directory_path() /
        ("earthcall_chess_conservatory_" + std::to_string(
            std::chrono::steady_clock::now().time_since_epoch().count()))};

    for (const char* zid : {"Chess", "Chess2D", "Chess3D", "ChessConservatory"}) {
        const fs::path srcDir = saves / "zones" / zid;
        const fs::path dstDir = scratch.path / "zones" / zid;
        fs::create_directories(dstDir);
        const fs::path srcJson = srcDir / "zone.json";
        check(fs::exists(srcJson), std::string("source zone exists: ") + zid);
        if (!fs::exists(srcJson)) return 1;
        fs::copy_file(srcJson, dstDir / "zone.json");

        nlohmann::json zj = SaveSystem::readSaveData(srcJson.string());
        for (const auto& ref : zj["lawRefs"]) {
            if (!ref.is_string()) continue;
            const std::string lid = ref.get<std::string>();
            const fs::path srcLaw = saves / "laws" / lid / "law.json";
            const fs::path dstLaw = scratch.path / "laws" / lid / "law.json";
            if (fs::exists(srcLaw) && !fs::exists(dstLaw)) {
                fs::create_directories(dstLaw.parent_path());
                fs::copy_file(srcLaw, dstLaw);
            }
        }
    }

    SaveSystem::setSaveRoot(scratch.path.string());
    {
        TestSupport::BootedEngineHarness app;

        std::size_t consIdx = app.zones.zones().size();
        for (std::size_t i = 0; i < app.zones.zones().size(); ++i) {
            if (app.zones.zones()[i] && app.zones.zones()[i]->getIdentifier() == "ChessConservatory") {
                consIdx = i;
                break;
            }
        }
        check(consIdx < app.zones.zones().size(), "fresh boot discovers ChessConservatory");
        if (consIdx >= app.zones.zones().size()) return 1;

        check(app.zones.switchTo(consIdx), "switchTo(ChessConservatory) succeeds");
        auto& cons = *app.zones.zones()[consIdx];

        // Verify all 3 variant state objects live in Universe
        auto* stateChess   = findAnyObject(app, "state.chess");
        auto* stateChess2D = findAnyObject(app, "state.chess2d");
        auto* stateChess3D = findAnyObject(app, "state.chess3d");
        check(stateChess && stateChess2D && stateChess3D,
              "all 3 sovereign game state objects (Chess, Chess2D, Chess3D) are hydrated");

        auto* desk      = findObject(cons, "curator.desk");
        auto* banner    = findObject(cons, "ui.conservatory.spotlight");
        auto* gate      = findObject(cons, "projection.gate");
        auto* exChess   = findObject(cons, "exhibit.chess");
        auto* exChess2D = findObject(cons, "exhibit.chess2d");
        auto* exChess3D = findObject(cons, "exhibit.chess3d");
        auto* mar3D     = findObject(cons, "marquee.chess3d");
        auto* folChess  = findObject(cons, "folio.chess");
        auto* fol2D     = findObject(cons, "folio.chess2d");
        auto* fol3D     = findObject(cons, "folio.chess3d");
        check(desk && banner && gate && exChess && exChess2D && exChess3D && mar3D && folChess && fol2D && fol3D,
              "all Conservatory hall objects (desk, banner, gate, 3 exhibits, marquee, 3 folios) present");

        // ------------------------------------------------------------------
        // TEST 1: Distinct variant identities & epistemic disclosures
        // ------------------------------------------------------------------
        check(asInt(*exChess, "boardRank") == 2 && asInt(*exChess, "boardFiles") == 8 && asInt(*exChess, "boardLevels") == 1,
              "Chess exhibit declares 2D 8x8x1 geometry");
        check(asBool(*exChess, "hasEnPassant") && asBool(*exChess, "hasCastling"),
              "Chess exhibit declares en passant + castling ownership");
        check(asInt(*exChess2D, "boardRank") == 2 && !asBool(*exChess2D, "hasEnPassant"),
              "Chess2D exhibit declares 2D 8x8x1 with no en passant recorded");
        check(asInt(*exChess3D, "boardRank") == 3 && asInt(*exChess3D, "boardFiles") == 5 &&
                  asInt(*exChess3D, "boardLevels") == 5 && asBool(*exChess3D, "hasSpaceDiagonals") &&
                  asBool(*exChess3D, "hasVerticalAxis"),
              "Chess3D exhibit declares 3D 5x5x5 Raumschach with space diagonals + vertical axis");

        // ------------------------------------------------------------------
        // TEST 2: `share` mode — single Curator Spotlight cell drives banner!
        // ------------------------------------------------------------------
        fire(app.lawManager, "bind-conservatory-spotlight");
        check(desk->getPropertyCell(Earthcall::StringInterner::intern("activeVariant")) ==
                  banner->getPropertyCell(Earthcall::StringInterner::intern("variantIndex")) &&
                  desk->getPropertyCell(Earthcall::StringInterner::intern("activeVariant")).valid(),
              "Curator desk and Hall banner SHARE the exact same valid spotlight cell");

        fire(app.lawManager, "select-exhibit-chess3d");
        check(asInt(*desk, "activeVariant") == 2 && asInt(*banner, "variantIndex") == 2,
              "switching spotlight to Chess3D updates shared banner immediately");
        check(asString(*banner, "label") == "Chess3D (5x5x5 Raumschach)",
              "shared spotlight label updates through the same cell");

        // ------------------------------------------------------------------
        // TEST 3: `weak` mode — Live Marquee tracks live turns WITHOUT owning!
        // ------------------------------------------------------------------
        stateChess3D->setDynamicProperty("turn", PropertyValue{0});
        stateChess3D->setDynamicProperty("selectionActive", PropertyValue{false});
        fire(app.lawManager, "watch-live-chess3d");
        check(mar3D->getPropertyCellMode(Earthcall::StringInterner::intern("liveTurn")) ==
                  CellOwnershipMode::Weak,
              "marquee.chess3d.liveTurn uses non-owning Weak cell mode");

        stateChess3D->setDynamicProperty("turn", PropertyValue{1});
        check(asInt(*mar3D, "liveTurn") == 1,
              "weak marquee observes live Chess3D turn transition (0 -> 1)");

        // ------------------------------------------------------------------
        // TEST 4: `copy` mode + `bindTogether` + `afterWrite` — Frozen Folio!
        // ------------------------------------------------------------------
        stateChess3D->setDynamicProperty("turn", PropertyValue{1});
        stateChess3D->setDynamicProperty("selectedX", PropertyValue{2});
        stateChess3D->setDynamicProperty("selectedY", PropertyValue{3});
        stateChess3D->setDynamicProperty("selectedZ", PropertyValue{4});
        stateChess3D->setDynamicProperty("moveCount", PropertyValue{7});
        fire(app.lawManager, "archive-chess3d-folio");

        check(asInt(*fol3D, "folioRevision") == 1 && asBool(*fol3D, "hasSnapshot"),
              "first atomic Chess3D Folio archive succeeds (revision 1)");
        check(asInt(*fol3D, "turn") == 1 && asInt(*fol3D, "selectedZ") == 4 &&
                  asInt(*fol3D, "moveCount") == 7 && asInt(*fol3D, "boardLevels") == 5,
              "Chess3D Folio captures exact 5x5x5 snapshot");
        check(asString(*fol3D, "epistemicDisclosure").find("Raumschach") != std::string::npos,
              "Chess3D Folio preserves truthful epistemic disclosure");

        // Mutate live Chess3D — archived Folio MUST remain frozen!
        stateChess3D->setDynamicProperty("turn", PropertyValue{0});
        stateChess3D->setDynamicProperty("selectedZ", PropertyValue{0});
        stateChess3D->setDynamicProperty("moveCount", PropertyValue{8});
        check(asInt(*fol3D, "turn") == 1 && asInt(*fol3D, "selectedZ") == 4 &&
                  asInt(*fol3D, "moveCount") == 7,
              "frozen Folio snapshot does NOT drift when live Chess3D moves on");

        // ------------------------------------------------------------------
        // TEST 5: TransferPolicy partial denial inside `bindTogether` -> NO TORN REVISION!
        // ------------------------------------------------------------------
        auto& policy = TransferPolicy::instance();
        PolicyRule deny;
        deny.op = AccessOp::Read;
        deny.targetBearer = stateChess3D;
        deny.pathPattern = "selectedZ";
        deny.allow = false;
        deny.governingLaw = app.lawManager.find("law-conservatory-archive-chess3d");
        policy.addPolicyRule(deny);
        fire(app.lawManager, "archive-chess3d-folio");
        policy.clearPolicyRules();

        check(asInt(*fol3D, "folioRevision") == 1,
              "TransferPolicy partial denial keeps folioRevision at 1 (afterWrite did NOT fire)");
        check(asInt(*fol3D, "turn") == 1 && asInt(*fol3D, "moveCount") == 7,
              "TransferPolicy partial denial leaves ENTIRE previous Folio snapshot intact (zero torn writes)");

        // Retry after policy restores -> advances cleanly to revision 2!
        fire(app.lawManager, "archive-chess3d-folio");
        check(asInt(*fol3D, "folioRevision") == 2 && asInt(*fol3D, "turn") == 0 &&
                  asInt(*fol3D, "moveCount") == 8,
              "retry after policy restores advances Folio cleanly to revision 2");

        // Archive Chess and Chess2D independently
        stateChess->setDynamicProperty("turn", PropertyValue{0});
        stateChess2D->setDynamicProperty("turn", PropertyValue{1});
        fire(app.lawManager, "archive-chess-folio");
        fire(app.lawManager, "archive-chess2d-folio");
        check(asInt(*folChess, "folioRevision") == 1 && asInt(*fol2D, "folioRevision") == 1,
              "Chess and Chess2D archive independently into their own Folios");
        check(asInt(*folChess, "turn") == 0 && asInt(*fol2D, "turn") == 1,
              "independent Folios never overwrite each other's state");
        check(asString(*fol2D, "epistemicDisclosure").find("I wasn't told") != std::string::npos,
              "Chess2D Folio honestly discloses missing history ('I wasn't told')");

        // ------------------------------------------------------------------
        // TEST 6: Dimensional Honesty Guard — 8x8<->8x8 compatible, 5x5x5->8x8 REFUSED!
        // ------------------------------------------------------------------
        gate->setDynamicProperty("sourceRank", PropertyValue{2});
        gate->setDynamicProperty("sourceFiles", PropertyValue{8});
        gate->setDynamicProperty("sourceLevels", PropertyValue{1});
        gate->setDynamicProperty("targetRank", PropertyValue{2});
        gate->setDynamicProperty("targetFiles", PropertyValue{8});
        gate->setDynamicProperty("targetLevels", PropertyValue{1});
        fire(app.lawManager, "request-projection");
        check(asBool(*gate, "projectionAllowed") &&
                  asString(*gate, "projectionStatus") == "compatible-coordinates-only",
              "Chess (8x8x1) -> Chess2D (8x8x1) marked compatible-coordinates-only");

        gate->setDynamicProperty("sourceRank", PropertyValue{3});
        gate->setDynamicProperty("sourceFiles", PropertyValue{5});
        gate->setDynamicProperty("sourceLevels", PropertyValue{5});
        gate->setDynamicProperty("targetRank", PropertyValue{2});
        gate->setDynamicProperty("targetFiles", PropertyValue{8});
        gate->setDynamicProperty("targetLevels", PropertyValue{1});
        fire(app.lawManager, "request-projection");
        check(!asBool(*gate, "projectionAllowed") &&
                  asString(*gate, "projectionStatus") == "refused-dimension-mismatch",
              "Chess3D (5x5x5) -> Chess/Chess2D (8x8x1) REFUSED (no lossy flattening!)");
    }

    std::cout << "\nSummary: " << (checks - failures) << " / " << checks << " checks passed\n";
    return failures == 0 ? 0 : 1;
}
