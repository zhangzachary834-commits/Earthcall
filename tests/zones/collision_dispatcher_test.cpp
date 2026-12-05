#include "ConstructedBeing/Singular/Object/Geometry/SpatialWitness.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include <iostream>
#include <cassert>

using namespace geom;

int main() {
    // 1. Polyhedron SAT
    {
        Object a("A"); a.setShape(ObjectTypes::ShapeKind::Cube);
        Object b("B"); b.setShape(ObjectTypes::ShapeKind::Cube);
        glm::mat4 t = glm::mat4(1.0f); t[3] = glm::vec4(0.5f, 0.0f, 0.0f, 1.0f);
        b.setTransform(t);
        SpatialWitness r = evaluateOverlapWitness(a, b);
        assert(r.overlaps == true);
        assert(r.kernel == SpatialWitnessKernel::PolyhedronSAT);
    }

    // 3. GJK EPA
    {
        Object a("A"); a.setShape(ObjectTypes::ShapeKind::Sphere);
        Object b("B"); b.setShape(ObjectTypes::ShapeKind::Sphere);
        glm::mat4 t = glm::mat4(1.0f); t[3] = glm::vec4(0.5f, 0.0f, 0.0f, 1.0f);
        b.setTransform(t);
        SpatialWitness r = evaluateOverlapWitness(a, b);
        assert(r.overlaps == true);
        assert(r.kernel == SpatialWitnessKernel::GjkEpa);
    }

    std::cout << "All CollisionDispatcher tests passed" << std::endl;
    return 0;
}
