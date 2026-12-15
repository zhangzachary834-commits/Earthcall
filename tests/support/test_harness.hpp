#include <unordered_set>
#include <stdexcept>
#pragma once

#include "support/save_tree_guard.hpp"

#include "ConstructedBeing/CategoryManager.hpp"
#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Person/Body/Body.hpp"
#include "Person/Person.hpp"
#include "Person/Soul/Soul.hpp"
#include "Singularity/Input/Interaction/InteractionChannel.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "ZonesOfEarth/SaveContext.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"

#include <glm/glm.hpp>
#include <algorithm>
#include <chrono>
#include <filesystem>
#include <fstream>
#include <functional>
#include <memory>
#include <string>
#include <vector>

extern MaterialManager materials;
extern CategoryManager categories;

namespace TestSupport {

struct TempSaveRoot {
    std::filesystem::path path;
    TempSaveRoot() {
        path = std::filesystem::temp_directory_path() /
               ("earthcall-test-save-" +
                std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
        std::filesystem::create_directories(path);
        SaveSystem::setSaveRoot(path.string());
    }
    ~TempSaveRoot() {
        SaveSystem::setSaveRoot("");
        std::error_code ignored;
        std::filesystem::remove_all(path, ignored);
    }
};

struct BootedEngineHarness {
    Core::Camera camera;
    MouseHandler mouseHandler;
    Soul soul;
    Body body;
    Person player;
    LawManager lawManager;
    ZoneManager zones;
    float currentColor[3]{1.0f, 1.0f, 1.0f};
    double worldTime{0.0};
    SaveContext ctx;
    Singularity::Input::InteractionChannel* interaction{nullptr};

    BootedEngineHarness(const std::string& playerName = "Player",
                        const std::string& bodyType = "humanoid",
                        bool hydrateAllZones = true)
        : soul(playerName),
          body(bodyType, "default"),
          player(std::move(soul), std::move(body), "default") {

        lawManager.connectToEventBus();
        LawManager::setLive(&lawManager);

        // 1. Sync register standard channels like InteractionChannel
        Singularity::Input::InteractionChannel::syncRegister(lawManager);
        interaction = Singularity::Input::InteractionChannel::find(lawManager);
        if (interaction) {
            interaction->setEnabled(true);
        }

        // 2. Wire ActiveZones providers matching real app boot (EngineInit.cpp)
        ActiveZones::instance().setProvider([this](std::vector<Singular*>& beings) {
            for (const auto& law : lawManager.getAll()) {
                if (law) beings.push_back(law.get());
            }
            for (const auto& material : materials.getAll()) {
                if (material) beings.push_back(material.get());
            }
            for (const auto& category : ::categories.getAll()) {
                if (category) beings.push_back(category.get());
            }
            beings.push_back(&player);
            // EngineInit exposes inactive Zones for named reach/governance.
            // Active Zones are natively harvested by ActiveZones.
            for (const auto& zone : zones.zones()) {
                if (!zone || ActiveZones::instance().isActive(zone.get())) continue;
                beings.push_back(zone.get());
                if (auto* field = zone->spatialRoot()) beings.push_back(field);
                for (const auto& field : zone->additionalSpatialFields())
                    if (field) beings.push_back(field.get());
            }
        });

        // 3. Setup SaveContext
        ctx.camera = &camera;
        ctx.mouseHandler = &mouseHandler;
        ctx.currentColor = currentColor;
        ctx.person = &player;
        ctx.lawManager = &lawManager;
        ctx.worldTime = &worldTime;
        ctx.unpackForAuthoring = false;

        // 4. Perform app boot hydration FIRST (matching Engine::initLogic boot sequence)
        zones.bindLive();
        zones.bindLawManager(&lawManager);
        if (hydrateAllZones) {
            zones.hydrateFromZoneStore();
        } else {
            // Isolated witnesses must not hydrate or mutate real authored saves.
            zones.addZone(std::make_shared<Zone>("Default", "default"));
        }
    }

