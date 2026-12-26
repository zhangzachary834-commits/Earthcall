#include "InteractionChannel.hpp"

#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/Tool.hpp"
#include "ConstructedBeing/Singular/Property/ComputedProperty.hpp"
#include "ConstructedBeing/Singular/Property/PropertyRef.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Screen/Camera.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ECA.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"

#include <GLFW/glfw3.h>
#include <algorithm>
#include <cmath>
#include <ctime>
#include <limits>

namespace Singularity {
namespace Input {

namespace {
// Temporary modality adapter, commissioned by Zach via Astra, 2026-12-26.
// Persons author the mathematics; this seam binds the pointer BEFORE winner
// selection. Replace when authored pre-arbitration eligibility can consume the
// same local coordinates without losing pass-through (Editable_Palettes task).
// No cache: typed fields support in-place Law edits, cell rebinding and policy
// changes. Only AABB survivors read a Property or evaluate a field.
bool regionContains(Object& object, const glm::vec4& rect, float px, float py,
                    Singular* actor, std::string& refusal) {
    static const PropertyPath path = PropertyPath::parse("interaction.region");
    static const auto recordId = Earthcall::StringInterner::intern("interaction");
    // This is opt-in authored data, not a mandatory read on every rectangle.
    // In particular, denying region reads must not disable legacy controls
    // that carry no region at all. Exact dotted slots and nested records work.
    const bool exactSlot = object.hasDynamicProperty(path.fullId());
    if (!exactSlot && !object.hasDynamicProperty(recordId)) return true;
    PropertyValue value;
    AccessContext context = TransferPolicy::currentContext(AccessOp::Read);
    context.actor = actor;
    const auto result = path.getValue(object, value, 0, context);
    if (result == PropertyPath::PathResult::NoSuchProperty && !exactSlot &&
        !path.resolve(object).dynamicSlot) return true;
    const auto fail = [&](const char* reason) { refusal = reason; return false; };
    if (result != PropertyPath::PathResult::Ok)
        return fail("interaction.region could not be read (access or cell refusal)");
    const auto* field = std::get_if<std::shared_ptr<OntoMath::ScalarField>>(&value);
    if (!field || !*field || (*field)->mode != OntoMath::ScalarField::EvaluationMode::AST)
        return fail("interaction.region requires a typed AST ScalarField");
    const double width = double(rect.z) - rect.x, height = double(rect.w) - rect.y;
    if (!std::isfinite(width) || !std::isfinite(height) || width <= 0 || height <= 0)
        return fail("interaction.region requires finite positive bounds");
    const double x = double(px) - rect.x, y = double(py) - rect.y;
    static const OntoMath::TypeEnv types{{"x",OntoMath::ValueKind::Scalar},
        {"y",OntoMath::ValueKind::Scalar},{"z",OntoMath::ValueKind::Scalar},
        {"u",OntoMath::ValueKind::Scalar},{"v",OntoMath::ValueKind::Scalar},
        {"p",OntoMath::ValueKind::Vector},{"width",OntoMath::ValueKind::Scalar},
        {"height",OntoMath::ValueKind::Scalar}};
    const auto& form = (*field)->astDefinition;
    if (!types.count(form.inputVariable)) return fail("unbound region interval coordinate");
    for (const auto& piece : form.pieces) {
        if (piece.guard || piece.call || piece.fold || !piece.mathNode)
            return fail("interaction.region requires local mathematical pieces");
        const auto scalar = [&](const OntoMath::MathNode& node) {
            std::set<std::string> bindings;
            node.collectPropertyBindings(bindings);
            if (!bindings.empty()) return false;
            const auto type = node.typeOf(types);
            return type && *type == OntoMath::ValueKind::Scalar;
        };
        if (!scalar(*piece.mathNode) || (piece.whereLEZero && !scalar(*piece.whereLEZero)))
            return fail("interaction.region has invalid or unbound scalar mathematics");
    }
    const auto selected = form.evaluate({{"x",x},{"y",y},{"z",0.0},
        {"u",x/width},{"v",y/height},{"p",glm::vec3(x,y,0)},
        {"width",width},{"height",height}});
    if (!selected) return false; // Undefined domain is outside, as on Screen.
    double signedValue = 0;
    if (!propertyValueToNumber(*selected, signedValue) || !std::isfinite(signedValue))
        return fail("interaction.region produced a nonfinite or nonscalar value");
    return signedValue <= 0; // Same signed-membership convention as Screen selectors.
}
} // namespace

// buildProperties is NOT called from the constructor — Singular builds the
// registry lazily behind _propertiesBuilt, which a constructor call does not
// set, so every property would register a second time on first access. Same
// standing note as CreationChannel.cpp; no_black_box_test holds all channels
// to it.
InteractionChannel::InteractionChannel() = default;

void InteractionChannel::syncRegister(LawManager& laws) {
    if (auto* existing = find(laws)) {
        existing->installWorldReadings();
        return;
    }
    auto channel = std::make_shared<InteractionChannel>();
    channel->installWorldReadings();
    laws.add(channel);
}

InteractionChannel* InteractionChannel::find(LawManager& laws) {
    for (const auto& law : laws.getAll()) {
        if (auto* channel = dynamic_cast<InteractionChannel*>(law.get())) {
            return channel;
        }
    }
    return nullptr;
}

Object* InteractionChannel::findReachable(const std::vector<Object*>& reachable,
                                          const std::string& id) const {
    if (id.empty()) return nullptr;
    for (Object* obj : reachable) {
        if (obj && obj->getIdentifier() == id) return obj;
    }
    return nullptr;
}

Object* InteractionChannel::resolveBeing(const std::string& id) const {
    if (id.empty()) return nullptr;
    for (Singular* being : Universe::instance().beings()) {
        if (being && being->getIdentifier() == id) return dynamic_cast<Object*>(being);
    }
    return nullptr;
}

// A press always ENDS. The window losing focus mid-drag used to clear the held
// state silently — so a law that lit a slider on drag-started never heard the
// drag end, and the slider stayed lit forever. A press the Person did not
// finish now closes with released (+ drag-ended if it travelled) and a
// distinct press-cancelled, and never with a click.
//
// Who may cancel is NOT decided here beyond the one fact the machine owns: the
// OS stopped telling us about the button (window focus lost). Every other
// cancellation is authored — a law that writes `pressedId := ""` (e.g. on
// object-left-reach) is heard by observe() and closed through this same
// function. Zach, 2026-09-23: cancelling on a Zone switch is "good design if
// authorable, but too absolute as hardcoded."
void InteractionChannel::closePress(const std::string& heldId, bool& travelling,
                                    float& totalX, float& totalY,
                                    const std::string& button) {
    if (!heldId.empty()) {
        const std::string prefix = "object-" + button;
        if (Object* subject = resolveBeing(heldId)) {
            publishEdge(prefix + "released", subject);
            if (travelling) publishEdge(prefix + "drag-ended", subject);
            publishEdge(prefix + "press-cancelled", subject);
            subject->endSurfaceStroke();
        } else {
            // The being is gone from the world entirely: nothing remains to be
            // released. The Person's press still ended — say so, of them.
            publishEdge(prefix + "press-cancelled", nullptr);
        }
    }
    travelling = false;
    totalX = 0.0f;
    totalY = 0.0f;
}

// Every edge involves a Singular. Zach, 2026-09-23: "events semantically always
// involve some Singular ... A key pressed without anything selected is still
// pressed by a Person inside a Zone." So an edge addressed to no being is
// addressed to — made by — the Person whose hand this channel senses, and
// every edge carries that Person as its OBJECT (the agent) unless the Person is
// already its subject. With no Person known there is no one who pointed, and
// nothing is published.
void InteractionChannel::publishEdge(const std::string& type, Singular* subject) const {
    if (!subject) subject = _person;
    if (!subject) return;

    if (!Universe::instance().anyoneHears(type)) {
        return;
    }

    Singular* agent = (subject == _person) ? nullptr : _person;
    ::Core::EventBus::instance().publish(
        ECA::Event{type, subject, agent, std::time(nullptr)});
}

void InteractionChannel::setPointingPerson(Singular* person) { _person = person; }

std::string InteractionChannel::propPersonId() const {
    return _person ? _person->getIdentifier() : std::string();
}

Object* InteractionChannel::heldBeing(const std::vector<Object*>& reachable,
                                      const std::string& id) const {
    if (Object* obj = findReachable(reachable, id)) return obj;
    return resolveBeing(id);
}

// ---------------------------------------------------------------------------
// The world readings: facts ABOUT a subject rather than properties ON it.
//
// "@world.pointerOver" is what lets a hover law be authored on a being that
// carries no interaction state — the alternative was a per-object bool nobody
// would remember to add, or hard-coding highlight in C++ (which is what the
// engine did, in HighlightSystem, where no law can reach it).
// ---------------------------------------------------------------------------
void InteractionChannel::installWorldReadings() {
    if (_worldReadingsInstalled) return;
    _worldReadingsInstalled = true;

    registerWorldReading("@world.pointerOver",
                         [this](Singular& subject, PropertyValue& out) {
                             out = PropertyValue(subject.getIdentifier() == hoveredId &&
                                                 !hoveredId.empty());
                             return true;
                         });
    registerWorldReading("@world.pointerPressedOn",
                         [this](Singular& subject, PropertyValue& out) {
                             out = PropertyValue(subject.getIdentifier() == pressedId &&
                                                 !pressedId.empty());
                             return true;
                         });
    registerWorldReading("@world.pointerFocused",
                         [this](Singular& subject, PropertyValue& out) {
                             out = PropertyValue(subject.getIdentifier() == focusedId &&
                                                 !focusedId.empty());
                             return true;
                         });
    // Distance from the pointer's world hit to the subject's position. Only
    // meaningful while something is hit; undefined otherwise, and an undefined
    // reading must FAIL rather than answer 0 — a law never evaluates
    // mathematics on a missing value (MathBinding.hpp).
    registerWorldReading("@world.pointerDistance",
                         [this](Singular& subject, PropertyValue& out) {
                             if (hoveredId.empty()) return false;
                             auto* obj = dynamic_cast<Object*>(&subject);
                             if (!obj) return false;
                             out = PropertyValue(
                                 glm::length(pointerWorld - obj->getPosition()));
                             return true;
                         });
}

// ---------------------------------------------------------------------------
// One frame of pointing.
// ---------------------------------------------------------------------------
void InteractionChannel::observe(const Sense& sense,
                                 const std::vector<Object*>& reachable) {
    const std::string previousRefusedId = std::move(regionRefusedId);
    const std::string previousRefusal = std::move(regionRefusal);
    regionRefusedId.clear();
    regionRefusal.clear();
    // The first mover set down: no picking, no edges, and — importantly — the
    // world is left un-hovered rather than frozen mid-hover. A disabled channel
    // that keeps a being marked "the pointer is on you" is a lie a WhileTrue
    // law would act on forever.
    const bool blind = !isEnabled() || sense.uiCaptured;

    // --- Pick -------------------------------------------------------------
    // pickSurface() is the tree's one per-face pick: nearest object, hit
    // point, and the outward normal derived per shape kind. Reusing it is what
    // keeps this channel and every 3D tool agreeing on what the ray hit — a
    // second copy of the normal derivation would drift, and the Person would
    // find the brush landing somewhere the button did not.
    SurfaceHit surface;
    Object* hit = nullptr;
    glm::vec2 bestUV{0.0f};
    if (!blind && pickSurface(reachable, sense.rayOrigin, sense.rayDirection, surface)) {
        hit = surface.obj;
        // pickSurface does not carry UV; ask the winner alone for it, which is
        // one raycast rather than a duplicated loop.
        float t = 0.0f;
        int face = -1;
        hit->raycastFace(sense.rayOrigin, sense.rayDirection, t, face, bestUV);
    }

    // 2D pick: Shape2D / Text2D objects are in screen space, so their
    // AABB is broad phase; optional authored mathematics refines eligibility.
    //
    // WHICH ONE WINS IS AUTHORED, not decided here.
    //
    // This used to read `if (hit2D) { hit = hit2D; }` — a screen-space being
    // unconditionally occluded whatever the ray found, forever, with no way to
    // say otherwise. Zach's words: "the 2d buttons get hidden behind 3d stuff;
    // that should be an authorable property, not hardcoded layering
    // limitations." He is right, and it is Refusal 7 exactly: a modality
    // channel had decided what is IN FRONT, which is a fact about the beings,
    // not about the machine's senses.
    //
    // So the channel now asks a property and compares numbers. `pickPriority`
    // is registered on every Object (ObjectProperties.cpp), readable and
    // writable by law like any other, and its DEFAULT preserves what the
    // hardcoded rule used to mean — a 2D being defaults to its own zOrder2D, a
    // 3D being to 0 — so an unauthored world behaves exactly as before. What
    // is new is that a Person can now author a 3D being that sits in front of
    // the HUD (`pickPriority 100`), or a caption that never takes a click
    // (`-1`), and can write either from a law while the world runs.
    //
    // Only the PICK is authorable so far. Draw order still puts every 2D being
    // after the 3D pass — see the task in the To-do list under
    // Interaction · controls · GUI.
    if (!blind) {
        Object* hit2D = nullptr;
        double best2D = 0.0;
        Object* pressedObj = findReachable(reachable, pressedId);
        if (leftDown && dragging && pressedObj && pressedObj->is2D()) {
            // While dragging an active 2D control (slider, canvas, chromatic picker),
            // maintain pointer capture so rapid movement or minor cursor drift
            // does not drop the control or jump coordinates to background elements.
            hit2D = pressedObj;
            best2D = 1000.0;
        } else {
            for (Object* obj : reachable) {
                if (!obj || !obj->is2D()) continue;
                const glm::vec4 rect = obj->getRect2D(); // {x0, y0, x1, y1}
                if (sense.pointerX >= rect.x && sense.pointerX <= rect.z &&
                    sense.pointerY >= rect.y && sense.pointerY <= rect.w) {
                    const double priority = obj->pickPriority();
                    if (priority < 0.0) continue;
                    std::string refusal;
                    if (!regionContains(*obj, rect, sense.pointerX, sense.pointerY, _person, refusal)) {
                        if (!refusal.empty()) {
                            regionRefusedId = obj->getIdentifier();
                            regionRefusal = std::move(refusal);
                        }
                        continue;
                    }
                    // `>=`, not `>`: the 2D pass stable-sorts this same list
                    // (Zone::objects) by zOrder2D and draws in order, so among
                    // equals the LAST being is drawn on top. With `>` the
                    // first won the pick, and a click on the visible control
                    // landed on the one hidden beneath it.
                    if (!hit2D || priority >= best2D) {
                        best2D = priority;
                        hit2D = obj;
                    }
                }
            }
        }
        // The 3D winner brings its own priority to the comparison. A tie goes
        // to the screen-space being, which is the old behaviour and the right
        // default: a control drawn over the world is meant to be in front of it.
        const double priority3D = hit ? hit->pickPriority() : 0.0;
        if (hit2D && (!hit || best2D >= priority3D)) {
            hit = hit2D;
            // No 3D surface hit — fill surface fields with safe defaults.
            surface.obj = hit2D;
            surface.t = 0.0f;
            surface.face = 0;
            surface.normal = glm::vec3(0.0f, 0.0f, 1.0f); // faces the camera
            surface.point = glm::vec3(sense.pointerX, sense.pointerY, 0.0f);
            const glm::vec4 rect = hit2D->getRect2D();
            const float width = rect.z - rect.x;
            const float height = rect.w - rect.y;
            bestUV.x = width > 0.0f
                           ? std::clamp((sense.pointerX - rect.x) / width, 0.0f, 1.0f)
                           : 0.0f;
            bestUV.y = height > 0.0f
                           ? std::clamp((sense.pointerY - rect.y) / height, 0.0f, 1.0f)
                           : 0.0f;
        }
    }

    if (regionRefusedId != previousRefusedId) Singular::notifyPropertyChanged(this,"regionRefusedId");
    if (regionRefusal != previousRefusal) Singular::notifyPropertyChanged(this,"regionRefusal");
    const glm::vec3 hitPoint = hit ? surface.point : glm::vec3(0.0f);

    // --- Hover edges -----------------------------------------------------------
    const float previousU = propPointerU(), previousV = propPointerV();
    const int previousWidth = windowWidth, previousHeight = windowHeight;
    pointerX = sense.pointerX;
    pointerY = sense.pointerY;
    windowWidth = std::max(1, sense.windowWidth);
    windowHeight = std::max(1, sense.windowHeight);
    if (windowWidth != previousWidth) Singular::notifyPropertyChanged(this,"windowWidth");
    if (windowHeight != previousHeight) Singular::notifyPropertyChanged(this,"windowHeight");
    if (propPointerU() != previousU) Singular::notifyPropertyChanged(this,"pointerU");
    if (propPointerV() != previousV) Singular::notifyPropertyChanged(this,"pointerV");
    hoveredId = hit ? hit->getIdentifier() : std::string();
    hoveredFace = hit ? surface.face : -1;
    hoveredU = hit ? bestUV.x : 0.0f;
    hoveredV = hit ? bestUV.y : 0.0f;
    pointerWorld = hitPoint;
    pointerDistance = hit ? surface.t : 0.0f;
    if (hit) {
        // The surface normal the picked face presents, for laws that place or
        // orient against what the Person is pointing at.
        pointerNormal = surface.normal;
    }
    leftDown = !blind && sense.left;
    rightDown = !blind && sense.right;
    middleDown = !blind && sense.middle;
    shiftDown = sense.shift;
    ctrlDown = sense.ctrl;
    altDown = sense.alt;
    scrollX = blind ? 0.0f : sense.scrollX;
    scrollY = blind ? 0.0f : sense.scrollY;
    scrollTotal += scrollY;

    dragX = _hasPrevPointer ? sense.pointerX - _prevPointerX : 0.0f;
    dragY = _hasPrevPointer ? sense.pointerY - _prevPointerY : 0.0f;
    _prevPointerX = sense.pointerX;
    _prevPointerY = sense.pointerY;
    _hasPrevPointer = true;

    // --- Hover edges ------------------------------------------------------
    // Object::updateHoverState publishes object-hover-entered/exited. Driving
    // it here is what finally gives that vocabulary a caller; before this,
    // OBJECT_HOVER_EVENTS_SYSTEM.md documented a system nothing in the tree
    // invoked.
    for (Object* obj : reachable) {
        if (!obj) continue;
        const bool over = (obj == hit);
        obj->updateHoverState(over, over ? hitPoint : obj->getHoverPoint(),
                              glm::vec2(sense.pointerX, sense.pointerY));
    }

    // --- Authored writes to the held state -----------------------------------
    // pressedId / focusedId are registered and writable. A law that writes
    // them is authoring the gesture, and the channel reports what that means
    // as edges: clearing a held press cancels it; moving focus unfocuses the
    // old being and focuses the new. This is how "cancel the press when its
    // being leaves reach" — and Tab-order focus — are authored rather than
    // hard-coded.
    if (pressedId != _heldSeen) {
        closePress(_heldSeen, dragging, dragTotalX, dragTotalY, "");
    }
    if (rightPressedId != _rightHeldSeen) {
        closePress(_rightHeldSeen, rightDragging, rightDragTotalX, rightDragTotalY, "right-");
    }
    if (middlePressedId != _middleHeldSeen) {
        closePress(_middleHeldSeen, middleDragging, middleDragTotalX, middleDragTotalY,
                   "middle-");
    }
    if (focusedId != _focusSeen) {
        if (!_focusSeen.empty()) publishEdge("object-unfocused", resolveBeing(_focusSeen));
        if (!focusedId.empty()) publishEdge("object-focused", resolveBeing(focusedId));
    }

    // --- Reach -----------------------------------------------------------------
    // A held or focused being that leaves the reachable set (today: the active
    // Zone's objects) is NOT cancelled here. A Zone the Person is not in may
    // go on running, and what reach even means is moving to authored OntoMath
    // bounds (Zach, 2026-09-23). The channel only SENSES the transition —
    // object-left-reach / object-entered-reach, once each — and the press or
    // focus persists until released or until a law ends it. A press whose
    // being has left the world entirely has nothing left to hold; it ends.
    {
        std::vector<std::string> nowOut;
        for (const std::string* id : {&pressedId, &rightPressedId, &middlePressedId, &focusedId}) {
            if (id->empty() || findReachable(reachable, *id)) continue;
            if (std::find(nowOut.begin(), nowOut.end(), *id) == nowOut.end()) {
                nowOut.push_back(*id);
            }
        }
        for (const std::string& id : nowOut) {
            if (std::find(_outOfReach.begin(), _outOfReach.end(), id) == _outOfReach.end()) {
                publishEdge("object-left-reach", resolveBeing(id));
            }
        }
        for (const std::string& id : _outOfReach) {
            if (std::find(nowOut.begin(), nowOut.end(), id) != nowOut.end()) continue;
            if (Object* back = findReachable(reachable, id)) {
                publishEdge("object-entered-reach", back);
            }
        }
        _outOfReach = std::move(nowOut);
    }
    const auto endIfGone = [&](std::string& id, bool& travelling, float& tx, float& ty,
                               const std::string& button) {
        if (!id.empty() && !findReachable(reachable, id) && !resolveBeing(id)) {
            closePress(id, travelling, tx, ty, button);
            id.clear();
        }
    };
    endIfGone(pressedId, dragging, dragTotalX, dragTotalY, "");
    endIfGone(rightPressedId, rightDragging, rightDragTotalX, rightDragTotalY, "right-");
    endIfGone(middlePressedId, middleDragging, middleDragTotalX, middleDragTotalY, "middle-");

    // --- Button edges -----------------------------------------------------
    const bool leftPressedNow = leftDown && !_prevLeft;
    const bool leftReleasedNow = !leftDown && _prevLeft;

    if (leftPressedNow) {
        _pressX = sense.pointerX;
        _pressY = sense.pointerY;
        pressedId = hoveredId;
        dragTotalX = 0.0f;
        dragTotalY = 0.0f;
        dragging = false;
        if (hit) {
            hit->endSurfaceStroke();
            publishEdge("object-pressed", hit);
        }

        // Focus follows the press, and BOTH sides are edges: a press on
        // nothing unfocuses whoever held it. A focus that can only be gained
        // is a focus that never leaves, and every key event after the first
        // click would go on reaching a being the Person walked away from.
        const std::string nextFocus = hoveredId;
        if (nextFocus != focusedId) {
            if (!focusedId.empty()) {
                publishEdge("object-unfocused", heldBeing(reachable, focusedId));
            }
            focusedId = nextFocus;
            if (hit) publishEdge("object-focused", hit);
        }
    }

    if (leftDown && !pressedId.empty()) {
        dragTotalX = sense.pointerX - _pressX;
        dragTotalY = sense.pointerY - _pressY;
        const float travelled = std::sqrt(dragTotalX * dragTotalX +
                                          dragTotalY * dragTotalY);
        if (!dragging && travelled > clickSlopPixels) {
            dragging = true;
            publishEdge("object-drag-started", heldBeing(reachable, pressedId));
        } else if (dragging && (dragX != 0.0f || dragY != 0.0f)) {
            publishEdge("object-dragged", heldBeing(reachable, pressedId));
        }
    }

    if (leftReleasedNow) {
        Object* pressed = heldBeing(reachable, pressedId);
        if (pressed) {
            publishEdge("object-released", pressed);
        }
        if (dragging) {
            publishEdge("object-drag-ended", pressed);
        } else if (pressed && pressed == hit) {
            // A click is press and release on the SAME being, without travel.
            // Releasing somewhere else is a cancelled click or completed drag.
            publishEdge("object-clicked", pressed);
        }
        if (pressed) {
            pressed->endSurfaceStroke();
        }
        if (hit && hit != pressed) {
            hit->endSurfaceStroke();
        }
        pressedId.clear();
        dragging = false;
        dragTotalX = 0.0f;
        dragTotalY = 0.0f;
    }

    // --- Right button edges ---
    const bool rightPressedNow = rightDown && !_prevRight;
    const bool rightReleasedNow = !rightDown && _prevRight;

    if (rightPressedNow) {
        _rightPressX = sense.pointerX;
        _rightPressY = sense.pointerY;
        rightPressedId = hoveredId;
        rightDragTotalX = 0.0f;
        rightDragTotalY = 0.0f;
        rightDragging = false;
        if (hit) publishEdge("object-right-pressed", hit);
    }

    if (rightDown && !rightPressedId.empty()) {
        rightDragTotalX = sense.pointerX - _rightPressX;
        rightDragTotalY = sense.pointerY - _rightPressY;
        const float travelled = std::sqrt(rightDragTotalX * rightDragTotalX +
                                          rightDragTotalY * rightDragTotalY);
        if (!rightDragging && travelled > clickSlopPixels) {
            rightDragging = true;
            publishEdge("object-right-drag-started", heldBeing(reachable, rightPressedId));
        } else if (rightDragging && (dragX != 0.0f || dragY != 0.0f)) {
            publishEdge("object-right-dragged", heldBeing(reachable, rightPressedId));
        }
    }

    if (rightReleasedNow) {
        Object* pressed = heldBeing(reachable, rightPressedId);
        if (pressed) {
            publishEdge("object-right-released", pressed);
            pressed->endSurfaceStroke();
        }
        if (rightDragging) {
            publishEdge("object-right-drag-ended", pressed);
        } else if (pressed && pressed == hit) {
            publishEdge("object-right-clicked", pressed);
        }
        rightPressedId.clear();
        rightDragging = false;
        rightDragTotalX = 0.0f;
        rightDragTotalY = 0.0f;
    }

    // --- Middle button edges ---
    const bool middlePressedNow = middleDown && !_prevMiddle;
    const bool middleReleasedNow = !middleDown && _prevMiddle;

    if (middlePressedNow) {
        _middlePressX = sense.pointerX;
        _middlePressY = sense.pointerY;
        middlePressedId = hoveredId;
        middleDragTotalX = 0.0f;
        middleDragTotalY = 0.0f;
        middleDragging = false;
        if (hit) publishEdge("object-middle-pressed", hit);
    }

    if (middleDown && !middlePressedId.empty()) {
        middleDragTotalX = sense.pointerX - _middlePressX;
        middleDragTotalY = sense.pointerY - _middlePressY;
        const float travelled = std::sqrt(middleDragTotalX * middleDragTotalX +
                                          middleDragTotalY * middleDragTotalY);
        if (!middleDragging && travelled > clickSlopPixels) {
            middleDragging = true;
            publishEdge("object-middle-drag-started", heldBeing(reachable, middlePressedId));
        } else if (middleDragging && (dragX != 0.0f || dragY != 0.0f)) {
            publishEdge("object-middle-dragged", heldBeing(reachable, middlePressedId));
        }
    }

    if (middleReleasedNow) {
        Object* pressed = heldBeing(reachable, middlePressedId);
        if (pressed) {
            publishEdge("object-middle-released", pressed);
            pressed->endSurfaceStroke();
        }
        if (middleDragging) {
            publishEdge("object-middle-drag-ended", pressed);
        } else if (pressed && pressed == hit) {
            publishEdge("object-middle-clicked", pressed);
        }
        middlePressedId.clear();
        middleDragging = false;
        middleDragTotalX = 0.0f;
        middleDragTotalY = 0.0f;
    }

    if (!leftDown) {
        dragX = 0.0f;
        dragY = 0.0f;
    }

    // Scroll is discrete by nature — every notch is its own edge — so it
    // publishes per notch rather than per frame, and only when there is one.
    if (!blind && (sense.scrollY != 0.0f || sense.scrollX != 0.0f)) {
        publishEdge("object-scrolled", hit);
    }

    _prevLeft = leftDown;
    _prevRight = rightDown;
    _prevMiddle = middleDown;
    _heldSeen = pressedId;
    _rightHeldSeen = rightPressedId;
    _middleHeldSeen = middlePressedId;
    _focusSeen = focusedId;
}

void InteractionChannel::noteKey(const std::string& keyName, int keyCode, bool down) {
    if (!isEnabled()) return;
    // Level, not edge: a key held down repeats through the GLFW callback, and
    // republishing key-pressed on every repeat would make an event out of a
    // state. Same rule the mouse edges obey above.
    if (down && keyDown && keyCode == lastKeyCode) return;

    lastKey = keyName;
    lastKeyCode = keyCode;
    keyDown = down;

    // The focused being hears the key. Nothing focused: the Person who pressed
    // it is the subject (publishEdge) — the key still happened, by someone.
    Object* subject = resolveBeing(focusedId);
    publishEdge(down ? "key-pressed" : "key-released", subject);
}

// ---------------------------------------------------------------------------
// The engine-facing step. Everything here is gathering; every decision is in
// observe().
// ---------------------------------------------------------------------------
void InteractionChannel::step(GLFWwindow* window, ::Core::Camera& camera,
                              ZoneManager& mgr, bool uiCaptured) {
    if (!window) return;

    Sense sense;
    sense.uiCaptured = uiCaptured;

    double cx = 0.0, cy = 0.0;
    glfwGetCursorPos(window, &cx, &cy);
    sense.pointerX = static_cast<float>(cx);
    sense.pointerY = static_cast<float>(cy);
    glfwGetWindowSize(window, &sense.windowWidth, &sense.windowHeight);

    const bool windowFocused = (glfwGetWindowAttrib(window, GLFW_FOCUSED) != 0);
    if (!windowFocused) {
        _liveLeftDown = false;
        _pendingLeftEdges.clear();
        sense.uiCaptured = true;
    } else {
        // If the physical mouse button is RELEASED according to the OS, and no
        // unconsumed press callback is waiting, _liveLeftDown cannot be true.
        // This heals any dropped GLFW_RELEASE events (e.g. window focus switch,
        // off-screen cursor release, or trackpad gesture drops).
        const bool physicalLeft = (glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS);
        if (!physicalLeft && _pendingLeftEdges.empty()) {
            _liveLeftDown = false;
        }
    }

    // Left comes from noteMouseButton()'s callback-latched level, reconciled above.
    // Right/middle are polled levels; observe() derives their edges from them.
    sense.left = _liveLeftDown;
    sense.right = glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_RIGHT) == GLFW_PRESS;
    sense.middle = glfwGetMouseButton(window, GLFW_MOUSE_BUTTON_MIDDLE) == GLFW_PRESS;
    sense.shift = glfwGetKey(window, GLFW_KEY_LEFT_SHIFT) == GLFW_PRESS ||
                  glfwGetKey(window, GLFW_KEY_RIGHT_SHIFT) == GLFW_PRESS;
    sense.ctrl = glfwGetKey(window, GLFW_KEY_LEFT_CONTROL) == GLFW_PRESS ||
                 glfwGetKey(window, GLFW_KEY_RIGHT_CONTROL) == GLFW_PRESS;
    sense.alt = glfwGetKey(window, GLFW_KEY_LEFT_ALT) == GLFW_PRESS ||
                glfwGetKey(window, GLFW_KEY_RIGHT_ALT) == GLFW_PRESS;

