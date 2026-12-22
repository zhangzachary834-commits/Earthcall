#include "Singularity/Storage/SaveSystem.hpp"
#include <chrono>
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/PropheticRete.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "ConstructedBeing/Singular/Property/ComputedProperty.hpp"
#include "json.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include <cassert>
#include <iostream>

using json = nlohmann::json;

// The same operator used in the Exhibition, exercised without a Zone,
// workstation, display, or knowledge of any particular cell identity.
static void testAfterWrite() {
    using Result = PropertyPath::PathResult;
    Object study("study");
    study.setDynamicProperty("move", std::string("e4"));
    study.setDynamicProperty("note", std::string("first"));
    auto action=ActionNode::sequence({ActionNode::set("move",std::string("e5")),
                                      ActionNode::publish("move-recorded")});
    action.afterWrite=true;
    const auto spec=action.toJson();
    assert(spec.contains("afterWrite") && !spec.contains("children"));
    auto restored=ActionNode::fromJson(spec);
    assert(restored.toJson()==spec && restored.describe().find("move-recorded")!=std::string::npos);
    Prophetic::LawFacts facts;
    Prophetic::analyzeAction(restored,facts);
    assert(facts.opaqueWrites && facts.writes.size()==1);
    unsigned echoes=0;
    auto& bus=Core::EventBus::instance();
    const auto listener=bus.subscribe<ECA::Event>([&](const ECA::Event& e) {
        if (e.type=="move-recorded" && e.subject==&study) ++echoes;
    });
    Law record("record-study-move",{&study});
    record.setActionModel(restored);
    auto apply=[&]() -> const ActionNode::Trace& {
        assert(record.applyTo(study)==Law::ApplicationResult::Applied);
        return record.applicationLog().back().trace;
    };
    const auto& landed=apply();
    assert(echoes==1 && landed.nodes.size()==2 && landed.nodes[0].wrote && landed.nodes[1].wrote);
    const auto& repeat=apply();
    assert(echoes==1 && repeat.nodes.size()==1 && repeat.nodes[0].reason==Result::Unchanged);
    // A successful sibling cannot lend its result to a failed request.
    record.setActionModel(ActionNode::sequence({ActionNode::set("note",std::string("next")),restored}));
    const auto& sibling=apply();
    assert(echoes==1 && sibling.nodes.size()==2 && sibling.nodes[0].wrote && !sibling.nodes[1].wrote);
    assert(PropertyPath::parse("move").setValue(study,std::string("e4"))==Result::Ok);
    PolicyRule deny;
    deny.op=AccessOp::Write;
    deny.targetBearer=&study;
    deny.pathPattern="move";
    deny.allow=false;
    deny.governingLaw=&record;
    auto& policy=TransferPolicy::instance();
    policy.addPolicyRule(deny);
    record.setActionModel(restored);
    const auto& denied=apply();
    assert(echoes==1 && denied.nodes.size()==1 && denied.nodes[0].reason==Result::AccessDenied);
    policy.clearPolicyRules();
    // Direct invocation also scopes its result and restores the ambient trace.
    const auto run=restored.compile();
    run(ECA::Event{},study);
    run(ECA::Event{},study);
    assert(echoes==2 && !ActionNode::activeTrace());
    auto invalid=restored;
    invalid.children[0]=ActionNode::sequence({ActionNode::set("move",std::string("c5"))});
    record.setActionModel(invalid);
    assert(!apply().anyWrote() && echoes==2);
    auto both=spec;
    both["children"]=spec["afterWrite"];
    bool refused=false;
    try { (void)ActionNode::fromJson(both); } catch (const std::invalid_argument&) { refused=true; }
    assert(refused);
    // Existing Sequence remains unconditional even when Set was unchanged.
    restored.afterWrite=false;
    record.setActionModel(ActionNode::fromJson(restored.toJson()));
    const auto& legacy=apply();
    assert(legacy.nodes.size()==2 && legacy.nodes[0].reason==Result::Unchanged && echoes==3);
    bus.unsubscribe(listener);
}

