// Test-only authored regions shared by CPU and native window witnesses.
// Codex / GPT-6 / 01a2b46a-b608-7d02-8ce3-8ea91a63df7d / 2026-12-26.
#pragma once
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/Input/Interaction/InteractionChannel.hpp"
#include "Singularity/OntoMath/Field.hpp"
namespace InteractionRegionFixture {
using Singularity::Input::InteractionChannel;
using namespace OntoMath;
inline std::shared_ptr<ScalarField> field(const ScalarForm& form) {
    auto f=std::make_shared<ScalarField>();
    f->mode=ScalarField::EvaluationMode::AST;
    f->astDefinition=Piecewise::continuous(MathNode::fromLegacyExpression(form));
    return f;
}
inline std::shared_ptr<ScalarField> ring() {
    // Positive at the hole and outside the outer circle; negative in the band.
    const auto u=ScalarForm::variable("u").plus(ScalarForm::constant(-.5));
    const auto v=ScalarForm::variable("v").plus(ScalarForm::constant(-.5));
    const auto r2=u.times(u).plus(v.times(v));
    return field(r2.plus(ScalarForm::constant(-.0625)).times(r2.plus(ScalarForm::constant(-.25))));
}
inline void rect(Object& o,const char* id,int z) {
    o.setObjectID(id);
    Object::ShapeParams p; p.width2D=p.height2D=100;
    o.setShape(Object::ShapeKind::Shape2D,p);
    o.setX2D(100);o.setY2D(100);o.setZOrder2D(z);
}
inline InteractionChannel::Sense at(float x,float y,bool down=false) {
    InteractionChannel::Sense s;
    s.pointerX=x;s.pointerY=y;s.left=down;
    s.rayOrigin={0,0,20};s.rayDirection={0,0,-1};
    s.windowWidth=800;s.windowHeight=600;
    return s;
}
}