    // The wheel is a callback, not a level: whatever accumulated since the
    // last step is this frame's delta, and the accumulator resets here so a
    // frame with no wheel reports none.
    // (Drained by observePending below, not here.)

    // The pointer ray, from the same view/projection/viewport the renderer
    // used. Shared arithmetic with CursorTools::pickObjectAtCursor3D — kept
    // here rather than called through it because CursorTools is a tool window
    // and this is a channel; a channel that depends on a window is the bug
    // CreationChannel was extracted to fix.
    pointerLocked = glfwGetInputMode(window, GLFW_CURSOR) == GLFW_CURSOR_DISABLED;

    const int* vp = camera.getViewport();
    const GLdouble* mv = camera.getModelview();
    const GLdouble* pr = camera.getProjection();
    if (vp && mv && pr && vp[2] > 0 && vp[3] > 0) {
        int winW = 0, winH = 0;
        glfwGetWindowSize(window, &winW, &winH);
        int fW = 0, fH = 0;
        glfwGetFramebufferSize(window, &fW, &fH);
        const float scaleX = (winW > 0 && fW > 0) ? (static_cast<float>(fW) / static_cast<float>(winW)) : 1.0f;
        const float scaleY = (winH > 0 && fH > 0) ? (static_cast<float>(fH) / static_cast<float>(winH)) : 1.0f;

        float fbX = 0.0f, fbY = 0.0f;
        if (pointerLocked) {
            // Crosshair / centre of viewport when cursor is locked
            sense.pointerX = static_cast<float>(winW) * 0.5f;
            sense.pointerY = static_cast<float>(winH) * 0.5f;
            fbX = static_cast<float>(vp[0]) + static_cast<float>(vp[2]) * 0.5f;
            fbY = static_cast<float>(vp[1]) + static_cast<float>(vp[3]) * 0.5f;
        } else {
            fbX = sense.pointerX * scaleX;
            fbY = sense.pointerY * scaleY;
        }

        glm::mat4 V(1.0f), P(1.0f);
        for (int c = 0; c < 4; ++c) {
            for (int r = 0; r < 4; ++r) {
                V[c][r] = static_cast<float>(mv[c * 4 + r]);
                P[c][r] = static_cast<float>(pr[c * 4 + r]);
            }
        }
        const float ndcX =
            ((fbX - static_cast<float>(vp[0])) / static_cast<float>(vp[2])) * 2.0f - 1.0f;
        const float ndcY =
            1.0f - ((fbY - static_cast<float>(vp[1])) / static_cast<float>(vp[3])) * 2.0f;
        const auto authoredView = OntoMath::MatrixValue::fromGlmMat4(V);
        const auto authoredProjection = OntoMath::MatrixValue::fromGlmMat4(P);
        const auto nearW = OntoMath::unprojectNdcPoint(
            authoredView, authoredProjection, glm::vec3(ndcX, ndcY, -1.0f));
        const auto farW = OntoMath::unprojectNdcPoint(
            authoredView, authoredProjection, glm::vec3(ndcX, ndcY, 1.0f));
        if (nearW && farW) {
            sense.rayOrigin = *nearW;
            const glm::vec3 span = *farW - *nearW;
            sense.rayDirection = glm::length(span) > 1e-6f ? glm::normalize(span)
                                                           : camera.getFront();
        } else {
            // Projective refusal is explicit; interaction owns the fallback policy.
            sense.rayOrigin = camera.getPos();
            sense.rayDirection = camera.getFront();
        }
    } else {
        sense.rayOrigin = camera.getPos();
        sense.rayDirection = camera.getFront();
    }

