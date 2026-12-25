#pragma once

#include "ConstructedBeing/Singular/Object/Geometry/FieldNode.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValue.hpp"

#include <glm/glm.hpp>

#include <cmath>
#include <variant>

namespace Rendering {

// How far a Zone's sight reaches. Zach chose an authored far plane on 2026-11-03,
// after the app's hard-coded 100 m clipped The Merry Dancers' 960 m sky.
//
// This is the ordinary authored property `view.farPlane` on the Zone's spatial root,
// beside `light.*`, so it is readable and writable by Law and persists with the Zone.
// Because it lives on the Zone, leaving the Zone ends it: a channel-wide value would
// leak into the next Zone and need a reset. Absent means `fallback`, so a Zone that
// says nothing renders exactly as before. A wrongly typed, non-finite or at-or-inside
// near value is ignored rather than guessed at, because an invalid projection makes
// Engine::render return with nothing drawn; the property stays visible to correct.
inline float authoredFarPlane(const geom::FieldNode* zoneRoot, float fallback, float nearPlane) {
    if (!zoneRoot) return fallback;
    PropertyValue value;
    if (!zoneRoot->getDynamicProperty("view.farPlane", value)) return fallback;
    double number = 0.0;
    if (!propertyValueToNumber(value, number)) return fallback;
    const float far = static_cast<float>(number);
    if (!std::isfinite(far) || far <= nearPlane) return fallback;
    return far;
}

// What a Zone shows where nothing stands: the flat colour drawn before everything
// else. Zach, 2026-12-24: "MAKE THE DEFAULT COLOR AUTHORABLE", of the deep navy.
//
// The ordinary authored vec3 `view.background` on the Zone itself, so it persists with
// the Zone and leaving the Zone ends it. It is on the Zone rather than its spatial root
// so that a Law can choose the Zone by its `name`: the CLI cannot spell the identifier
// of a root whose Zone name has a space in it. `fallback` is @screen-channel.backgroundColor, which a Law can also write,
// so that stays the colour of every Zone that says nothing. A value that is not a finite
// colour is ignored and stays visible to correct.
inline glm::vec3 authoredBackground(const Singular& zone, const glm::vec3& fallback) {
    PropertyValue value;
    if (!zone.getDynamicProperty("view.background", value)) return fallback;
    const auto* color = std::get_if<glm::vec3>(&value);
    if (!color || !std::isfinite(color->x) || !std::isfinite(color->y) || !std::isfinite(color->z)) return fallback;
    return *color;
}

} // namespace Rendering
