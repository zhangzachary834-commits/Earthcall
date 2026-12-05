#include "support/test_harness.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/SandboxPhysicsPresets.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <string>

static void check(bool cond, const std::string& what) {
    if (!cond) {
        std::printf("  FAILED: %s\n", what.c_str());
        std::exit(1);
    }
    std::printf("  ok: %s\n", what.c_str());
}

int main() {
    std::printf("Running SandboxPhysicsPresets kinematics laws test...\n");

    const char* expected[] = {
        "law-linear-gravity",
        "law-linear-kinematics",
        "law-angular-kinematics",
        "law-angular-damping",
        "law-gravity-tilt",
        "law-rolling-coupling",
    };

    // --- Isolated Preset Unit Verification ---
    {
        std::printf("--- Isolated Preset Unit Verification ---\n");
        Soul soul("PresetAuthor");
        Body body("humanoid", "default");
        Person author(std::move(soul), std::move(body), "default");

        const auto laws = SandboxPhysicsPresets::createKinematicsLaws(author);
        check(laws.size() == sizeof(expected) / sizeof(expected[0]),
              "exactly 6 authored kinematics sandbox laws minted");

        std::set<std::string> ids;
        for (const auto& law : laws) {
            check(!law->isFirstMover(), law->getIdentifier() + " is an AUTHORED law (not FirstMover)");
            check(law->isAuthored(), law->getIdentifier() + " is signed by author");
            ids.insert(law->getIdentifier());
        }
        for (const char* id : expected) {
            check(ids.count(id) == 1, std::string(id) + " is present and unique");
        }

        // Dynamic motion properties are authored per-object, not hardcoded on Object.
        auto obj = std::make_shared<Object>();
        check(obj->findProperty("angularVelocity") == nullptr,
              "fresh static Object does not carry angularVelocity");

        obj->setDynamicProperty("angularVelocity", PropertyValue(glm::vec3(0.0f, 90.0f, 0.0f)));
        obj->setDynamicProperty("centerOfMass", PropertyValue(glm::vec3(0.1f, 0.5f, 0.0f)));
        obj->findProperty("rotation")->setValue(glm::vec3(0.0f));

        std::shared_ptr<Law> kinLaw = nullptr;
        for (const auto& l : laws) {
            if (l->getIdentifier() == "law-angular-kinematics") kinLaw = l;
        }
        check(kinLaw != nullptr, "found law-angular-kinematics");

        Universe::instance().setClock(0.5, 0.5);
        auto res = kinLaw->applyTo(*obj);
        check(res == Law::ApplicationResult::Applied, "law-angular-kinematics applied to dynamic object");

        auto rotVal = obj->findProperty("rotation")->value();
        const auto* rot = std::get_if<glm::vec3>(&rotVal);
        check(rot != nullptr && std::abs(rot->y - 45.0f) < 1e-2f,
              "law-angular-kinematics flows angularVelocity into rotation: 90 deg/s * 0.5s = 45 deg");

        // Static object without angularVelocity must NOT pass the Law's condition.
        auto staticObj = std::make_shared<Object>();
        check(kinLaw->applyTo(*staticObj) == Law::ApplicationResult::ConditionsFailed,
              "law-angular-kinematics leaves static objects untouched");
    }

    // --- Booted Harness + On-Demand Preset Seeding Verification ---
    {
        std::printf("--- Booted Harness On-Demand Seeding Verification ---\n");
        TestSupport::BootedEngineHarness harness("Player", "humanoid", false);

        // Boot must NOT unconditionally auto-inject sandbox kinematics laws.
        check(harness.lawManager.find("law-angular-kinematics") == nullptr,
              "sandbox kinematics laws are not auto-injected at engine boot");

        const std::size_t seeded =
            SandboxPhysicsPresets::seedKinematicsLaws(harness.lawManager, harness.player);
        check(seeded == 6, "seedKinematicsLaws registers all 6 authored sandbox laws");
        check(SandboxPhysicsPresets::seedKinematicsLaws(harness.lawManager, harness.player) == 0,
              "seedKinematicsLaws is idempotent");

        auto testObj = std::make_shared<Object>();
        testObj->setObjectID("test-rotational-vessel");
        testObj->findProperty("rotation")->setValue(glm::vec3(0.0f));
        testObj->setDynamicProperty("angularVelocity", PropertyValue(glm::vec3(0.0f, 90.0f, 0.0f)));

        auto staticObj = std::make_shared<Object>();
        staticObj->setObjectID("test-static-pillar");
        staticObj->findProperty("position")->setValue(glm::vec3(2.0f, 3.0f, 4.0f));
        staticObj->findProperty("rotation")->setValue(glm::vec3(0.0f));

        harness.zones.active().addObject(testObj);
        harness.zones.active().addObject(staticObj);

        Universe::instance().setClock(0.5, 0.5);
        harness.lawManager.tick();

        auto bootedRotVal = testObj->findProperty("rotation")->value();
        const auto* bootedRot = std::get_if<glm::vec3>(&bootedRotVal);
        check(bootedRot != nullptr && std::abs(bootedRot->y - 45.0f) < 1e-2f,
              "law-angular-kinematics rotates dynamic object during LawManager::tick()");

        auto staticPosVal = staticObj->findProperty("position")->value();
        const auto* staticPos = std::get_if<glm::vec3>(&staticPosVal);
        check(staticPos != nullptr && std::abs(staticPos->y - 3.0f) < 1e-5f,
              "static object without velocity/angularVelocity stays untouched during LawManager::tick()");
    }

    std::printf("SandboxPhysicsPresets kinematics test PASSED!\n");
    return 0;
}
