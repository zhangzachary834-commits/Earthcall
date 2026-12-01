// Sandbox contact acoustics laws — opt-in Person-authored Laws, not engine-boot First Movers.

#include "Person/Body/Body.hpp"
#include "Person/Person.hpp"
#include "Person/Soul/Soul.hpp"
#include "Singularity/FirstMoverOntology/FirstMoverWindowTools/CreatorConsole/SandboxPhysicsPresets.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"

#include <cstdio>
#include <set>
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

bool mentionsSoundEmitterGuard(const ConditionNode& node) {
    if (node.kind == ConditionNode::Kind::Compare &&
        node.path.toString() == "acoustic.isSoundEmitter") {
        return true;
    }
    for (const auto& child : node.children) {
        if (mentionsSoundEmitterGuard(child)) return true;
    }
    return false;
}

} // namespace

int main() {
    std::printf("Running SandboxPhysicsPresets acoustics laws test...\n");

    Soul soul("AcousticsAuthor");
    Body body("humanoid", "default");
    Person author(std::move(soul), std::move(body), "default");

    const auto laws = SandboxPhysicsPresets::createAcousticsLaws(author);
    const char* expected[] = {
        "physics-acoustics",
        "physics-acoustics-envelope",
        "physics-acoustics-vibrato",
        "physics-acoustics-occlusion",
        "physics-acoustics-decay",
    };
    check(laws.size() == sizeof(expected) / sizeof(expected[0]),
          "the acoustics preset seeds all 5 contact-acoustic laws");

    std::set<std::string> ids;
    for (const auto& law : laws) {
        check(law != nullptr, "every seeded law exists");
        if (!law) continue;
        check(!law->isFirstMover(),
              law->getIdentifier() + " is an ordinary authored Law (not FirstMover)");
        check(law->isAuthored(),
              law->getIdentifier() + " carries Person authorship");
        if (law->hasActionModel() && law->actionModel()->kind == ActionNode::Kind::Map) {
            OntoMath::TypeEnv env;
            for (const auto& [var, path] : law->actionModel()->bindings) {
                (void)path;
                env.emplace(var, OntoMath::MathType(OntoMath::ValueKind::Scalar));
            }
            for (const auto& piece : law->actionModel()->mapFunction.pieces) {
                if (piece.mathNode) {
                    std::string err;
                    check(piece.mathNode->checkTypes(env, err),
                          law->getIdentifier() + " Piecewise MathNode typechecks: " + err);
                }
            }
        }
        if (law->getIdentifier() == "physics-acoustics-decay") {
            check(law->hasConditionModel() && mentionsSoundEmitterGuard(*law->conditionModel()),
                  "physics-acoustics-decay retains acoustic.isSoundEmitter guard on Destroy");
        }
        ids.insert(law->getIdentifier());
    }
    for (const char* id : expected) {
        check(ids.count(id) == 1, std::string(id) + " is present and unique");
    }

    LawManager mgr;
    const std::size_t added = SandboxPhysicsPresets::seedAcousticsLaws(mgr, author);
    check(added == 5, "seedAcousticsLaws adds 5 laws");
    check(SandboxPhysicsPresets::seedAcousticsLaws(mgr, author) == 0,
          "seedAcousticsLaws is idempotent");
    check(mgr.triggersOf("physics-acoustics").size() == 1 &&
              mgr.triggersOf("physics-acoustics").front() == "contact-began",
          "physics-acoustics binds contact-began trigger");

    std::printf(g_failures == 0 ? "default_physics_laws_test: ALL OK\n"
                                : "default_physics_laws_test: FAILURES\n");
    return g_failures > 0 ? 1 : 0;
}