    std::vector<Object*> reachable;
    const auto& owned = mgr.active().objects();
    reachable.reserve(owned.size());
    for (const auto& obj : owned) {
        if (obj) reachable.push_back(obj.get());
    }

    observePending(sense, reachable);
}

// Everything the GLFW callbacks latched since the last frame, folded into one
// frame of observation. Split out of step() so tests drive the REAL replay:
// interaction_channel_test once re-implemented this loop by hand, and the copy
// hid the scroll double-count below for as long as it existed.
void InteractionChannel::observePending(Sense sense,
                                        const std::vector<Object*>& reachable) {
    sense.scrollX += _pendingScrollX;
    sense.scrollY += _pendingScrollY;
    _pendingScrollX = 0.0f;
    _pendingScrollY = 0.0f;

    // A rapid sequence of press/release callbacks that land inside one
    // glfwPollEvents() batch would otherwise vanish. We replay every edge
    // in order before observing the final frame state. Consumed here
    // regardless of `blind`: if the world is not listening this frame,
    // observe() already degrades both calls to nothing.
    if (!_pendingLeftEdges.empty()) {
        for (size_t i = 0; i < _pendingLeftEdges.size() - 1; ++i) {
            Sense edgeSense = sense;
            edgeSense.left = _pendingLeftEdges[i];
            // The wheel belongs to the frame, not to each replayed button
            // edge: copying it here counted one notch once per replay
            // (scrollTotal inflated, object-scrolled published N+1 times).
            edgeSense.scrollX = 0.0f;
            edgeSense.scrollY = 0.0f;
            observe(edgeSense, reachable);
        }
        _pendingLeftEdges.clear();
    }

    observe(sense, reachable);
}

void InteractionChannel::noteScroll(float dx, float dy) {
    _pendingScrollX += dx;
    _pendingScrollY += dy;
}

void InteractionChannel::noteMouseButton(bool pressed) {
    _liveLeftDown = pressed;
    _pendingLeftEdges.push_back(pressed);
}

void InteractionChannel::onWindowFocus(bool focused) {
    if (!focused) {
        _liveLeftDown = false;
        _pendingLeftEdges.clear();
        _prevLeft = false;
        _prevRight = false;
        _prevMiddle = false;
        leftDown = false;
        rightDown = false;
        middleDown = false;
        // Held presses end as edges, not silence (closePress). The one
        // cancellation the machine owns: the OS no longer reports the button.
        closePress(pressedId, dragging, dragTotalX, dragTotalY, "");
        closePress(rightPressedId, rightDragging, rightDragTotalX, rightDragTotalY, "right-");
        closePress(middlePressedId, middleDragging, middleDragTotalX, middleDragTotalY,
                   "middle-");
        pressedId.clear();
        rightPressedId.clear();
        middlePressedId.clear();
        _heldSeen.clear();
        _rightHeldSeen.clear();
        _middleHeldSeen.clear();
        hoveredId.clear();
        for (Singular* being : Universe::instance().beings()) {
            if (auto* obj = dynamic_cast<Object*>(being)) {
                obj->endSurfaceStroke();
            }
        }
    }
}

// ---------------------------------------------------------------------------
// The vocabulary a control author writes against.
// ---------------------------------------------------------------------------
void InteractionChannel::buildProperties() {
    registerEnabledProperty();

    const auto flt = [this](const char* name, float InteractionChannel::*member) {
        registerProperty(
            std::make_unique<PropertyRef<InteractionChannel, float>>(name, this, member));
    };
    const auto boolean = [this](const char* name, bool InteractionChannel::*member) {
        registerProperty(
            std::make_unique<PropertyRef<InteractionChannel, bool>>(name, this, member));
    };
    const auto text = [this](const char* name, std::string InteractionChannel::*member) {
        registerProperty(
            std::make_unique<PropertyRef<InteractionChannel, std::string>>(name, this, member));
    };
    const auto vector3 = [this](const char* name, glm::vec3 InteractionChannel::*member) {
        registerProperty(
            std::make_unique<PropertyRef<InteractionChannel, glm::vec3>>(name, this, member));
    };

    flt("pointerX", &InteractionChannel::pointerX);
    flt("pointerY", &InteractionChannel::pointerY);
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, int>>(
        "windowWidth", this, &InteractionChannel::propWindowWidth, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, int>>(
        "windowHeight", this, &InteractionChannel::propWindowHeight, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, float>>(
        "pointerU", this, &InteractionChannel::propPointerU, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, float>>(
        "pointerV", this, &InteractionChannel::propPointerV, nullptr));
    vector3("pointerWorld", &InteractionChannel::pointerWorld);
    // Scalar projections make the sensed point available to scalar OntoMath
    // without copying it into a second mutable channel state. Read-only is
    // deliberate: a Law may reason from what the channel sensed, not tell the
    // channel where the pointer was.
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, float>>(
        "pointerWorldX", this, &InteractionChannel::propPointerWorldX, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, float>>(
        "pointerWorldY", this, &InteractionChannel::propPointerWorldY, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, float>>(
        "pointerWorldZ", this, &InteractionChannel::propPointerWorldZ, nullptr));
    vector3("pointerNormal", &InteractionChannel::pointerNormal);
    flt("pointerDistance", &InteractionChannel::pointerDistance);

    text("hoveredId", &InteractionChannel::hoveredId);
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, std::string>>(
        "regionRefusedId", this, &InteractionChannel::propRegionRefusedId, nullptr));
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, std::string>>(
        "regionRefusal", this, &InteractionChannel::propRegionRefusal, nullptr));
    registerProperty(std::make_unique<PropertyRef<InteractionChannel, int>>(
        "hoveredFace", this, &InteractionChannel::hoveredFace));
    flt("hoveredU", &InteractionChannel::hoveredU);
    flt("hoveredV", &InteractionChannel::hoveredV);

    // Whose hand this is: the Person every edge names as its agent (or its
    // subject, when the gesture addressed no being). Derived — set by the
    // engine from the Person present — so read-only.
    registerProperty(std::make_unique<ComputedProperty<InteractionChannel, std::string>>(
        "personId", this, &InteractionChannel::propPersonId, nullptr));
    text("pressedId", &InteractionChannel::pressedId);
    text("focusedId", &InteractionChannel::focusedId);

    boolean("leftDown", &InteractionChannel::leftDown);
    boolean("rightDown", &InteractionChannel::rightDown);
    boolean("middleDown", &InteractionChannel::middleDown);

    flt("scrollX", &InteractionChannel::scrollX);
    flt("scrollY", &InteractionChannel::scrollY);
    flt("scrollTotal", &InteractionChannel::scrollTotal);

    flt("dragX", &InteractionChannel::dragX);
    flt("dragY", &InteractionChannel::dragY);
    flt("dragTotalX", &InteractionChannel::dragTotalX);
    flt("dragTotalY", &InteractionChannel::dragTotalY);
    boolean("dragging", &InteractionChannel::dragging);

    text("rightPressedId", &InteractionChannel::rightPressedId);
    flt("rightDragTotalX", &InteractionChannel::rightDragTotalX);
    flt("rightDragTotalY", &InteractionChannel::rightDragTotalY);
    boolean("rightDragging", &InteractionChannel::rightDragging);

    text("middlePressedId", &InteractionChannel::middlePressedId);
    flt("middleDragTotalX", &InteractionChannel::middleDragTotalX);
    flt("middleDragTotalY", &InteractionChannel::middleDragTotalY);
    boolean("middleDragging", &InteractionChannel::middleDragging);

    text("lastKey", &InteractionChannel::lastKey);
    registerProperty(std::make_unique<PropertyRef<InteractionChannel, int>>(
        "lastKeyCode", this, &InteractionChannel::lastKeyCode));
    boolean("keyDown", &InteractionChannel::keyDown);
    boolean("shiftDown", &InteractionChannel::shiftDown);
    boolean("ctrlDown", &InteractionChannel::ctrlDown);
    boolean("altDown", &InteractionChannel::altDown);

    flt("clickSlopPixels", &InteractionChannel::clickSlopPixels);
    boolean("pointerLocked", &InteractionChannel::pointerLocked);
}

} // namespace Input
} // namespace Singularity