    ~BootedEngineHarness() {
        // bindLive() is process-global too; a block-scoped harness must not
        // leave ZoneManager::live() pointing at its destroyed ZoneManager.
        zones.unbindLive();
        ActiveZones::instance().setProvider(nullptr);

        if (LawManager::live() == &lawManager) {
            LawManager::setLive(nullptr);
        }
    }

    void loadWorld(const std::string& filename) {
        zones.loadState(filename, ctx);
    }
};

// A test that needs an actually-authored world (chess_app.json, and
// whatever Zone identities that World names) used to point SaveSystem
// straight at the repo's real saves/ tree so the file would resolve, but
// BootedEngineHarness's constructor hydrates from that same root — every
// real Zone identity, not only the one the test cares about — and a
// subsequent load's "preserve unsaved work" write-back re-serialized ALL of
// them back to disk, silently drifting real save files by a few duplicate
// relation-event timestamps on every single test run. Confirmed and fixed
// 2026-09-07 after several `ctest` runs compounded into thousands of
// duplicate lines in the real saves/zones/Chess/zone.json.
//
// Pointing SaveSystem at a COPY of the tree instead (tried first) traded
// that bug for a different one nobody has fully explained: with an
// otherwise byte-identical copy of saves/zones, saves/homes, and
// saves/persons, chess_click_geometry_test still saw every piece at
// (0,0,0) and every Law answering conditions-failed, no matter which
// subdirectories were included. Rather than keep guessing which piece of
// state secretly depends on the tree's real absolute path, this instead
// runs the test against the REAL tree exactly as it always ran —
// unexplained differences have no surface to appear on — and protects it
// by backing up the save directories that get mutated beforehand and
// restoring them after. The supervising runner now covers abort/kill too;
// see save_tree_guard.hpp and the legacy test store isolation task.
inline std::string resolveRealWorldPath(const std::string& relativeWorldPath) {
    std::string filename = relativeWorldPath;
    if (!std::filesystem::exists(filename)) {
        const std::string alt = "../" + relativeWorldPath;
        if (std::filesystem::exists(alt)) filename = alt;
    }
    return filename;
}

// A deterministic content signature for a directory tree: every regular
// file's relative path + byte length + content hash, sorted, then hashed
// together. Two calls returning the same signature are strong evidence the
// tree is byte-identical — no need to keep a full copy around just to diff
// it. Not cryptographic (std::hash, not SHA-256): this defends against
// accidental drift in a test, not an adversary, so collision resistance
// isn't the point — the deps and code path for a real hash aren't worth
// adding to test-only plumbing that never leaves this process. An absent
// directory hashes to a distinct sentinel so "never existed" and "existed,
// now empty" don't collide.
//
// Sol (agent intercom, "Basic Pixel Changer Zone Identity Bug 9-7-26",
// 2026-09-09, Stage 0): "add a before/after tree hash or equivalent
// assertion so the test proves it restored the real identity tree even on
// early return/exception."
inline std::string hashDirectoryTree(const std::filesystem::path& dir) {
    std::error_code existsEc;
    if (!std::filesystem::exists(dir, existsEc)) return "ABSENT";
    std::vector<std::string> lines;
    std::error_code ec;
    for (auto it = std::filesystem::recursive_directory_iterator(
             dir, std::filesystem::directory_options::skip_permission_denied, ec);
         it != std::filesystem::recursive_directory_iterator(); it.increment(ec)) {
        if (ec) break;
        if (!it->is_regular_file(ec)) continue;
        std::ifstream in(it->path(), std::ios::binary);
        std::string content((std::istreambuf_iterator<char>(in)), std::istreambuf_iterator<char>());
        const std::string rel = std::filesystem::relative(it->path(), dir, ec).string();
        lines.push_back(rel + ":" + std::to_string(content.size()) + ":" +
                         std::to_string(std::hash<std::string>{}(content)));
    }
    std::sort(lines.begin(), lines.end());
    std::string joined;
    for (const auto& l : lines) { joined += l; joined += '\n'; }
    return std::to_string(lines.size()) + "#" + std::to_string(std::hash<std::string>{}(joined));
}


} // namespace TestSupport
