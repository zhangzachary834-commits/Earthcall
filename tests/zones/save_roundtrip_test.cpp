// The Person's save/load office is saveStateWithLog (Quick Save / Save As)
// then loadState of the json sidecar. Existing tests never called that pair:
// world_switch uses saveState (a direct JSON write), observation uses
// dump_test_save, object_roundtrip serializes one Object, law_persistence
// round-trips LawManager JSON. A green suite could not see:
//   - saveStateWithLog skipping index 0 and 1 (baseline cube/ground that no
//     longer live in the Zone), so the top-level objects fallback lost the
//     first two beings a Person spawned
//   - loadState moving the camera and not Person.position, so the next
//     LocomotionChannel step snapped the view back
//   - json + .ecsave of the same stem listing as two worlds
// This test calls those two methods, which is what the Assets console calls.

#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Person/Person.hpp"
#include "Person/Soul/Soul.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Storage/Serialization/SessionSemanticRoots.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/SaveContext.hpp"
#include "ZonesOfEarth/HomesOfEarth/Home.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "json.hpp"

#include <glm/gtc/matrix_transform.hpp>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iterator>
#include <iostream>
#include <memory>
#include <string>

namespace {

int g_checks = 0;
int g_failures = 0;

void check(bool condition, const std::string& description) {
    ++g_checks;
    if (!condition) {
        ++g_failures;
        std::cout << "  FAILED: " << description << std::endl;
        return;
    }
    std::cout << "  ok: " << description << std::endl;
}

std::shared_ptr<Object> makeCube(const std::string& id, const glm::vec3& p) {
    auto obj = std::make_shared<Object>();
    obj->setShape(Object::ShapeKind::Cube);
    obj->setObjectID(id);
    obj->setTransform(glm::translate(glm::mat4(1.0f), p));
    return obj;
}

std::size_t countId(const ZoneManager& mgr, const std::string& id) {
    std::size_t n = 0;
    for (const auto& z : mgr.zones()) {
        if (!z) continue;
        for (const auto& o : z->getOwnedObjects()) {
            if (o && o->getIdentifier() == id) ++n;
        }
    }
    return n;
}

glm::vec3 objectPos(const ZoneManager& mgr, const std::string& id) {
    for (const auto& z : mgr.zones()) {
        if (!z) continue;
        for (const auto& o : z->getOwnedObjects()) {
            if (o && o->getIdentifier() == id) return o->getPosition();
        }
    }
    return glm::vec3(0.0f);
}

} // namespace

