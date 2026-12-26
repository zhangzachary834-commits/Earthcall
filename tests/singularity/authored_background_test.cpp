// A Zone authors the colour shown where nothing stands, through its own
// `view.background`. Zach, 2026-12-24: "MAKE THE DEFAULT COLOR AUTHORABLE", of the deep navy.
// What must hold:
//   - a Zone that says nothing keeps the channel's colour, whatever a Law last made it;
//   - the value is live: a later write is what the next frame reads, one component included;
//   - it persists through the Zone's save form and leaves its neighbours alone;
//   - a value that is not a finite colour is ignored, and stays visible to correct.
// This pins the read. The typed sentence and Save Zone are in law_line_zone_test.
// Claude Code / session session_01XS3MrXotdYBaqrKqtcZUhm / 2026-12-24.

#include "ConstructedBeing/Singular/Property/PropertyPath.hpp"
#include "Singularity/Screen/AuthoredView.hpp"
#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"

#include <iostream>
#include <limits>
#include <string>

namespace {
int g_checks = 0, g_failures = 0;
void check(bool ok, const std::string& what) {
    ++g_checks;
    if (!ok) ++g_failures;
    std::cout << (ok ? "  ok: " : "  FAILED: ") << what << std::endl;
}
const glm::vec3 kNavy(0.1f, 0.1f, 0.15f), kDawn(0.9f, 0.5f, 0.3f);

glm::vec3 readFrom(const PropertyValue& v) {
    Zone zone("Quiet Field", "default");
    zone.setDynamicProperty("view.background", v);
    return Rendering::authoredBackground(zone, kNavy);
}
}  // namespace

int main() {
    std::cout << "view.background: a Zone authors its own empty space\n";
    Zone silent("Silent Field", "default");
    check(Rendering::authoredBackground(silent, kNavy) == kNavy, "a Zone that says nothing keeps the channel's colour");
    check(Rendering::authoredBackground(silent, kDawn) == kDawn, "and follows it when a Law changes the channel");

    check(readFrom(kDawn) == kDawn, "an authored colour is honoured");
    check(readFrom(glm::vec3(0.0f)) == glm::vec3(0.0f), "black is a colour, not an absence");
    check(readFrom(std::string("gold")) == kNavy, "text is ignored");
    check(readFrom(0.5f) == kNavy, "a single number is ignored");
    for (int axis = 0; axis < 3; ++axis) {
        glm::vec3 broken = kDawn;
        broken[axis] = axis == 1 ? std::numeric_limits<float>::infinity() : std::numeric_limits<float>::quiet_NaN();
        check(readFrom(broken) == kNavy, "a colour with a non-finite part is ignored");
    }

    // The path a Law writes through, not the stored map.
    Zone zone("Quiet Field", "default");
    zone.setDynamicProperty("view.background", kNavy);
    check(PropertyPath::parse("view.background").setValue(zone, PropertyValue(kDawn)) == PropertyPath::PathResult::Ok &&
              Rendering::authoredBackground(zone, kNavy) == kDawn, "a path write is what the next frame reads");
    check(PropertyPath::parse("view.background.z").setValue(zone, PropertyValue(0.75f)) == PropertyPath::PathResult::Ok &&
              Rendering::authoredBackground(zone, kNavy) == glm::vec3(0.9f, 0.5f, 0.75f), "one part of it can be written alone");

    const nlohmann::json saved = zoneToJson(zone);
    Zone again("Quiet Field", "default");
    applyZoneJson(again, saved, true);
    check(Rendering::authoredBackground(again, kNavy) == glm::vec3(0.9f, 0.5f, 0.75f), "it survives Save Zone and reopening");
    check(!zoneToJson(silent).dump().empty() && zoneToJson(silent).dump().find("view.background") == std::string::npos,
          "a Zone that says nothing saves nothing about it");

    std::cout << "\n" << (g_checks - g_failures) << "/" << g_checks << " checks passed\n";
    return g_failures ? 1 : 0;
}
