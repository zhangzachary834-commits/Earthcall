#include "Singularity/Screen/Camera.hpp"
#include "CursorTools.hpp"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include <imgui.h>
#include <glm/gtc/matrix_transform.hpp>
#include <glm/gtc/type_ptr.hpp>

extern ZoneManager mgr;

CursorTools::CursorTools(ZoneManager* mgrPtr) : _mgr(mgrPtr) {}
CursorTools::CursorTools() : _mgr(&mgr) {}

void CursorTools::clearSelection() {
    _primary = nullptr;
    _secondary = nullptr;
}

static bool raycastObject(const Object& obj,
                          const glm::vec3& rayOriginWorld,
                          const glm::vec3& rayDirWorld,
                          float& outT) {
    int faceIdx; glm::vec2 uv;
    float t;
    if (obj.raycastFace(rayOriginWorld, rayDirWorld, t, faceIdx, uv)) { outT = t; return true; }
    return false;
}

Object* CursorTools::pickObjectAtCursor3D(Core::Engine& engine) const {
    // Build a ray from cursor using View/Projection/Viewport
    const float mouseX = engine.getMouseHandler()->getCursorX();
    const float mouseY = engine.getMouseHandler()->getCursorY();
    const int* vp = engine.getCamera()->getViewport();
    const GLdouble* mv = engine.getCamera()->getModelview();
    const GLdouble* pr = engine.getCamera()->getProjection();

    // Convert GLdouble arrays to glm::mat4 (column-major)
    glm::mat4 V(1.0f), P(1.0f);
    for (int c=0;c<4;++c) for (int r=0;r<4;++r) {
        V[c][r] = static_cast<float>(mv[c*4 + r]);
        P[c][r] = static_cast<float>(pr[c*4 + r]);
    }
    float ndcX = ( (mouseX - static_cast<float>(vp[0])) / static_cast<float>(vp[2]) ) * 2.0f - 1.0f;
    float ndcY = 1.0f - ( (mouseY - static_cast<float>(vp[1])) / static_cast<float>(vp[3]) ) * 2.0f;

    const auto authoredView = OntoMath::MatrixValue::fromGlmMat4(V);
    const auto authoredProjection = OntoMath::MatrixValue::fromGlmMat4(P);
    const auto nearWorld = OntoMath::unprojectNdcPoint(
        authoredView, authoredProjection, glm::vec3(ndcX, ndcY, -1.0f));
    const auto farWorld = OntoMath::unprojectNdcPoint(
        authoredView, authoredProjection, glm::vec3(ndcX, ndcY, 1.0f));
    if (!nearWorld || !farWorld) return nullptr;

    const glm::vec3 origin = *nearWorld;
    const glm::vec3 dir = glm::normalize(*farWorld - *nearWorld);

    auto& objects = _mgr->active().getOwnedObjects();
    float bestT = 1e9f; Object* best = nullptr;
    for (const auto& up : objects) {
        if (!up) continue; Object* obj = up.get();
        float t;
        if (raycastObject(*obj, origin, dir, t)) {
            if (t > 0.0f && t < bestT) { bestT = t; best = obj; }
        }
    }
    return best;
}

void CursorTools::update(Core::Engine& engine) {
    if (!_enabled) return;
    // Left mouse click selection: use Keyboard/Mouse handler from game to detect click state if needed
    // Simpler: respond to ImGui IsMouseClicked but we need world context; assume click in world when not over UI
    // Require Ctrl held to initiate selection to avoid interfering with creation tools
    if (ImGui::IsMouseClicked(0) && !ImGui::GetIO().WantCaptureMouse && _selectOnClick && ImGui::GetIO().KeyCtrl) {
        Object* hit = pickObjectAtCursor3D(engine);
        if (hit) {
            if (_appendWithShift && (ImGui::GetIO().KeyShift)) {
                _secondary = hit;
            } else {
                _primary = hit;
            }
        }
    }
}

void CursorTools::applyLawToSelection(const std::string& lawId) {
    LawManager* laws = LawManager::live();
    if (!laws || lawId.empty()) return;
    if (Law* law = laws->find(lawId)) {
        law->clearTargets();
        if (_primary) law->addTarget(*_primary);
        if (_secondary) law->addTarget(*_secondary);
        law->setEnabled(true);
    }
}

void CursorTools::renderUI(bool& open) {
    if (!open) return;
    ImGui::Begin("🖱 Cursor Tools", &open);
    ImGui::Checkbox("Enable Picking", &_enabled);
    ImGui::Checkbox("Select on Click", &_selectOnClick);
    ImGui::Checkbox("Shift adds Secondary", &_appendWithShift);
    ImGui::Separator();
    ImGui::Text("Primary: %s", _primary ? _primary->getIdentifier().c_str() : "<none>");
    ImGui::Text("Secondary: %s", _secondary ? _secondary->getIdentifier().c_str() : "<none>");
    if (ImGui::Button("Clear Selection")) clearSelection();
    ImGui::Separator();

    // Target a chosen authored Law onto the current selection.
    LawManager* lawMgr = LawManager::live();
    static std::string currentLawId;
    std::vector<std::shared_ptr<Law>> authoredLaws;
    if (lawMgr) {
        for (const auto& l : lawMgr->getAll()) {
            if (l && !l->isFirstMover()) authoredLaws.push_back(l);
        }
    }
    std::vector<std::string> labels;
    labels.reserve(authoredLaws.size());
    for (const auto& l : authoredLaws) {
        labels.push_back("[@" + l->getIdentifier() + "] " + l->name());
    }
    if (!labels.empty()) {
        std::vector<const char*> cstrs;
        cstrs.reserve(labels.size());
        for (auto& s : labels) cstrs.push_back(s.c_str());
        int idx = 0;
        for (size_t i = 0; i < authoredLaws.size(); ++i) {
            if (authoredLaws[i]->getIdentifier() == currentLawId) {
                idx = static_cast<int>(i);
                break;
            }
        }
        currentLawId = authoredLaws[idx]->getIdentifier();
        if (ImGui::Combo("Law", &idx, cstrs.data(), static_cast<int>(cstrs.size()))) {
            currentLawId = authoredLaws[idx]->getIdentifier();
        }
        if (ImGui::Button("Apply Law to Selection")) applyLawToSelection(currentLawId);
    } else {
        ImGui::TextDisabled("No authored laws defined.");
    }

    ImGui::End();
}


