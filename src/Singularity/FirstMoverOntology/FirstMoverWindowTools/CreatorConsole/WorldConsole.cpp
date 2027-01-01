#include "CreatorConsoleState.hpp"
#include "SandboxPhysicsPresets.hpp"
#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "Person/Person.hpp"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/CursorTools.hpp"
#include "Singularity/Input/Locomotion/LocomotionChannel.hpp"
#include "Singularity/Screen/Camera.hpp"
#include <imgui.h>
#include <vector>
#include <string>

namespace Rendering {

    void renderWorldConsole(Core::Engine* engine) {
        auto& state = getCreatorConsoleState();
        ImGui::TextColored(ImVec4(0.85f, 0.90f, 0.95f, 1.0f), "World & Environment Governance");
        ImGui::Separator();

        // 1. Cursor & Interaction Tools
        if (ImGui::CollapsingHeader("Cursor & Viewport Tools", ImGuiTreeNodeFlags_DefaultOpen)) {
            if (ImGui::Button("Open Cursor Tools Window")) {
                state.cursorToolsOpen = true;
            }
            ImGui::SameLine();
            ImGui::Checkbox("Visible##CursorTools", &state.cursorToolsOpen);

            if (state.cursorToolsOpen) {
                if (engine && engine->getCursorTools()) {
                    engine->getCursorTools()->renderUI(state.cursorToolsOpen);
                } else {
                    ImGui::TextDisabled("Cursor tools instance not found.");
                }
            }
        }

        ImGui::Spacing();

        // 2. Day/Night Cycle & Atmosphere
        if (ImGui::CollapsingHeader("Atmosphere & Lighting", ImGuiTreeNodeFlags_DefaultOpen)) {
            static float timeOfDayHours = 12.0f; // 0.0 - 24.0
            static bool autoDayNightCycle = false;
            static float cycleSpeed = 1.0f;

            if (ImGui::SliderFloat("Time of Day", &timeOfDayHours, 0.0f, 24.0f, "%.1f hrs")) {
                if (engine) {
                    double t = static_cast<double>(timeOfDayHours * 3600.0f);
                    engine->setWorldTime(t);
                }
            }

            float thirdBtnW = responsiveItemWidth(3, 60.0f);
            if (ImGui::Button("Dawn (6am)", ImVec2(thirdBtnW, 0))) {
                timeOfDayHours = 6.0f;
                if (engine) engine->setWorldTime(6.0 * 3600.0);
            }
            ImGui::SameLine();
            if (ImGui::Button("Noon (12pm)", ImVec2(thirdBtnW, 0))) {
                timeOfDayHours = 12.0f;
                if (engine) engine->setWorldTime(12.0 * 3600.0);
            }
            ImGui::SameLine();
            if (ImGui::Button("Dusk (18pm)", ImVec2(thirdBtnW, 0))) {
                timeOfDayHours = 18.0f;
                if (engine) engine->setWorldTime(18.0 * 3600.0);
            }

            ImGui::Checkbox("Auto Day/Night Cycle", &autoDayNightCycle);
            if (autoDayNightCycle) {
                ImGui::SameLine();
                ImGui::SetNextItemWidth(120.0f);
                ImGui::SliderFloat("Cycle Speed", &cycleSpeed, 0.1f, 10.0f, "%.1fx");
            }

            static float ambientLight[3] = {0.25f, 0.25f, 0.30f};
            ImGui::ColorEdit3("Ambient Illumination", ambientLight);
        }

        ImGui::Spacing();

        // 3. Vessel & Sandbox Governance
        if (ImGui::CollapsingHeader("Vessel & Sandbox Governance", ImGuiTreeNodeFlags_DefaultOpen)) {
            auto* laws = engine ? engine->getLawManager() : nullptr;
            auto* person = engine ? engine->getPerson() : nullptr;
            auto* loco = laws ? Singularity::Input::LocomotionChannel::find(*laws) : nullptr;

            if (loco) {
                bool flying = loco->flying;
                if (ImGui::Checkbox("Player Flight Mode [F]", &flying)) {
                    PropertyPath::parse("flying").setValue(*loco, PropertyValue(flying));
                }

                bool gravityEnabled = loco->gravityEnabled;
                if (ImGui::Checkbox("Vessel Gravity", &gravityEnabled)) {
                    PropertyPath::parse("gravityEnabled").setValue(*loco, PropertyValue(gravityEnabled));
                }

                bool collisionEnabled = loco->collisionEnabled;
                if (ImGui::Checkbox("Vessel Collision (off = noclip)", &collisionEnabled)) {
                    PropertyPath::parse("collisionEnabled").setValue(*loco, PropertyValue(collisionEnabled));
                }
            } else {
                ImGui::TextDisabled("LocomotionChannel not registered.");
            }

            ImGui::Separator();
            ImGui::TextColored(ImVec4(0.95f, 0.85f, 0.55f, 1.0f), "Authored Sandbox Law Presets");
            static std::string seedStatus;
            if (laws && person) {
                if (ImGui::Button("Seed 3D Kinematics Laws into Zone")) {
                    const std::size_t count = SandboxPhysicsPresets::seedKinematicsLaws(*laws, *person);
                    seedStatus = count > 0
                        ? ("Seeded " + std::to_string(count) + " kinematics Law(s) authored by " + person->getIdentifier() + ".")
                        : "Kinematics sandbox Laws are already registered.";
                }
                if (ImGui::Button("Seed Contact Acoustics Laws into Zone")) {
                    const std::size_t count = SandboxPhysicsPresets::seedAcousticsLaws(*laws, *person);
                    seedStatus = count > 0
                        ? ("Seeded " + std::to_string(count) + " acoustics Law(s) authored by " + person->getIdentifier() + ".")
                        : "Acoustics sandbox Laws are already registered.";
                }
                if (!seedStatus.empty()) {
                    ImGui::TextWrapped("%s", seedStatus.c_str());
                }
            } else {
                ImGui::TextDisabled("Seat a Person and bind LawManager to seed authored sandbox Laws.");
            }
        }
    }

} // namespace Rendering