int main() {
    std::cout << "============================================================\n";
    std::cout << "Running save round-trip (Person Save As / Load path)...\n";
    std::cout << "============================================================\n";

    auto sandbox = std::filesystem::temp_directory_path() / "earthcall_save_roundtrip";
    std::filesystem::remove_all(sandbox);
    std::filesystem::create_directories(sandbox / "worlds");
    SaveSystem::setSaveRoot(sandbox.string());

    Soul soul("Player");
    Body body("humanoid", "default");
    Person player(std::move(soul), std::move(body), "default");
    Core::Camera camera;
    camera.pos = glm::vec3(4.0f, 6.0f, 8.0f);
    MouseHandler mouse;
    LawManager laws;
    float color[3] = {1.0f, 0.5f, 0.25f};
    double worldTime = 33.0;
    SaveContext ctx;
    ctx.camera = &camera;
    ctx.mouseHandler = &mouse;
    ctx.currentColor = color;
    ctx.person = &player;
    ctx.lawManager = &laws;
    ctx.worldTime = &worldTime;

    ZoneManager mgr;
    auto sanctum = std::make_shared<Zone>("Sanctum of Beginnings", "default");
    sanctum->addObject(makeCube("first-spawned", glm::vec3(1.0f, 0.0f, 0.0f)));
    sanctum->addObject(makeCube("second-spawned", glm::vec3(2.0f, 0.0f, 0.0f)));
    sanctum->addObject(makeCube("third-spawned", glm::vec3(3.0f, 0.0f, 0.0f)));
    mgr.addZone(sanctum);
    auto home = std::make_shared<Home>("Home", "default");
    home->setOwner(player.getIdentifier());
    mgr.addZone(home);

    mgr.saveStateWithLog("roundtrip_world", ctx);
    check(mgr.getSaveLoadState().lastSaveReport.find("SAVE FAILED") == std::string::npos &&
              !mgr.getSaveLoadState().lastSaveReport.empty(),
          "saveStateWithLog wrote a report and did not refuse");

    const auto sessionPath = sandbox / "worlds" / "roundtrip_world.ecsave";
    const auto legacyEcformPath = sandbox / "worlds" / "legacy_player_body.json";
    check(std::filesystem::exists(sessionPath), "Save As writes the .ecsave semantic file");

    // Invariant 4 (Sol, agent intercom "Basic Pixel Changer Zone Identity
    // Bug 9-7-26", 2026-09-09): saveStateWithLog commits matter under a
    // content-addressed generation name coupled to the .ecsave's own
    // "matterGeneration" metadata, not a fixed "<stem>.ecmatter" name.
    std::filesystem::path ecmatterPath;
    {
        nlohmann::json genJ = SaveSystem::readSaveData(sessionPath.string());
        const std::string snapshotId = genJ.value("matterGeneration", nlohmann::json{}).value("snapshotId", std::string{});
        check(!snapshotId.empty(), "Save As names a matterGeneration");
        ecmatterPath = sandbox / "worlds" / ("roundtrip_world." + snapshotId + ".ecmatter");
    }
    check(std::filesystem::exists(ecmatterPath), "Save As writes the binary .ecmatter under its generation name");
    check(std::filesystem::exists(sandbox / "zones" / "Sanctum of Beginnings" / "zone.ecform"),
          "Save As also writes the Sanctum identity under saves/zones/");
    check(std::filesystem::exists(sandbox / "homes" / "Home" / "home.ecform"),
          "Save As writes Home under saves/homes/, not as a Zone file");

    {
        nlohmann::json j = SaveSystem::readSaveData(sessionPath.string());
        check(j.contains("objects") && j["objects"].is_array() && j["objects"].size() == 3,
              "top-level objects array keeps all three spawns (not skip-2)");
        std::size_t zoneObjs = 0;
        if (j.contains(kSemanticRootsKey) && j[kSemanticRootsKey].contains("zones") && j[kSemanticRootsKey]["zones"].is_array() && !j[kSemanticRootsKey]["zones"].empty()) {
            const auto& w = j[kSemanticRootsKey]["zones"][0]["world"];
            if (w.contains("objects") && w["objects"].is_array())
                zoneObjs = w["objects"].size();
        }
        check(zoneObjs == 3, "zone world JSON also keeps all three spawns");
        check(j.value("currentZone", 99) == 0, "saved currentZone is the Sanctum");
        check(j.contains(kSemanticRootsKey) &&
                  j[kSemanticRootsKey].contains("person") &&
                  j[kSemanticRootsKey]["person"].contains("body"),
              "new sessions write the semantic Person root envelope");
        check(!j.contains("person"),
              "current sessions do not duplicate the Person root at top level");
        check(!j.contains("playerBody"),
              "new sessions retire the duplicate legacy playerBody writer");

        // Old files carry Body directly at the session root. The current
        // reader must keep this bridge until every authored save predates it.
        nlohmann::json legacy = j;
        legacy["playerBody"] = legacy[kSemanticRootsKey]["person"]["body"];
        legacy["playerBody"]["height"] = 2.75f;
        legacy.erase(kSemanticRootsKey);
        std::ofstream legacyOut(legacyEcformPath);
        legacyOut << legacy.dump(2);
    }

    auto listed = SaveSystem::listWorlds(SaveSystem::SaveType::WORLD);
    std::size_t rows = 0;
    std::string listedPath;
    for (const auto& w : listed) {
        if (w.label != "roundtrip_world") continue;
        ++rows;
        listedPath = w.path;
    }
    check(rows == 1, "ecsave and ecmatter of one stem are one list row");
    check(listedPath.size() >= 7 &&
              listedPath.compare(listedPath.size() - 7, 7, ".ecsave") == 0,
          "the list prefers the semantic .ecsave");

    player.position() = glm::vec3(100.0f, 0.0f, 100.0f);
    camera.pos = glm::vec3(0.0f, 0.0f, 0.0f);
    worldTime = 0.0;
    // Per-Zone serialization pathway proof 6 (Claude Sonnet 5.5, 2026-10-07):
    // legacy session files stay readable and are NEVER rewritten merely by
    // being loaded. Snapshot the bytes of the session trio, load, compare.
    const auto slurpBytes = [](const std::filesystem::path& path) {
        std::ifstream in(path, std::ios::binary);
        return std::string((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
    };
    const std::string sessionBefore = slurpBytes(sessionPath);
    const std::string matterBefore = slurpBytes(ecmatterPath);
    const std::string legacyBefore = slurpBytes(legacyEcformPath);
    mgr.loadState(sessionPath.string(), ctx);
    check(!sessionBefore.empty() && slurpBytes(sessionPath) == sessionBefore,
          "loading a session leaves its .ecsave byte-identical");
    check(!matterBefore.empty() && slurpBytes(ecmatterPath) == matterBefore,
          "loading a session leaves its .ecmatter byte-identical");
    check(!legacyBefore.empty() && slurpBytes(legacyEcformPath) == legacyBefore,
          "loading a session leaves other legacy world files untouched");

    check(countId(mgr, "first-spawned") == 1, "load restores the first spawned being");
    check(countId(mgr, "second-spawned") == 1, "load restores the second spawned being");
    check(countId(mgr, "third-spawned") == 1, "load restores the third spawned being");
    check(glm::length(objectPos(mgr, "first-spawned") - glm::vec3(1.0f, 0.0f, 0.0f)) < 1e-3f,
          "first spawned being kept its position");
    check(mgr.currentIndex() == 0, "load restores the saved current Zone");

    const float eyeH = player.getBody().getEyeHeight();
    const glm::vec3 expectedPerson = camera.pos - glm::vec3(0.0f, eyeH, 0.0f);
    check(glm::distance(player.position(), expectedPerson) < 1e-3f,
          "Person.position matches camera after loadState so locomotion will not snap the view");
    check(glm::distance(camera.pos, glm::vec3(4.0f, 6.0f, 8.0f)) < 1e-3f,
          "camera returns to the saved viewpoint");

    player.getBody().height = 1.0f;
    mgr.loadState(legacyEcformPath.string(), ctx);
    check(std::fabs(player.getBody().height - 2.75f) < 1e-3f,
          "legacy playerBody remains readable after the writer retires");

    player.position() = glm::vec3(50.0f, 0.0f, 50.0f);
    mgr.loadState((sandbox / "worlds" / "roundtrip_world.ecform").string(), ctx);
    check(countId(mgr, "first-spawned") == 1 &&
              countId(mgr, "second-spawned") == 1 &&
              countId(mgr, "third-spawned") == 1,
          "loading through the old .ecform path restores the same three beings");
    check(glm::distance(player.position(), camera.pos - glm::vec3(0.0f, eyeH, 0.0f)) < 1e-3f,
          "Person is settled after an old-path load too");

    mgr.switchTo(1);
    check(mgr.active().name() == "Home", "switched to Home before the second save");
    check(countId(mgr, "first-spawned") == 1,
          "switchTo Home does not steal Sanctum's objects");
    mgr.saveStateWithLog("saved_from_home", ctx);
    player.position() = glm::vec3(70.0f, 0.0f, 70.0f);
    mgr.loadState((sandbox / "worlds" / "saved_from_home.ecform").string(), ctx);
    check(mgr.currentIndex() == 1, "load restores Home as the current Zone");
    check(countId(mgr, "first-spawned") == 1 &&
              countId(mgr, "second-spawned") == 1 &&
              countId(mgr, "third-spawned") == 1,
          "objects in a non-active Zone survive Save As / Load");

    std::filesystem::remove_all(sandbox);
    SaveSystem::setSaveRoot("");

    std::cout << "------------------------------------------------------------\n";
    std::cout << g_checks - g_failures << "/" << g_checks << " checks passed\n";
    if (g_failures > 0) {
        std::cout << "save_roundtrip_test: FAILED\n";
        return 1;
    }
    std::cout << "save_roundtrip_test: ALL OK\n";
    return 0;
}
