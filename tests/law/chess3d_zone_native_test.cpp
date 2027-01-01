#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ECA.hpp"
#include "json.hpp"
#include "support/test_harness.hpp"

#include <chrono>
#include <cmath>
#include <ctime>
#include <filesystem>
#include <iostream>
#include <string>

namespace {
int checks = 0;
int failures = 0;

void check(bool ok, const std::string& message) {
    ++checks;
    std::cout << (ok ? "  ok: " : "  FAILED: ") << message << '\n';
    if (!ok) ++failures;
}

Object* findObject(Zone& zone, const std::string& id) {
    for (const auto& object : zone.getOwnedObjects()) {
        if (object && object->getIdentifier() == id) return object.get();
    }
    return nullptr;
}

int asInt(Singular& being, const char* name, int fallback = -999) {
    PropertyValue value;
    if (!being.getDynamicProperty(name, value)) return fallback;
    if (const int* direct = std::get_if<int>(&value)) return *direct;
    double number = 0.0;
    return propertyValueToNumber(value, number) ? static_cast<int>(std::llround(number)) : fallback;
}

bool asBool(Singular& being, const char* name) {
    PropertyValue value;
    if (!being.getDynamicProperty(name, value)) return false;
    if (const bool* direct = std::get_if<bool>(&value)) return *direct;
    double number = 0.0;
    return propertyValueToNumber(value, number) && number != 0.0;
}

void click3D(LawManager& laws, Object* subject) {
    if (!subject) return;
    Core::EventBus::instance().publish(
        ECA::Event{"object-clicked", subject, nullptr, std::time(nullptr)});
    for (int i = 0; i < 6; ++i) {
        laws.tick();
    }
}

void moveTo(Object& piece, int gx, int gy, int gz) {
    piece.setDynamicProperty("gridX", PropertyValue{gx});
    piece.setDynamicProperty("gridY", PropertyValue{gy});
    piece.setDynamicProperty("gridZ", PropertyValue{gz});
    piece.setDynamicProperty("onBoard", PropertyValue{true});
    piece.setDynamicProperty("isSelected", PropertyValue{false});
}

void clearPieceOffBoard(Object& piece) {
    piece.setDynamicProperty("onBoard", PropertyValue{false});
    piece.setDynamicProperty("isSelected", PropertyValue{false});
    piece.setDynamicProperty("gridX", PropertyValue{-1});
    piece.setDynamicProperty("gridY", PropertyValue{-1});
    piece.setDynamicProperty("gridZ", PropertyValue{-1});
}

void resetState(Object& state, int turn) {
    state.setDynamicProperty("turn", PropertyValue{turn});
    state.setDynamicProperty("selectionActive", PropertyValue{false});
    state.setDynamicProperty("selectedX", PropertyValue{-1});
    state.setDynamicProperty("selectedY", PropertyValue{-1});
    state.setDynamicProperty("selectedZ", PropertyValue{-1});
    state.setDynamicProperty("gameOver", PropertyValue{false});
    state.setDynamicProperty("winner", PropertyValue{-1});
}

struct Scratch {
    std::filesystem::path path;
    ~Scratch() {
        SaveSystem::setSaveRoot("");
        std::error_code ec;
        std::filesystem::remove_all(path, ec);
    }
};
} // namespace

