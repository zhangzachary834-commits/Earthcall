#include "Singularity/Storage/IdentityGroup.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
// Zone-native Save Zone isolation.
//
// Zach's required ordinary path is Creator Console -> Zones -> Move to Zone
// -> Save Zone. A save of one Zone must not rewrite every other Zone and must
// not mint/update a conglomerate saves/worlds session file. This test guards
// the storage boundary beneath that button, independently of ImGui.

#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"

#include <glm/gtc/matrix_transform.hpp>

#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <memory>
#include <string>

namespace {

int g_checks = 0;
int g_failures = 0;

void check(bool condition, const std::string& description) {
    ++g_checks;
    if (!condition) {
        ++g_failures;
        std::cout << "  FAILED: " << description << '\n';
    } else {
        std::cout << "  ok: " << description << '\n';
    }
}

std::shared_ptr<Object> makeCube(const std::string& id, const glm::vec3& position) {
    auto object = std::make_shared<Object>();
    object->setShape(Object::ShapeKind::Cube);
    object->setObjectID(id);
    object->setTransform(glm::translate(glm::mat4(1.0f), position));
    return object;
}

std::string readBytes(const std::filesystem::path& path) {
    std::ifstream input(path, std::ios::binary);
    return std::string(std::istreambuf_iterator<char>(input),
                       std::istreambuf_iterator<char>());
}

bool containsObjectId(const std::filesystem::path& path, const std::string& id) {
    nlohmann::json document = SaveSystem::readSaveData(path.string());
    if (document.is_null()) return false;
    const nlohmann::json* arr = nullptr;
    if (document.contains("world") && document["world"].is_object() &&
        document["world"].contains("objects") && document["world"]["objects"].is_array()) {
        arr = &document["world"]["objects"];
    } else if (document.contains("objects") && document["objects"].is_array()) {
        arr = &document["objects"];
    }
    if (!arr) return false;
    for (const auto& object : *arr) {
        if (object.value("objectID", std::string{}) == id ||
            object.value("id", std::string{}) == id ||
            object.value("identifier", std::string{}) == id) {
            return true;
        }
    }
    return false;
}

bool hasAnyRegularFile(const std::filesystem::path& directory) {
    std::error_code ec;
    if (!std::filesystem::exists(directory, ec)) return false;
    for (const auto& entry : std::filesystem::directory_iterator(directory, ec)) {
        if (ec) return false;
        if (entry.is_regular_file()) return true;
    }
    return false;
}

} // namespace

int main() {
    std::cout << "============================================================\n";
    std::cout << "Running Zone-native Save Zone isolation...\n";
    std::cout << "============================================================\n";

    const auto sandbox =
        std::filesystem::temp_directory_path() / "earthcall_zone_native_save_isolation";
    std::filesystem::remove_all(sandbox);
    std::filesystem::create_directories(sandbox);
    SaveSystem::setSaveRoot(sandbox.string());

    ZoneManager manager;

    auto alpha = std::make_shared<Zone>("Alpha", "strict");
    alpha->addObject(makeCube("alpha-before", glm::vec3(1.0f, 0.0f, 0.0f)));
    manager.addZone(alpha);

    auto beta = std::make_shared<Zone>("Beta", "strict");
    beta->addObject(makeCube("beta-stable", glm::vec3(7.0f, 0.0f, 0.0f)));
    manager.addZone(beta);

    // Seed both identities through the compatibility bulk writer. The test's
    // subject begins after this point: one Zone changes, one Zone is saved.
    manager.persistZones();

    const auto alphaPath = sandbox / "zones" / "Alpha" / "zone.ecform";
    const auto betaPath = sandbox / "zones" / "Beta" / "zone.ecform";
    check(std::filesystem::exists(alphaPath), "bulk seed created Alpha identity");
    check(std::filesystem::exists(betaPath), "bulk seed created Beta identity");

    const std::string betaBefore = readBytes(betaPath);
    const std::string alphaBefore = readBytes(alphaPath);

    alpha->addObject(makeCube("alpha-after", glm::vec3(3.0f, 0.0f, 0.0f)));

    // _currentIndex begins at zero, so this is exactly the storage call used
    // by Creator Console's Save Zone button for active Alpha.
    check(manager.persistActiveZone(), "Save Zone succeeds for active Alpha");

    const std::string alphaAfter = readBytes(alphaPath);
    const std::string betaAfter = readBytes(betaPath);

    check(alphaAfter != alphaBefore, "Alpha identity changes after Alpha is edited and saved");
    check(containsObjectId(alphaPath, "alpha-after"),
          "Alpha's newly authored being is present in Alpha identity");
    check(betaAfter == betaBefore,
          "Beta identity remains byte-for-byte unchanged when Alpha is saved");
    check(containsObjectId(betaPath, "beta-stable"),
          "Beta's authored being remains present after Alpha-only save");

    check(!hasAnyRegularFile(sandbox / "worlds"),
          "Save Zone creates no conglomerate saves/worlds session file");
    check(!manager.persistZone(9999), "invalid Zone index is refused loudly");

    const auto alphaSaved=readBytes(alphaPath);
    alpha->addObject(makeCube("alpha-group",glm::vec3(3.0f)));
    beta->addObject(makeCube("beta-group",glm::vec3(4.0f)));
    const auto marker=sandbox/".zone-group-v1";
    check(!manager.persistZoneGroup({0,9999}) && !manager.persistZoneGroup({0,0}) &&
          readBytes(alphaPath)==alphaSaved && readBytes(betaPath)==betaBefore &&
          !std::filesystem::exists(marker),"Failed preflight leaves both identities untouched");
    check(manager.persistZoneGroup({0,1}) && containsObjectId(alphaPath,"alpha-group") &&
          containsObjectId(betaPath,"beta-group") && !std::filesystem::exists(marker),
          "Both prepared identities published and journal retired");
    SaveSystem::IdentityGroup plan;
    plan.zones={{"Alpha",SaveSystem::readZoneIdentity("Alpha")},
                {"Beta",SaveSystem::readZoneIdentity("Beta")}};
    plan.laws={{"shared",{{"identifier","shared"},{"value",1}}},
               {"shared",{{"identifier","shared"},{"value",2}}}};
    check(!SaveSystem::publishIdentityGroup(plan) && !SaveSystem::lawIdentityExists("shared") &&
          !std::filesystem::exists(marker),"Conflicting shared roots refuse before publication");
    plan.laws.back()=plan.laws.front();
    plan.materials={{"material.pigment",{{"name","pigment"}}}};
    check(SaveSystem::publishIdentityGroup(plan) && SaveSystem::readLawIdentity("shared").at("value")==1 &&
          SaveSystem::readMaterialIdentity("material.pigment").at("name")=="pigment",
          "Identical roots coalesce and both dependency codecs round trip");
    const auto stable=readBytes(alphaPath);
    { std::ofstream damaged(marker); damaged<<"broken journal"; }
    check(!SaveSystem::recoverIdentityGroup() && !manager.persistZone(0) &&
          readBytes(alphaPath)==stable && readBytes(marker)=="broken journal",
          "Damaged journal blocks publication and remains available for diagnosis");
    std::filesystem::remove_all(sandbox);

    std::cout << "============================================================\n";
    std::cout << (g_failures == 0 ? "PASS" : "FAIL") << ": " << g_checks
              << " checks, " << g_failures << " failure(s)\n";
    std::cout << "============================================================\n";
    return g_failures == 0 ? 0 : 1;
}
