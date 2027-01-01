#pragma once

#include "ConstructedBeing/Singular/Object/Object.hpp"
#include <glm/glm.hpp>

namespace geom {

// Diagnostic metadata naming which geometric solver answered the overlap query.
// Never authored ontology or permission to apply a physical impulse.
enum class SpatialWitnessKernel {
    None,
    PolyhedronSAT,
    GjkEpa,
    SdfProbe,
    PatchNonSolid,
    AabbFallback
};

// Pure, stateless geometric intersection witness between two Objects.
struct SpatialWitness {
    bool overlaps = false;
    glm::vec3 normal{0.0f, 1.0f, 0.0f}; // unit direction separating A from B
    float penetration = 0.0f;
    glm::vec3 point{0.0f};
    SpatialWitnessKernel kernel = SpatialWitnessKernel::None;
};

SpatialWitness evaluateOverlapWitness(const Object& a, const Object& b);

} // namespace geom
