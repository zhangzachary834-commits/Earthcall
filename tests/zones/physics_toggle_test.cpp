#include "support/test_harness.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "Singularity/Input/Locomotion/LocomotionChannel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"

#include <GLFW/glfw3.h>
#include <cmath>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <memory>
#include <string>

namespace {

int g_failures = 0;

void check(bool ok, const std::string& what) {
    if (!ok) {
        ++g_failures;
        std::printf("  FAILED: %s\n", what.c_str());
        return;
    }
    std::printf("  ok: %s\n", what.c_str());
}

bool readBoolProp(Singular& s, const char* path, bool fallback) {
    PropertyValue v;
    if (PropertyPath::parse(path).getValue(s, v) != PropertyPath::PathResult::Ok) return fallback;
    if (const bool* b = std::get_if<bool>(&v)) return *b;
    return fallback;
}

} // namespace

int main() {
    std::printf("Running LocomotionChannel vessel settings & save-load test...\n");

    if (!glfwInit()) {
        std::printf("  SKIP: glfwInit unavailable in this environment\n");
        return 0;
    }
    glfwWindowHint(GLFW_CLIENT_API, GLFW_NO_API);
    GLFWwindow* window = glfwCreateWindow(64, 64, "physics_toggle_test", nullptr, nullptr);
    if (!window) {
        glfwTerminate();
        std::printf("  SKIP: headless GLFW window unavailable\n");
        return 0;
    }

    // 1. PropertyPath read/write + step() semantics on LocomotionChannel.
    {
        TestSupport::BootedEngineHarness harness("Tester", "humanoid", false);
        Singularity::Input::LocomotionChannel::syncRegister(harness.lawManager);
        auto* loco = Singularity::Input::LocomotionChannel::find(harness.lawManager);
        check(loco != nullptr, "LocomotionChannel registered");

        if (loco) {
            check(!readBoolProp(*loco, "flying", true), "flying defaults to false");
            check(readBoolProp(*loco, "gravityEnabled", false), "gravityEnabled defaults to true");
            check(readBoolProp(*loco, "collisionEnabled", false), "collisionEnabled defaults to true");

            const float eyeH = harness.player.getBody().getEyeHeight();
            harness.player.position() = glm::vec3(0.0f, 5.0f, 0.0f);
            harness.camera.pos = harness.player.position() + glm::vec3(0.0f, eyeH, 0.0f);

            // flying == true must NOT be overwritten by step(), and must suppress gravity.
            check(PropertyPath::parse("flying").setValue(*loco, PropertyValue(true)) == PropertyPath::PathResult::Ok,
                  "PropertyPath writes flying := true");
            loco->step(harness.player, harness.camera, window, harness.zones, 0.1f, false);
            check(loco->flying && readBoolProp(*loco, "flying", false),
                  "step() preserves flying == true instead of overwriting it");
            check(std::abs(harness.player.position().y - 5.0f) < 1e-4f,
                  "flying == true holds vertical position without gravity");

            // gravityEnabled == false with flying == false holds altitude.
            check(PropertyPath::parse("flying").setValue(*loco, PropertyValue(false)) == PropertyPath::PathResult::Ok,
                  "PropertyPath writes flying := false");
            check(PropertyPath::parse("gravityEnabled").setValue(*loco, PropertyValue(false)) == PropertyPath::PathResult::Ok,
                  "PropertyPath writes gravityEnabled := false");
            loco->step(harness.player, harness.camera, window, harness.zones, 0.1f, false);
            check(std::abs(harness.player.velocity().y) < 1e-5f,
                  "gravityEnabled == false keeps velocity.y == 0");
            check(std::abs(harness.player.position().y - 5.0f) < 1e-4f,
                  "gravityEnabled == false prevents falling");

            // gravityEnabled == true pulls player downward.
            check(PropertyPath::parse("gravityEnabled").setValue(*loco, PropertyValue(true)) == PropertyPath::PathResult::Ok,
                  "PropertyPath writes gravityEnabled := true");
            loco->step(harness.player, harness.camera, window, harness.zones, 0.1f, false);
            check(harness.player.velocity().y < 0.0f && harness.player.position().y < 5.0f,
                  "gravityEnabled == true accelerates player downward");

            // collisionEnabled == false allows falling below y=0 ground plane (noclip).
            harness.player.position() = glm::vec3(0.0f, 0.01f, 0.0f);
            harness.camera.pos = harness.player.position() + glm::vec3(0.0f, eyeH, 0.0f);
            harness.player.velocity().y = -5.0f;
            check(PropertyPath::parse("collisionEnabled").setValue(*loco, PropertyValue(false)) == PropertyPath::PathResult::Ok,
                  "PropertyPath writes collisionEnabled := false");
            loco->step(harness.player, harness.camera, window, harness.zones, 0.1f, false);
            check(harness.player.position().y < 0.0f,
                  "collisionEnabled == false allows passing below y=0 ground");
        }
    }

    // 2. Real sky/app world saves preserve flying == true on load.
    {
        for (const char* rel : {"saves/worlds/far_lands.json", "saves/worlds/chess_app.json"}) {
            const std::string path = TestSupport::resolveRealWorldPath(rel);
            if (!std::filesystem::exists(path)) continue;
            TestSupport::RealSaveTreeGuard guard(path);
            TestSupport::BootedEngineHarness harness("Tester", "humanoid", true);
            Singularity::Input::LocomotionChannel::syncRegister(harness.lawManager);
            harness.loadWorld(path);
            auto* loco = Singularity::Input::LocomotionChannel::find(harness.lawManager);
            check(loco && loco->flying, std::string(rel) + " loads flying == true onto LocomotionChannel");
        }
    }

    // 3. Legacy firstMoverEnabled physics-gravity / physics-collision migration + save roundtrip.
    {
        const std::filesystem::path tmpRoot =
            std::filesystem::temp_directory_path() / "earthcall_locomotion_legacy_test_root";
        std::error_code ec;
        std::filesystem::remove_all(tmpRoot, ec);
        std::filesystem::create_directories(tmpRoot / "worlds", ec);
        const std::string prevRoot = SaveSystem::saveRoot();
        SaveSystem::setSaveRoot(tmpRoot.string());

        const std::filesystem::path tmpPath = tmpRoot / "worlds" / "legacy_test.json";
        nlohmann::json legacyWorld = {
            {"flying", true},
            {"activeZone", "default"},
            {"zones", nlohmann::json::array({
                {{"id", "default"}, {"name", "Default"}, {"objects", nlohmann::json::array()}}
            })},
            {"cameraPos", {0.0, 2.0, 5.0}},
            {"cameraFront", {0.0, 0.0, -1.0}},
            {"cameraUp", {0.0, 1.0, 0.0}},
            {"yaw", -90.0},
            {"pitch", 0.0},
            {"authoredLaws", {
                {"laws", nlohmann::json::array()},
                {"triggers", nlohmann::json::object()},
                {"firstMoverEnabled", {
                    {"physics-gravity", false},
                    {"physics-collision", false}
                }}
            }}
        };
        {
            std::ofstream out(tmpPath);
            out << legacyWorld.dump(2);
        }

        {
            TestSupport::BootedEngineHarness harness("Tester", "humanoid", false);
            Singularity::Input::LocomotionChannel::syncRegister(harness.lawManager);
            harness.loadWorld(tmpPath.string());
            auto* loco = Singularity::Input::LocomotionChannel::find(harness.lawManager);
            check(loco != nullptr, "LocomotionChannel present after legacy load");
            if (loco) {
                check(loco->flying == true, "legacy world flying == true restored");
                check(loco->gravityEnabled == false, "legacy firstMoverEnabled.physics-gravity mirrored to gravityEnabled");
                check(loco->collisionEnabled == false, "legacy firstMoverEnabled.physics-collision mirrored to collisionEnabled");

                const nlohmann::json saved = harness.zones.buildSaveJson(harness.ctx);
                check(saved.value("flying", false) == true, "buildSaveJson persists LocomotionChannel::flying");
            }
        }
        SaveSystem::setSaveRoot(prevRoot);
        std::filesystem::remove_all(tmpRoot, ec);
    }

    glfwDestroyWindow(window);
    glfwTerminate();

    std::printf(g_failures == 0 ? "physics_toggle_test: ALL OK\n"
                                : "physics_toggle_test: FAILURES\n");
    return g_failures > 0 ? 1 : 0;
}