// A study switches a shared position and a separate note together. No
// painting paths or host are involved. The last check can veto the first.
static void testBindTogether() {
    Object study("study");
    for (const auto& k:{"positionA","positionB","preview","noteA","caption"})
        study.setDynamicProperty(k,std::string(k));
    auto select=ActionNode::sequence({ActionNode::shareCell("preview","positionA"),
                                      ActionNode::copyCell("caption","noteA")});
    select.bindTogether=true;
    const auto spec=select.toJson();
    assert(spec.contains("bindTogether") && !spec.contains("children"));
    const auto decoded=ActionNode::fromJson(spec);
    assert(decoded.toJson()==spec && decoded.bindTogether);
    for (auto key:{"children","afterWrite"}) {
        auto mixed=spec;
        mixed[key]=json::array();
        bool refused=false;
        try { (void)ActionNode::fromJson(mixed); }
        catch (const std::invalid_argument&) { refused=true; }
        assert(refused);
    }
    Law choose("choose-study",{&study});
    auto apply=[&](const ActionNode& model) {
        choose.setActionModel(model);
        assert(choose.applyTo(study)==Law::ApplicationResult::Applied);
        return choose.applicationLog().back().trace;
    };
    auto caption=[&] {
        PropertyValue v;
        assert(study.getDynamicProperty("caption",v));
        return std::get<std::string>(v);
    };
    auto& policy=TransferPolicy::instance();
    PolicyRule deny;
    deny.op=AccessOp::Write;
    deny.allow=false;
    deny.targetBearer=&study;
    deny.pathPattern="caption";
    deny.governingLaw=&choose;
    policy.addPolicyRule(deny);
    auto denied=apply(decoded);
    assert(!denied.anyWrote() && denied.nodes.at(0).reason==PropertyPath::PathResult::AccessDenied);
    assert(!study.hasPropertyCell("positionA") && !study.hasPropertyCell("preview") && caption()=="caption");
    policy.clearPolicyRules();
    assert(apply(decoded).anyWrote());
    const auto prior=study.getPropertyCell("preview");
    assert(prior.valid() && prior==study.getPropertyCell("positionA") && caption()=="noteA");
    auto another=decoded;
    another.children[0]=ActionNode::shareCell("preview","positionB");
    for (const auto& invalid:{ActionNode::copyCell("caption","missing"),
                             ActionNode::shareCell("preview","noteA"),
                             ActionNode::shareCell("positionB","noteA"),
                             ActionNode::weakCell("caption","noteA"),
                             ActionNode::set("caption",std::string("bad")),
                             ActionNode::copyCell("caption","position.x")}) {
        another.children[1]=invalid;
        assert(!apply(another).anyWrote());
        assert(study.getPropertyCell("preview")==prior && !study.hasPropertyCell("positionB"));
        assert(caption()=="noteA");
    }
    // Rebinding an existing pair must preserve the original owner's cell.
    assert(apply(decoded).anyWrote() && study.getPropertyCell("preview")==prior);
}