int main() {
    std::cout << "Running chess3d_zone_native_test (Raumschach 5x5x5)...\n";

    std::filesystem::path saves = "saves";
    if (!std::filesystem::exists(saves / "zones/Chess3D/zone.json")) {
        saves = std::filesystem::path("..") / "saves";
    }
    saves = std::filesystem::absolute(saves);
    const auto sourceZone = saves / "zones/Chess3D/zone.json";

    check(std::filesystem::exists(sourceZone), "Zone-native Chess3D identity exists");
    if (!std::filesystem::exists(sourceZone)) return 1;

    nlohmann::json zoneJson = SaveSystem::readSaveData(sourceZone.string());
    check(zoneJson.value("identifier", std::string{}) == "Chess3D",
          "identity is exactly Chess3D");
    check(zoneJson.contains("lawRefs") && zoneJson["lawRefs"].is_array() &&
              zoneJson["lawRefs"].size() == 20,
          "Chess3D names all 20 authored Law roots");
    check(zoneJson.contains("materials") && zoneJson["materials"].is_array() &&
              zoneJson["materials"].size() == 8,
          "Chess3D carries 8 visual materials in Zone identity");

    // Verify ZERO ShapeKind::Cube and ZERO negative-Y centroids across the entire Zone
    int cubeCount = 0;
    int negYCount = 0;
    bool foundPlayerForge = false;
    bool foundZachPlush = false;
    for (const auto& obj : zoneJson["world"]["objects"]) {
        if (obj.value("shapeKind", -1) == 0) ++cubeCount;
        if (obj.contains("center") && obj["center"].is_array() && obj["center"].size() == 3) {
            if (obj["center"][1].get<double>() < 0.0) ++negYCount;
        }
        const std::string oid = obj.value("objectID", std::string{});
        if (oid == "Zach") foundZachPlush = true;
        if (obj.contains("authors")) {
            for (const auto& a : obj["authors"]) {
                if (a.is_string() && a.get<std::string>() == "Player") foundPlayerForge = true;
            }
        }
    }
    check(cubeCount == 0, "ZERO ShapeKind::Cube beings anywhere in Chess3D");
    check(negYCount == 0, "ZERO negative-Y buried objects anywhere in Chess3D");
    check(!foundPlayerForge, "ZERO forged 'Player' authorship anywhere in Chess3D");
    check(!foundZachPlush, "ZERO fake 'Zach' Plush Object inside Chess3D");

    // Copy to isolated Scratch save root for self-contained boot
    Scratch scratch{std::filesystem::temp_directory_path() /
        ("earthcall_chess3d_zone_native_" + std::to_string(
            std::chrono::steady_clock::now().time_since_epoch().count()))};
    const auto targetZoneDir = scratch.path / "zones/Chess3D";
    std::filesystem::create_directories(targetZoneDir);
    std::filesystem::copy_file(sourceZone, targetZoneDir / "zone.json");

    std::size_t copiedRoots = 0;
    for (const auto& refJson : zoneJson["lawRefs"]) {
        if (!refJson.is_string()) continue;
        const std::string ref = refJson.get<std::string>();
        const auto sourceLaw = saves / "laws" / ref / "law.json";
        const auto targetLawDir = scratch.path / "laws" / ref;
        check(std::filesystem::exists(sourceLaw), "Law root exists: " + ref);
        if (!std::filesystem::exists(sourceLaw)) continue;
        std::filesystem::create_directories(targetLawDir);
        std::filesystem::copy_file(sourceLaw, targetLawDir / "law.json");
        ++copiedRoots;
    }
    check(copiedRoots == 20, "all 20 Chess3D Law roots copied into isolated SaveRoot");

    SaveSystem::setSaveRoot(scratch.path.string());
    {
        TestSupport::BootedEngineHarness harness;

        std::size_t chess3dIndex = harness.zones.zones().size();
        for (std::size_t i = 0; i < harness.zones.zones().size(); ++i) {
            const auto& z = harness.zones.zones()[i];
            if (z && z->getIdentifier() == "Chess3D") {
                chess3dIndex = i;
                break;
            }
        }
        check(chess3dIndex < harness.zones.zones().size(),
              "fresh boot discovers Chess3D from saves/zones alone");
        if (chess3dIndex >= harness.zones.zones().size()) return 1;

        check(harness.zones.switchTo(chess3dIndex), "Move to Zone commits Chess3D");
        auto active = harness.zones.zones()[chess3dIndex];

        std::size_t liveLaws = 0;
        for (const auto& refJson : zoneJson["lawRefs"]) {
            if (refJson.is_string() && harness.lawManager.find(refJson.get<std::string>())) {
                ++liveLaws;
            }
        }
        check(liveLaws == 20, "all 20 Zone-scoped Chess3D Laws are live");

        // Verify 125 cells and 40 pieces
        std::size_t cellCount = 0;
        for (int gz = 0; gz < 5; ++gz) {
            for (int gy = 0; gy < 5; ++gy) {
                for (int gx = 0; gx < 5; ++gx) {
                    auto* c = findObject(*active, "cell-" + std::to_string(gx) + "-" +
                                                      std::to_string(gy) + "-" + std::to_string(gz));
                    if (c && asInt(*c, "gridX") == gx && asInt(*c, "gridY") == gy && asInt(*c, "gridZ") == gz) {
                        ++cellCount;
                    }
                }
            }
        }
        check(cellCount == 125, "all 125 5x5x5 cells manifest with exact 3D coordinates");

        std::size_t pieceCount = 0;
        for (const auto& obj : active->getOwnedObjects()) {
            if (obj && obj->getIdentifier().rfind("piece-", 0) == 0 && asBool(*obj, "onBoard")) {
                ++pieceCount;
            }
        }
        check(pieceCount == 40, "all 40 Raumschach pieces manifest onBoard == true");

        Object* state = findObject(*active, "state.chess3d");
        check(state != nullptr, "state.chess3d present");
        if (!state) return 1;

        auto cell = [&](int x, int y, int z) {
            return findObject(*active, "cell-" + std::to_string(x) + "-" +
                                           std::to_string(y) + "-" + std::to_string(z));
        };

        // ------------------------------------------------------------------
        // TEST 1: Authentic opening — White Pawn vertical +Z climb!
        // White pawn at (0, 1, 0) climbs straight UP to (0, 1, 2)? No, only 1 step (0, 1, 0)->(0, 1, 1)
        // Wait: (0, 1, 1) already has a White pawn! So move (0, 1, 1) -> (0, 1, 2) straight UP to Level 3!
        // ------------------------------------------------------------------
        Object* wp011 = findObject(*active, "piece-white-pawn-0-1-1");
        check(wp011 != nullptr, "White pawn a2 (Level 2) exists");
        click3D(harness.lawManager, wp011);
        check(asBool(*wp011, "isSelected") && asBool(*state, "selectionActive"),
              "clicking White pawn selects it and activates selection");
        check(std::fabs(wp011->getPosition().y - (0.65 + 1 * 2.0 + 0.29 + 0.35)) < 0.05,
              "selected piece lifts vertically by +0.35m in 3D");

        // Self-deselect and re-select
        click3D(harness.lawManager, wp011);
        check(!asBool(*wp011, "isSelected") && !asBool(*state, "selectionActive"),
              "clicking selected piece again deselects it");
        click3D(harness.lawManager, wp011);
        check(asBool(*wp011, "isSelected"), "re-selecting White pawn succeeds");

        // Selection switch to friendly knight (1, 0, 0)
        Object* wn100 = findObject(*active, "piece-white-knight-1-0-0");
        click3D(harness.lawManager, wn100);
        check(!asBool(*wp011, "isSelected") && asBool(*wn100, "isSelected"),
              "clicking friendly Knight switches selection cleanly");

        // ------------------------------------------------------------------
        // TEST 2: True 3D Knight leap (1,0,0) -> (2,0,2) [dx=1, dy=0, dz=2, distSq=5]!
        // Leaps cleanly OVER Level 2!
        // ------------------------------------------------------------------
        click3D(harness.lawManager, cell(2, 0, 2));
        check(asInt(*wn100, "gridX") == 2 && asInt(*wn100, "gridY") == 0 && asInt(*wn100, "gridZ") == 2,
              "3D Knight leaps from (1,0,0) to (2,0,2) [dx=1, dy=0, dz=2, distSq=5]");
        check(asInt(*state, "turn") == 1, "turn advances to Black after legal 3D Knight leap");

        // ------------------------------------------------------------------
        // TEST 3: Black Pawn forward -Y step (2,3,3) -> (2,2,3)
        // ------------------------------------------------------------------
        Object* bp233 = findObject(*active, "piece-black-pawn-2-3-3");
        click3D(harness.lawManager, bp233);
        click3D(harness.lawManager, cell(2, 2, 3));
        check(asInt(*bp233, "gridX") == 2 && asInt(*bp233, "gridY") == 2 && asInt(*bp233, "gridZ") == 3,
              "Black pawn steps forward -Y from (2,3,3) to (2,2,3)");
        check(asInt(*state, "turn") == 0, "turn advances back to White");

        // ------------------------------------------------------------------
        // TEST 4: White Pawn blocked by friendly piece straight above (0,1,0)->(0,1,1) refused!
        // ------------------------------------------------------------------
        Object* wp010 = findObject(*active, "piece-white-pawn-0-1-0");
        click3D(harness.lawManager, wp010);
        click3D(harness.lawManager, wp011); // friendly pawn sitting directly above!
        check(asInt(*wp010, "gridZ") == 0 && asInt(*state, "turn") == 0,
              "White pawn cannot climb onto friendly pawn above it (selection switches)");
        // Switch back to wp011 and climb straight UP into empty Level 3!
        click3D(harness.lawManager, cell(0, 1, 2));
        check(asInt(*wp011, "gridX") == 0 && asInt(*wp011, "gridY") == 1 && asInt(*wp011, "gridZ") == 2,
              "White pawn climbs straight UP +Z from (0,1,1) to (0,1,2) into Level 3");
        check(asInt(*state, "turn") == 1, "turn advances to Black after vertical pawn climb");

        // ------------------------------------------------------------------
        // TEST 5: True 3D Unicorn space diagonal! (and path blocking!)
        // Clear test lane: put White Unicorn at (0,0,0), test blocker at (1,1,1), target (2,2,2).
        // ------------------------------------------------------------------
        Object* wu = findObject(*active, "piece-white-unicorn-1-0-1");
        Object* bpBlock = findObject(*active, "piece-black-pawn-0-3-3");
        Object* wr = findObject(*active, "piece-white-rook-0-0-0");
        Object* wb = findObject(*active, "piece-white-bishop-0-0-1");
        Object* wq = findObject(*active, "piece-white-queen-2-0-1");
        Object* wk = findObject(*active, "piece-white-king-2-0-0");
        Object* bk = findObject(*active, "piece-black-king-2-4-4");
        Object* bpTarget = findObject(*active, "piece-black-pawn-4-3-3");
        check(wu && bpBlock && wr && wb && wq && wk && bk && bpTarget, "key test pieces exist");

        // Clear all pieces except our controlled test actors for crisp algebraic proofs
        for (const auto& obj : active->getOwnedObjects()) {
            if (obj && obj->getIdentifier().rfind("piece-", 0) == 0) {
                clearPieceOffBoard(*obj);
            }
        }
        moveTo(*wu, 0, 0, 0);
        moveTo(*bpBlock, 1, 1, 1);
        resetState(*state, 0);

        // Unicorn BLOCKED by piece at (1,1,1) trying to go (0,0,0) -> (2,2,2)!
        click3D(harness.lawManager, wu);
        click3D(harness.lawManager, cell(2, 2, 2));
        check(asInt(*wu, "gridX") == 0 && asInt(*wu, "gridY") == 0 && asInt(*wu, "gridZ") == 0,
              "Unicorn space-diagonal (0,0,0)->(2,2,2) BLOCKED by piece at (1,1,1)");
        check(asInt(*state, "turn") == 0, "blocked Unicorn move does not advance turn");

        // Remove blocker: Unicorn now flies along TRUE 3D space diagonal (0,0,0)->(3,3,3)!
        clearPieceOffBoard(*bpBlock);
        click3D(harness.lawManager, cell(3, 3, 3));
        check(asInt(*wu, "gridX") == 3 && asInt(*wu, "gridY") == 3 && asInt(*wu, "gridZ") == 3,
              "Unicorn glides cleanly along true 3D space diagonal (0,0,0)->(3,3,3)");

        // Unicorn REFUSES orthogonal move (3,3,3)->(3,3,1)!
        resetState(*state, 0);
        click3D(harness.lawManager, wu);
        click3D(harness.lawManager, cell(3, 3, 1));
        check(asInt(*wu, "gridZ") == 3,
              "Unicorn refuses pure Z-axis move (3,3,3)->(3,3,1)");

        // ------------------------------------------------------------------
        // TEST 6: Rook vertical Z-ray + Z-axis path blocking!
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wu);
        moveTo(*wr, 2, 2, 0);
        moveTo(*bpBlock, 2, 2, 2);
        resetState(*state, 0);
        click3D(harness.lawManager, wr);
        click3D(harness.lawManager, cell(2, 2, 4));
        check(asInt(*wr, "gridZ") == 0,
              "Rook vertical ray (2,2,0)->(2,2,4) BLOCKED by piece at (2,2,2)");
        clearPieceOffBoard(*bpBlock);
        click3D(harness.lawManager, cell(2, 2, 4));
        check(asInt(*wr, "gridZ") == 4,
              "Rook slides cleanly straight UP Z-axis (2,2,0)->(2,2,4)");

        // ------------------------------------------------------------------
        // TEST 7: Bishop XZ plane-diagonal (1,2,0)->(4,2,3) & refuses 3D space diagonal!
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wr);
        moveTo(*wb, 1, 2, 0);
        resetState(*state, 0);
        click3D(harness.lawManager, wb);
        click3D(harness.lawManager, cell(3, 4, 2)); // space diagonal!
        check(asInt(*wb, "gridX") == 1 && asInt(*wb, "gridY") == 2 && asInt(*wb, "gridZ") == 0,
              "Bishop refuses 3D space diagonal (Unicorn's exclusive move)");
        click3D(harness.lawManager, cell(4, 2, 3)); // XZ plane diagonal: dx=3, dy=0, dz=3
        check(asInt(*wb, "gridX") == 4 && asInt(*wb, "gridY") == 2 && asInt(*wb, "gridZ") == 3,
              "Bishop glides cleanly along XZ plane diagonal (1,2,0)->(4,2,3)");

        // ------------------------------------------------------------------
        // TEST 8: Queen executes space diagonal + captures enemy piece onto visible rack!
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wb);
        moveTo(*wq, 0, 0, 0);
        moveTo(*bpTarget, 2, 2, 2);
        resetState(*state, 0);
        click3D(harness.lawManager, wq);
        click3D(harness.lawManager, bpTarget);
        check(asInt(*wq, "gridX") == 2 && asInt(*wq, "gridY") == 2 && asInt(*wq, "gridZ") == 2,
              "Queen captures enemy along 3D space diagonal (0,0,0)->(2,2,2)");
        check(!asBool(*bpTarget, "onBoard"), "captured Black pawn marked onBoard == false");
        check(std::fabs(bpTarget->getPosition().x - 4.8) < 0.05 && bpTarget->getPosition().y >= 0.8,
              "captured Black pawn parked visibly on Black gallery rack (x=+4.8, y>=0.8)");
        check(asInt(*state, "whiteCaptures") == 1, "whiteCaptures counter incremented to 1");

        // ------------------------------------------------------------------
        // TEST 9: 3D Knight refuses illegal diagonal/corner jump (distSq=3)
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wq);
        moveTo(*wn100, 1, 1, 1);
        resetState(*state, 0);
        click3D(harness.lawManager, wn100);
        click3D(harness.lawManager, cell(2, 2, 2)); // distSq = 1+1+1 = 3 != 5
        check(asInt(*wn100, "gridX") == 1 && asInt(*wn100, "gridY") == 1 && asInt(*wn100, "gridZ") == 1,
              "Knight refuses illegal (1,1,1) corner hop (distSq=3 != 5)");

        // ------------------------------------------------------------------
        // TEST 10: White Pawn YZ diagonal capture (0,3,3)->(0,4,4) + PROMOTION to Queen!
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wn100);
        moveTo(*wp010, 0, 3, 3);
        moveTo(*bpBlock, 0, 4, 4);
        resetState(*state, 0);
        click3D(harness.lawManager, wp010);
        click3D(harness.lawManager, bpBlock);
        check(asInt(*wp010, "gridX") == 0 && asInt(*wp010, "gridY") == 4 && asInt(*wp010, "gridZ") == 4,
              "White pawn captures diagonally in YZ plane (0,3,3)->(0,4,4)");
        check(asInt(*wp010, "chessRole") == 4,
              "White pawn reaching far upper corner (y=4, z=4) auto-promotes to Queen");

        // ------------------------------------------------------------------
        // TEST 11: King 3D diagonal move + King capture ends the game!
        // ------------------------------------------------------------------
        clearPieceOffBoard(*wp010);
        moveTo(*wk, 2, 2, 2);
        moveTo(*bk, 3, 3, 3);
        resetState(*state, 0);
        click3D(harness.lawManager, wk);
        click3D(harness.lawManager, bk);
        check(asInt(*wk, "gridX") == 3 && asInt(*wk, "gridY") == 3 && asInt(*wk, "gridZ") == 3,
              "King moves along 3D diagonal corner (2,2,2)->(3,3,3) and captures enemy King");
        check(!asBool(*bk, "onBoard"), "captured Black King removed from board");
        check(asBool(*state, "gameOver") && asInt(*state, "winner") == 0,
              "capturing enemy King sets gameOver == true and winner == White (0)");

        // Post-game click refused!
        click3D(harness.lawManager, wk);
        click3D(harness.lawManager, cell(2, 2, 2));
        check(asInt(*wk, "gridX") == 3, "gameOver == true refuses further clicks/moves");
    }

    std::cout << "\nSummary: " << (checks - failures) << " / " << checks << " checks passed\n";
    return failures == 0 ? 0 : 1;
}
