// Codex / GPT-6 / 01a2b46a-b608-7d02-8ce3-8ea91a63df7d / 2026-12-26.
// CPU picker/gesture regression; the separate native probe exercises step().
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Singularity/Input/Interaction/InteractionChannel.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "../support/interaction_region_fixture.hpp"
#include <chrono>
#include <cstdio>
#include <limits>

using Singularity::Input::InteractionChannel;
using namespace OntoMath;
using namespace InteractionRegionFixture;
namespace {
int failed=0, passed=0;
void check(bool ok, const char* message) {
    (ok ? passed : failed)++;
    std::printf("%s %s\n",ok ? "PASS" : "FAIL",message);
}

}
int main() {
    Object lower,upper,spatial,author;
    rect(lower,"region-lower",1);rect(upper,"region-upper",2);
    author.setObjectID("fixture-author");spatial.setObjectID("region-3d");
    InteractionChannel channel;
    channel.setPointingPerson(&author);
    Universe::instance().setProvider([&](std::vector<Singular*>& beings) {
        beings={&lower,&upper,&author,&channel,&spatial};
    });
    std::vector<Object*> targets{&lower,&upper};
    const auto pick=[&](float x,float y) {channel.observe(at(x,y),targets);return channel.hoveredId;};
    check(pick(150,150)==upper.getIdentifier(),"legacy rectangle unchanged");
    upper.setDynamicProperty("interaction.region",ring());
    check(pick(150,150)==lower.getIdentifier(),"dial hole passes through before arbitration");
    check(pick(190,150)==upper.getIdentifier(),"filled band wins");
    check(pick(100,100)==lower.getIdentifier(),"empty corner passes through");
    check(pick(175,150)==upper.getIdentifier(),"zero inner boundary included");
    check(pick(200,150)==upper.getIdentifier(),"zero outer boundary included");
    check(pick(201,150).empty(),"AABB excludes outside pointer");
    // Dense independent oracle, including both positive and negative domains.
    bool grid=true;
    for(int y=101;y<200;y+=7)for(int x=101;x<200;x+=7) {
        const double dx=(x-150)/100.,dy=(y-150)/100.,r=dx*dx+dy*dy;
        grid &= pick(x,y)==(r>=.0625 && r<=.25 ? upper.getIdentifier() : lower.getIdentifier());
    }
    check(grid,"225 independent ring samples agree with native picker");
    upper.setZOrder2D(1);
    check(pick(190,150)==upper.getIdentifier(),"equal priorities retain last eligible tie");
    targets={&upper,&lower};
    check(pick(190,150)==lower.getIdentifier(),"reversed equal tie retains order");
    targets={&lower,&upper};upper.setZOrder2D(2);
    upper.setX2D(300);upper.setY2D(200);
    check(pick(190,150)==lower.getIdentifier(),"old placement relinquished after reflow");
    check(pick(350,250).empty(),"translated hole remains empty");
    check(pick(390,250)==upper.getIdentifier(),"translated filled area follows identity");
    auto p=upper.getShapeParams();p.width2D=200;p.height2D=50;upper.setShape(Object::ShapeKind::Shape2D,p);
    check(pick(480,225)==upper.getIdentifier(),"resized region uses current bounds");
    check(std::abs(channel.hoveredU-.9f)<.0001f,"winner UV shares normalized local frame");
    rect(upper,"region-upper",2);
    auto f=ring();upper.setDynamicProperty("interaction.region",f);
    f->astDefinition.pieces[0].mathNode=MathNode::fromLegacyExpression(ScalarForm::constant(1));
    check(pick(190,150)==lower.getIdentifier(),"in-place typed field edit has no stale cache");
    upper.setDynamicProperty("interaction.region",ring());
    auto round=propertyValueFromJson(propertyValueToJson(upper.dynamicProperties().at(Earthcall::StringInterner::intern("interaction.region"))));
    upper.setDynamicProperty("interaction.region",round);
    check(pick(150,150)==lower.getIdentifier() && pick(190,150)==upper.getIdentifier(),"typed codec round-trip retains region");
    for(const PropertyValue& bad : std::vector<PropertyValue>{std::string("circle"),true,
            std::monostate{},std::shared_ptr<ScalarField>{},std::make_shared<ScalarField>()}) {
        upper.setDynamicProperty("interaction.region",bad);
        check(pick(190,150)==lower.getIdentifier() && !channel.regionRefusal.empty(),"invalid field refuses candidate with diagnostic");
    }
    upper.setDynamicProperty("interaction.region",field(ScalarForm::variable("unbound")));
    check(pick(190,150)==lower.getIdentifier(),"unbound mathematics refuses");
    f=field(ScalarForm::constant(-1));
    f->astDefinition.pieces[0].mathNode->op=MathNode::Op::Bind;
    f->astDefinition.pieces[0].mathNode->propertyPath="u";
    upper.setDynamicProperty("interaction.region",f);
    check(pick(190,150)==lower.getIdentifier() && !channel.regionRefusal.empty(),"Property Bind cannot implicitly read world state");
    f=field(ScalarForm::constant(-1));
    f->astDefinition.pieces[0].call=std::make_shared<FunctionCall>();
    upper.setDynamicProperty("interaction.region",f);
    check(pick(190,150)==lower.getIdentifier() && !channel.regionRefusal.empty(),"registry calls are outside local field contract");
    upper.setDynamicProperty("interaction.region",field(ScalarForm::constant(std::numeric_limits<double>::infinity())));
    check(pick(190,150)==lower.getIdentifier() && !channel.regionRefusal.empty(),"nonfinite result refuses");
    f=field(ScalarForm::constant(-1));f->astDefinition.pieces[0].hasHi=true;f->astDefinition.pieces[0].hi=20;
    upper.setDynamicProperty("interaction.region",f);
    check(pick(190,150)==lower.getIdentifier() && channel.regionRefusal.empty(),"undefined interval domain is outside");
    check(pick(110,150)==upper.getIdentifier(),"interval coordinate is local x");
    upper.setDynamicProperty("interaction.region",ring());
    PolicyRule deny;deny.pathPattern="interaction.region";deny.targetBearer=&upper;deny.op=AccessOp::Read;deny.allow=false;
    TransferPolicy::instance().addPolicyRule(deny);
    check(pick(190,150)==lower.getIdentifier() && channel.regionRefusedId==upper.getIdentifier(),"denied region read never falls back to rectangle");
    TransferPolicy::instance().removeRulesForBearer(&upper);
    check(pick(190,150)==upper.getIdentifier(),"policy change is seen immediately");
    deny.targetBearer=nullptr;TransferPolicy::instance().addPolicyRule(deny);
    check(pick(190,150)==lower.getIdentifier(),"global region denial preserves absent legacy rectangle");
    TransferPolicy::instance().clearPolicyRules();
    upper.removeDynamicProperty("interaction.region");
    auto record=std::make_shared<PropertyDict>();record->elements["region"]=ring();
    upper.setDynamicProperty("interaction",record);
    check(pick(150,150)==lower.getIdentifier() && pick(190,150)==upper.getIdentifier(),"nested authored region record works");
    upper.removeDynamicProperty("interaction");upper.setDynamicProperty("interaction.region",ring());
    check(PropertyPath::parse("regionRefusal").setValue(channel,std::string("lie"))==PropertyPath::PathResult::ReadOnly,
          "refusal sensor is read-only");
    targets.push_back(&spatial);spatial.setDynamicProperty("pickPriority",3.);
    check(pick(190,150)==spatial.getIdentifier(),"3D priority arbitration preserved");
    spatial.setDynamicProperty("pickPriority",2.);
    check(pick(190,150)==upper.getIdentifier(),"2D wins 3D tie when eligible");
    check(pick(150,150)==spatial.getIdentifier(),"3D wins through authored hole");
    targets.pop_back();
    int clicked=0,ended=0;std::string released;
    auto token=Core::EventBus::instance().subscribe<ECA::Event>([&](const ECA::Event& event) {
        if(event.type=="object-clicked")++clicked;
        if(event.type=="object-released" && event.subject)released=event.subject->getIdentifier();
        if(event.type=="object-drag-ended")++ended;
    });
    channel.observe(at(190,150,true),targets);
    upper.setX2D(400);
    channel.observe(at(190,150),targets);
    check(released==upper.getIdentifier() && clicked==0,"reflow after press releases original without click-through");
    upper.setX2D(100);
    channel.observe(at(190,150,true),targets);
    channel.observe(at(175,150,true),targets); // beyond authored click slop
    upper.setX2D(400);upper.setDynamicProperty("interaction.region",std::string("invalid mid-drag"));
    channel.observe(at(150,150,true),targets);
    check(channel.hoveredId==upper.getIdentifier() && channel.pressedId==upper.getIdentifier(),"active drag capture survives movement and invalidation");
    channel.observe(at(150,150),targets);
    check(ended==1 && released==upper.getIdentifier() && clicked==0,"captured release closes original with no accidental click");
    rect(upper,"region-upper",2);upper.removeDynamicProperty("interaction.region");
    check(pick(150,150)==upper.getIdentifier(),"removing opt-in restores legacy rectangle");
    channel.observe(at(150,150,true),targets);channel.observe(at(150,150),targets);
    check(clicked==1,"legacy click edges preserved");
    channel.noteKey("Enter",257,true);
    check(channel.focusedId==upper.getIdentifier() && channel.lastKey=="Enter","keyboard focus remains available");
    Core::EventBus::instance().unsubscribe(token);
    // Report-only warmed pointer cost; no wall-clock assertion on a shared Mac.
    const auto bench=[&](bool shaped) {
        if(shaped) upper.setDynamicProperty("interaction.region",ring());else upper.removeDynamicProperty("interaction.region");
        auto start=std::chrono::steady_clock::now();
        for(int i=0;i<10000;++i)channel.observe(at(190,150),targets);
        return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count()/10000;
    };
    std::printf("REPORT pointer us/observe rectangle=%.3f ring=%.3f (two overlapping controls)\n",bench(false),bench(true));
    Universe::instance().setProvider({});
    std::printf("interaction_region_test: %d/%d passed\n",passed,passed+failed);
    return failed ? 1 : 0;
}
