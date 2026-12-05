#pragma once

#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"

#include <cstddef>
#include <memory>
#include <vector>

class Person;

namespace SandboxPhysicsPresets {

// Opt-in developer sandbox Laws for 3D linear/rotational kinematics and
// contact acoustics. Every minted Law is an ordinary Person-authored Law
// (`isFirstMover() == false`), guarded by subject vocabulary conditions so
// static world objects, terrain, and 2D UI are never swept or mutated.
std::vector<std::shared_ptr<Law>> createKinematicsLaws(Person& author);
std::vector<std::shared_ptr<Law>> createAcousticsLaws(Person& author);

// Idempotently register the sandbox presets into `manager` signed by `author`.
// Returns the number of newly added Laws.
std::size_t seedKinematicsLaws(LawManager& manager, Person& author);
std::size_t seedAcousticsLaws(LawManager& manager, Person& author);

} // namespace SandboxPhysicsPresets