// Independent of the atelier. Encoded scalar fields can be retained, read,
// restored, and recaptured, including after the action text round trips.
static void testDeferredField() {
    Object instrument("probe");
    auto initial=std::make_shared<OntoMath::ScalarField>();
    initial->frequency=2.5f;
    instrument.setDynamicProperty("signal",initial);
    instrument.setDynamicProperty("archive",std::string{});
    instrument.setDynamicProperty("output",std::make_shared<OntoMath::ScalarField>());
    auto apply=[&](const ActionNode& action) {
        const auto spec=action.toJson();
        auto restored=ActionNode::fromJson(spec);
        assert(restored.toJson()==spec);
        ActionNode::TraceScope trace;
        restored.compile()(ECA::Event{},instrument);
        return trace.trace().anyWrote();
    };
    const auto encode=ActionNode::codecTransform("fieldToJson","signal","archive");
    const auto decode=ActionNode::codecTransform("fieldFromJson","archive","output");
    Prophetic::LawFacts facts;
    Prophetic::analyzeAction(decode,facts);
    assert(facts.writes.size()==1 && facts.writes.front().path=="output" &&
           facts.writes.front().range.isTop());
    assert(apply(encode));
    PropertyValue archived;
    assert(instrument.getDynamicProperty("archive",archived));
    initial->frequency=6.f;
    assert(apply(decode));
    PropertyValue output;
    assert(instrument.getDynamicProperty("output",output));
    assert(std::get<std::shared_ptr<OntoMath::ScalarField>>(output)->frequency==2.5f);
    for (auto bad:{"{","{}","{\"t\":\"scalar_field\",\"v\":null}","{\"t\":\"string\",\"v\":\"x\"}"}) {
        instrument.setDynamicProperty("archive",std::string(bad));
        assert(!apply(decode));
        PropertyValue retained;
        assert(instrument.getDynamicProperty("output",retained) && retained==output);
    }
    instrument.setDynamicProperty("archive",archived);
    auto group=ActionNode::sequence({decode,ActionNode::copyCell("archive","label")});
    instrument.setDynamicProperty("label",std::string("replaced"));
    group.bindTogether=true;
    assert(apply(group));
    PropertyValue replaced;
    assert(instrument.getDynamicProperty("archive",replaced) && std::get<std::string>(replaced)=="replaced");
    assert(!apply(group));
#if !defined(__EMSCRIPTEN__) && !defined(_WIN32)
    namespace fs=std::filesystem;
    const auto priorRoot=SaveSystem::saveRoot();
    const auto root=fs::temp_directory_path()/("earthcall-field-test-"+
        std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    assert(fs::create_directory(root));
    SaveSystem::setSaveRoot(root.string());
    const auto folder=root/"field-archive";
    auto put=ActionNode::codecTransform("fieldToArchive","signal","archive");
    auto get=ActionNode::codecTransform("fieldFromArchive","archive","output");
    // Even a refusal at the end of the request must not publish an earlier field.
    auto bad=ActionNode::sequence({put,ActionNode::copyCell("missing","label")});
    bad.bindTogether=true;
    assert(!apply(bad) && !fs::exists(folder));
    fs::create_directory_symlink(root,folder);
    assert(!apply(put));
    assert(fs::remove(folder));
    assert(apply(put));
    PropertyValue key;
    assert(instrument.getDynamicProperty("archive",key));
    const auto token=std::get<std::string>(key);
    assert(token.size()==73 && token.rfind("field-z1:",0)==0);
    const auto file=folder/token.substr(9);
    const auto timestamp=fs::last_write_time(file);
    assert(apply(put) && fs::last_write_time(file)==timestamp);
    auto& policy=TransferPolicy::instance();
    PolicyRule deny;
    deny.op=AccessOp::Read;
    deny.allow=false;
    deny.targetBearer=&instrument;
    deny.pathPattern="archive";
    policy.addPolicyRule(deny);
    assert(!apply(get));
    policy.clearPolicyRules();
    assert(apply(get));
    assert(instrument.getDynamicProperty("output",output));
    assert(std::get<std::shared_ptr<OntoMath::ScalarField>>(output)->frequency==6.f);
    // A key never substitutes a caller-supplied directory, absolute path,
    // staging record, symlink, or another valid field under the wrong digest.
    instrument.setDynamicProperty("archive",std::string("field-z1:../")+std::string(61,'0'));
    assert(!apply(get));
    instrument.setDynamicProperty("archive",key);
    fs::rename(file,root/"kept");
    fs::create_symlink(root/"kept",file);
    assert(!apply(get) && !apply(put));
    assert(fs::remove(file));
    const auto other=folder/std::string(64,'0');
    fs::copy_file(root/"kept",other);
    instrument.setDynamicProperty("archive",std::string("field-z1:")+std::string(64,'0'));
    assert(!apply(get));
    PropertyValue retained;
    assert(instrument.getDynamicProperty("output",retained) && retained==output);
    SaveSystem::setSaveRoot(priorRoot);
    fs::remove_all(root);
#endif
}

int main() {
    std::cout << "Testing ActionModel...\n";
    testAfterWrite();
    testBindTogether();
    testDeferredField();
    {
        ActionNode setNode = ActionNode::set("position.x", 10.5);
        assert(setNode.kind == ActionNode::Kind::Set);
        assert(setNode.path.toString() == "position.x");
        assert(std::get<double>(setNode.operand) == 10.5);

        ActionNode addNode = ActionNode::add("health", -10.0);
        assert(addNode.kind == ActionNode::Kind::Add);
        assert(addNode.path.toString() == "health");
        assert(std::get<double>(addNode.operand) == -10.0);
    }
    {
        ActionNode seq = ActionNode::sequence({
            ActionNode::set("a", 1.0),
            ActionNode::set("b", 2.0)
        });
        assert(seq.kind == ActionNode::Kind::Sequence);
        assert(seq.children.size() == 2);
        assert(seq.children[0].kind == ActionNode::Kind::Set);

        ActionNode par = ActionNode::parallel({
            ActionNode::add("c", 3.0)
        });
        assert(par.kind == ActionNode::Kind::Parallel);
        assert(par.children.size() == 1);
    }
    {
        ActionNode original = ActionNode::sequence({
            ActionNode::set("pos", 42.0),
            ActionNode::publish("event-type", "@subject", "@object")
        });
        json j = original.toJson();
        ActionNode restored = ActionNode::fromJson(j);
        assert(restored.kind == ActionNode::Kind::Sequence);
        assert(restored.children.size() == 2);
        assert(restored.children[0].kind == ActionNode::Kind::Set);
        assert(restored.children[0].path.toString() == "pos");
        assert(restored.children[1].kind == ActionNode::Kind::Publish);
        assert(restored.children[1].eventType == "event-type");
        assert(restored.children[1].publishSubject == "@subject");
    }
    {
        ActionNode setNode = ActionNode::set("score", 200.0);
        auto executor = setNode.compile();
        assert(executor != nullptr);
    }
    {
        ActionNode node = ActionNode::set("health", 50.0);
        assert(node.describe() == "set health 50");

        ActionNode glowNode = ActionNode::set("glow", 1.0);
        assert(glowNode.describe() == "set glow 1");

        ActionNode colorNode = ActionNode::set("color", glm::vec3(1.0f, 0.0f, 0.0f));
        assert(colorNode.describe() == "set color (1, 0, 0)");

        ActionNode toolNode = ActionNode::set("activeTool", "3DShapeGenerator");
        assert(toolNode.describe() == "set activeTool 3DShapeGenerator");

        ActionNode titleNode = ActionNode::set("title", "Hello World");
        assert(titleNode.describe() == "set title \"Hello World\"");

        assert(ActionNode::set("label", std::string{}).describe() == R"(set label "")");
        assert(ActionNode::set("epsilon", 1e-9).describe() != "set epsilon 0");
        assert(ActionNode::set("tinyVector", glm::vec3(1e-7f, 0.0f, 0.0f))
                   .describe() != "set tinyVector (0, 0, 0)");
        assert(ActionNode::set("quote", std::string("A \"quoted\" word"))
                   .describe() == R"(set quote "A \"quoted\" word")");
        assert(ActionNode::set("filepath", std::string("a\\b"))
                   .describe() == R"(set filepath "a\\b")");
        assert(ActionNode::set("note", std::string("a\nb\tc"))
                   .describe() == R"(set note "a\nb\tc")");

        ActionNode boolNode = ActionNode::set("enabled", true);
        assert(boolNode.describe() == "set enabled true");

        ActionNode addNode = ActionNode::add("health", -10.0);
        assert(addNode.describe() == "add -10 to health");

        ActionNode scaleNode = ActionNode::scale("speed", 2.0);
        assert(scaleNode.describe() == "scale speed by 2");

        ActionNode propNode = ActionNode::addProperty("target", "custom", 42.0);
        assert(propNode.describe() == "grant property 'custom' = 42");

        auto rev = node.reversibility();
        assert(rev.exact == false);
        assert(!rev.obstacles.empty());
    }
    std::cout << "ActionModel tests passed!\n";
    return 0;
}
