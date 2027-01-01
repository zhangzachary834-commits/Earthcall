#pragma once
#include "Singularity/OntoMath/ScalarForm.hpp"
#include <array>
#include <optional>
#include <cmath>
#include <limits>

// Mathematical compiler recipe, not a domain/renderer kind. Recognizes only a
// literal-parameter product of clamped X/Y ramps and abs(Z+three harmonics).
// It grants a conservative support envelope, not an alternate field evaluator.
// Every call rederives from the current source; no borrowed/cached AST state.
// Codex / GPT-6.1 Sol / 01a148a7-bd85-7550-a416-0e859a729c1a / 2026-10-28.
namespace OntoMath {
struct ClampedWaveSupport {
    std::array<float,4> limits{},curvature{},amplitudes{},frequencies{},phases{};
};
namespace clamped_wave_detail {
using N=MathNode;using O=MathNode::Op;
inline const N* child(const N* n,O op,unsigned i,unsigned count){
    return n&&!n->unsupported&&n->op==op&&n->children.size()==count&&n->children[i]?n->children[i].get():nullptr;
}
inline std::optional<float> literal(const N* n){
    if(!n||n->unsupported||n->op!=O::ScalarLeaf||!n->children.empty())return {};
    if(n->scalarForm.terms.empty())return 0.0f;
    if(n->scalarForm.terms.size()!=1)return {};
    const auto& t=n->scalarForm.terms[0];
    if(!t.factors.empty()||!t.trans.empty()||!std::isfinite(t.coefficient))return {};
    const float f=static_cast<float>(t.coefficient);return std::isfinite(f)?std::optional<float>(f):std::nullopt;
}
inline bool number(const N* n,float v){const auto a=literal(n);return a&&*a==v;}
inline bool symbol(const N* n,const char* v){return n&&!n->unsupported&&n->op==O::ValueLeaf&&n->variableName==v&&n->children.empty();}
inline const N* clamp(const N* n){return child(n,O::Clamp,0,3)&&number(n->children[1].get(),0)&&number(n->children[2].get(),1)?n->children[0].get():nullptr;}
inline const N* oneMinus(const N* n){return child(n,O::Sub,1,2)&&number(n->children[0].get(),1)?n->children[1].get():nullptr;}
inline bool plusY(const N* n,float value){return child(n,O::Add,0,2)&&symbol(n->children[0].get(),"y")&&number(n->children[1].get(),value);}
inline std::optional<ClampedWaveSupport> match(const N* x,const N* yr,const N* yf,const N* z){
    auto xd=oneMinus(clamp(x));auto zd=oneMinus(clamp(z));auto yd=oneMinus(clamp(yf));auto rise=clamp(yr);
    if(!child(xd,O::Div,0,2)||!child(zd,O::Div,0,2)||!child(yd,O::Div,0,2)||!child(rise,O::Scale,0,2))return {};
    if(!symbol(child(xd->children[0].get(),O::Abs,0,1),"x"))return {};
    auto wx=literal(xd->children[1].get()),wz=literal(zd->children[1].get()),den=literal(yd->children[1].get()),a=literal(rise->children[0].get());
    auto yadd=rise->children[1].get();if(!child(yadd,O::Add,1,2)||!symbol(yadd->children[0].get(),"y"))return {};
    auto wy=literal(yadd->children[1].get());
    if(!wx||!wy||!wz||!den||!a||!(*wx>0&&*wy>0&&*wz>0&&*a>0)||*den!=2* *wy||!plusY(yd->children[0].get(),*wy))return {};
    auto bent=child(zd->children[0].get(),O::Abs,0,1);std::array<const N*,3> waves{};
    for(int i=2;i>=0;--i){if(!child(bent,O::Add,1,2))return {};waves[i]=bent->children[1].get();bent=bent->children[0].get();}
    if(!symbol(bent,"z"))return {};
    ClampedWaveSupport out;out.limits={*wx,*wy,-*wy+1/ *a,*wz};
    if(out.limits[2]>*wy||!std::isfinite(out.limits[2]))return {};
    long double curvature=0;
    for(unsigned i=0;i<3;++i){
        const auto w=waves[i];if(!w||w->unsupported||w->op!=O::ScalarLeaf||!w->children.empty()||w->scalarForm.terms.size()!=1)return {};
        const auto& term=w->scalarForm.terms[0];if(!term.factors.empty()||term.trans.size()!=1)return {};
        const auto& t=term.trans[0];if(t.variable!="x"||t.kind!=(i==1?TransFactor::Kind::Cos:TransFactor::Kind::Sin))return {};
        out.amplitudes[i]=static_cast<float>(term.coefficient);out.frequencies[i]=static_cast<float>(t.scale);out.phases[i]=static_cast<float>(t.shift);
        if(!std::isfinite(out.amplitudes[i])||!std::isfinite(out.frequencies[i])||!std::isfinite(out.phases[i]))return {};
        curvature+=std::abs(static_cast<long double>(out.amplitudes[i]))*out.frequencies[i]*out.frequencies[i];
    }
    out.curvature={std::nextafter(static_cast<float>(curvature),std::numeric_limits<float>::infinity())*1.00002f,.001f,0,0};
    if(!std::isfinite(out.curvature[0]))return {};return out;
}
inline bool factors(const N* n,unsigned depth,std::vector<const N*>& out){
    if(!n||n->unsupported||depth>64||out.size()>=32)return false;
    if(n->op==O::Scale&&n->children.size()==2)return factors(n->children[0].get(),depth+1,out)&&factors(n->children[1].get(),depth+1,out);
    out.push_back(n);return true;
}
inline std::optional<ClampedWaveSupport> search(const N* n,unsigned depth){
    std::vector<const N*> leaves;if(!factors(n,depth,leaves))return {};
    const N *x=nullptr,*yr=nullptr,*yf=nullptr,*z=nullptr;
    // Inspect factors without changing the authored evaluation tree/order.
    // Multiplication parentheses do not change the support implication.
    for(const auto* f:leaves){
        const auto* inside=clamp(f);const auto* d=oneMinus(inside);const N** slot=nullptr;
        if(child(d,O::Div,0,2)){
            const auto* value=d->children[0].get();const auto* absolute=child(value,O::Abs,0,1);
            if(symbol(absolute,"x"))slot=&x;
            else if(absolute)slot=&z;
            else if(child(value,O::Add,0,2)&&symbol(value->children[0].get(),"y"))slot=&yf;
        }else if(child(inside,O::Scale,0,2)&&literal(inside->children[0].get())){
            const auto* value=inside->children[1].get();if(child(value,O::Add,0,2)&&symbol(value->children[0].get(),"y"))slot=&yr;
        }
        if(slot){if(*slot)return {};*slot=f;}
    }
    return match(x,yr,yf,z);
}
}
inline std::optional<ClampedWaveSupport> clampedWaveSupport(const Piecewise* p){
    if(!p||p->pieces.size()!=1)return {};const auto& x=p->pieces[0];
    if(x.guard||x.call||x.fold||x.hasLo||x.hasHi||x.whereLEZero)return {};
    return clamped_wave_detail::search(x.mathNode.get(),0);
}
// Zach's quarter-turn question (C5). Swapping sin and cos can preserve the
// curvature bound above while moving the roots. Before widening match(), compare
// evalWave in every producer with the authored field. A refusal leaves support unknown.
// See docs/Reflections on Earthcall's Progression/The_Cyan_Ribbon_and_the_Quarter_Turn_2027-01-01.md
// and docs/audits/C5_HARMONIC_SUPPORT_AND_SPLIT_RADIANCE_2027-01-01.md (rejected trial).
//
// Necessary f32 regrouping guard for a supplied coordinate domain. The authored
// (((z+w0)+w1)+w2) and the derived z+((w0+w1)+w2) can differ through rounding.
// gamma_8 bounds their additive-tree discrepancy for the same wave values.
// This does not certify transcendental accuracy or the whole transport error.
inline bool clampedWaveGroupingSlackFits(const ClampedWaveSupport& support, float maxAbsZ) {
    if (!std::isfinite(maxAbsZ) || maxAbsZ < 0) return false;
    double magnitude = static_cast<double>(maxAbsZ) + 1.0;
    for (float a : support.amplitudes) magnitude += std::abs(static_cast<double>(a));
    constexpr double u = std::numeric_limits<float>::epsilon() * 0.5;
    constexpr double gamma8 = 8.0 * u / (1.0 - 8.0 * u);
    return std::isfinite(magnitude) && gamma8 * magnitude <= support.curvature[1];
}
inline bool literalZero(const Piecewise* p){
    if(!p||p->pieces.size()!=1)return false;const auto& x=p->pieces[0];
    return !x.guard&&!x.call&&!x.fold&&!x.hasLo&&!x.hasHi&&!x.whereLEZero&&clamped_wave_detail::number(x.mathNode.get(),0);
}
}
