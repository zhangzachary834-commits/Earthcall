#include "ZonesOfEarth/AuthorsOfLaw/RoleMembership.hpp"
#include "Relation/Formation/MembershipWatch.hpp"
#include "ZonesOfEarth/Zone/Zone.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/GroupedReadSet.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include <chrono>
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"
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
                             ActionNode::weakCell("caption","caption"),
                             ActionNode::set("caption",std::string("bad")),
                             ActionNode::copyCell("caption","position.x")}) {
        another.children[1]=invalid;
        assert(!apply(another).anyWrote());
        assert(study.getPropertyCell("preview")==prior && !study.hasPropertyCell("positionB"));
        assert(caption()=="noteA");
    }
    // Rebinding an existing pair must preserve the original owner's cell.
    assert(apply(decoded).anyWrote() && study.getPropertyCell("preview")==prior);
    // The old unsupported weak case is now a valid mixed share/observe group.
    another.children[1]=ActionNode::weakCell("caption","noteA");
    assert(apply(another).anyWrote());
    assert(study.getPropertyCell("preview")==study.getPropertyCell("positionB"));
    assert(study.getPropertyCell("caption")==study.getPropertyCell("noteA"));
    assert(study.getPropertyCellMode("caption")==CellOwnershipMode::Weak);
}

// A plain sequence can announce a paused feed while the previous signal
// remains visible. Grouping must admit both transfers before changing either.
static void testGroupedObservation() {
    Object receiver("receiver");
    for (auto key:{"signal","idle","display","selection","paused"})
        receiver.setDynamicProperty(key,std::string(key));
    Law change("change-feed",{&receiver});
    auto apply=[&](const ActionNode& action) {
        change.setActionModel(ActionNode::fromJson(action.toJson()));
        assert(change.applyTo(receiver)==Law::ApplicationResult::Applied);
        return change.applicationLog().back().trace;
    };
    auto text=[&](const char* key) {
        PropertyValue v;
        assert(receiver.getDynamicProperty(key,v));
        return std::get<std::string>(v);
    };
    assert(apply(ActionNode::weakCell("display","signal")).anyWrote());
    const auto previous=receiver.getPropertyCell("display");
    auto pause=ActionNode::sequence({ActionNode::copyCell("paused","selection"),
                                      ActionNode::weakCell("display","idle")});
    auto& policy=TransferPolicy::instance();
    PolicyRule veto;
    veto.allow=false;
    veto.targetBearer=&receiver;
    veto.governingLaw=&change;
    veto.op=AccessOp::BorrowWeak;
    veto.pathPattern="idle";
    policy.addPolicyRule(veto);
    assert(apply(pause).anyWrote());
    assert(text("paused")=="selection" && receiver.getPropertyCell("display")==previous);
    std::cerr<<"Reproduced sequential half-pause"<<std::endl;
    policy.clearPolicyRules();
    receiver.setDynamicProperty("paused",std::string("paused"));
    pause.bindTogether=true;
    for (auto op:{AccessOp::BorrowWeak,AccessOp::Write}) {
        veto.op=op;
        veto.pathPattern=op==AccessOp::Write?"display":"idle";
        policy.addPolicyRule(veto);
        auto trace=apply(pause);
        assert(!trace.anyWrote() && trace.nodes.at(0).reason==PropertyPath::PathResult::AccessDenied);
        assert(receiver.getPropertyCell("display")==previous && text("paused")=="paused");
        assert(!receiver.hasPropertyCell("idle"));
        policy.clearPolicyRules();
    }
    // The last policy check can mutate the earlier scalar or detach
    // and restore the same weak cell. Neither may publish a stale group.
    for (bool reattach:{false,true}) {
        bool hit=false;
        veto.filter=[&](const AccessContext&) {
            hit=true;
            if (reattach) {
                assert(receiver.unbindPropertyCell("display"));
                assert(receiver.bindPropertyCell("display",previous,CellOwnershipMode::Weak));
            } else receiver.setDynamicProperty("selection",std::string("different"));
            return false;
        };
        policy.addPolicyRule(veto);
        assert(!apply(pause).anyWrote() && hit);
        policy.clearPolicyRules();
        assert(receiver.getPropertyCell("display")==previous && text("paused")=="paused");
        assert(!receiver.hasPropertyCell("idle"));
        receiver.setDynamicProperty("selection",std::string("selection"));
    }
    int notices=0;
    Singular::setPropertyChangeCallback([&](Singular* owner,const std::string& key) {
        if (owner!=&receiver || (key!="paused" && key!="display")) return;
        ++notices;
        assert(text("paused")=="selection" && receiver.getPropertyCell("display")==receiver.getPropertyCell("idle"));
    });
    assert(apply(pause).anyWrote());
    Singular::setPropertyChangeCallback(nullptr);
    assert(notices>=2 && receiver.getPropertyCellMode("display")==CellOwnershipMode::Weak);
    auto id=receiver.getPropertyCell("idle");
    auto& table=PropertyCellTable::instance();
    assert(id.valid() && table.getCell(id)->strongCount==1);
    assert(apply(pause).anyWrote() && receiver.getPropertyCell("display")==id);
    assert(receiver.unbindPropertyCell("idle"));
    assert(!table.getCell(id) || !table.getCell(id)->strongCount);
    assert(!apply(pause).anyWrote());
}

// Dots can be part of an authored slot name. Admission must retain the
// full registered identity through the policy check and the commit.
static void testGroupedDottedSlots() {
    Object relay("relay");
    for (auto k:{"new.left","new.right","out.left","out.right","right"})
        relay.setDynamicProperty(k,std::string(k));
    auto swap=ActionNode::sequence({ActionNode::copyCell("out.left","new.left"),
                                    ActionNode::copyCell("out.right","new.right")});
    swap.bindTogether=true;
    Law update("update-relay",{&relay});
    auto apply=[&] {
        update.setActionModel(ActionNode::fromJson(swap.toJson()));
        assert(update.applyTo(relay)==Law::ApplicationResult::Applied);
        return update.applicationLog().back().trace;
    };
    auto text=[&](const char* k) {
        PropertyValue v;
        assert(relay.getDynamicProperty(k,v));
        return std::get<std::string>(v);
    };
    {
        Law veto("relay-veto",{&relay});
        PolicyRule deny;
        deny.op=AccessOp::Write;
        deny.targetBearer=&relay;
        deny.pathPattern="out.right";
        deny.governingLaw=&veto;
        deny.allow=false;
        TransferPolicy::instance().addPolicyRule(deny);
        auto trace=apply();
        assert(!trace.anyWrote() && trace.nodes.at(0).reason==PropertyPath::PathResult::AccessDenied);
        assert(text("out.left")=="out.left" && text("out.right")=="out.right");
    }
    swap.children[1]=ActionNode::copyCell("out.right.missing","new.right");
    assert(!apply().anyWrote() && text("out.left")=="out.left");
    swap.children[1]=ActionNode::copyCell("out.right","new.right");
    assert(apply().anyWrote());
    assert(text("out.left")=="new.left" && text("out.right")=="new.right" && text("right")=="right");
}

// A denied final native copy must publish neither metadata nor earlier
// native fields. Every Property notification sees the entire accepted set.
static void testNativeProjection() {
    using Result=PropertyPath::PathResult;
    Object src, dst;
    src.setObjectID("origin");
    dst.setObjectID("projection");
    Universe::instance().setProvider([&](std::vector<Singular*>& out){out={&src,&dst};});
    src.setDynamicProperty("ticket",std::string("new"));
    dst.setDynamicProperty("ticket",std::string("old"));
    auto read=[](Object& obj,const std::string& key) {
        PropertyValue v;
        assert(PropertyPath::parse(key).getValue(obj,v)==Result::Ok);
        return v;
    };
    auto set=[&](const char* key,PropertyValue v) {
        assert(PropertyPath::parse(key).setValue(src,v)==Result::Ok);
    };
    set("field.expr",std::string("x+1"));
    set("field.extent",glm::vec3(2,3,4));
    set("rotation",glm::vec3(25,15,10));
    set("color",glm::vec3(.1f,.2f,.3f));
    const std::vector<std::string> keys={"ticket","field.expr","field.extent","rotation","color"};
    auto group=ActionNode::sequence({});
    group.bindTogether=true;
    for (const auto& k:keys) group.children.push_back(ActionNode::copyCell(k,"@origin."+k));
    Law show("project",{&dst});
    show.setActionModel(ActionNode::fromJson(group.toJson()));
    auto apply=[&] {
        assert(show.applyTo(dst)==Law::ApplicationResult::Applied);
        return show.applicationLog().back().trace;
    };
    int notices=0;
    // Existing rotation writes compose XYZ but read back through quaternion
    // decomposition (see no_black_box_test). Compare an independent ordinary
    // write, including its actual transform, not a widened angle tolerance.
    Object expected;
    expected.setRotationEulerDegrees(src.getRotationEulerDegrees());
    const auto observe=[&](Singular* obj,const std::string&) {
        if (obj!=&dst) return;
        ++notices;
        for (const auto& k:keys) {
            if (k=="rotation") {
                const auto requested=std::get<glm::vec3>(read(src,k));
                assert(requested==dst.getTargetRotationEulerDegrees());
                assert(dst.getTransform()==expected.getTransform());
                assert(dst.getRotationEulerDegrees()==expected.getRotationEulerDegrees());
            } else assert(read(src,k)==read(dst,k));
        }
    };
    auto& policy=TransferPolicy::instance();
    PolicyRule deny;
    deny.allow=false;
    deny.governingLaw=&show;
    for (const auto op:{AccessOp::Read,AccessOp::Write}) {
        deny.op=op;
        deny.targetBearer=op==AccessOp::Read ? &src : &dst;
        for (const auto& key:keys) {
            deny.pathPattern=key;
            policy.addPolicyRule(deny);
            // Policy installation itself invalidates reads of the affected slot.
            Singular::setPropertyChangeCallback(observe);
            auto refused=apply();
            Singular::setPropertyChangeCallback(nullptr);
            assert(!refused.anyWrote() && refused.nodes.at(0).reason==Result::AccessDenied);
            policy.clearPolicyRules();
            assert(!dst.hasField() && notices==0 && read(dst,"ticket")==PropertyValue(std::string("old")));
        }
    }
    Singular::setPropertyChangeCallback(observe);
    std::swap(group.children[1],group.children[2]);
    show.setActionModel(group);
    assert(!apply().anyWrote() && !dst.hasField() && notices==0);
    std::swap(group.children[1],group.children[2]);
    show.setActionModel(group);
    assert(apply().anyWrote() && notices==5);
    Singular::setPropertyChangeCallback(nullptr);

    // The opt-in copy keeps the receiver's translation and scale. Legacy
    // rotation above still means an ordinary Euler write.
    auto orient=ActionNode::fromJson(json{{"kind",25},{"input","@origin.rotation"},
        {"path","rotation"},{"propertyName","copyOrientation"}});
    auto selection=ActionNode::sequence({group.children.front(),orient});
    selection.bindTogether=true;
    show.setActionModel(ActionNode::fromJson(selection.toJson()));
    glm::mat4 base(1.f);
    base[0][0]=2; base[1][1]=3; base[2][2]=4;
    base[3]=glm::vec4(5,6,7,1);
    dst.setTransform(base);
    dst.setDynamicProperty("ticket",std::string("old"));
    for (int i=0;i<5;++i) {
        deny.pathPattern=i<2?"rotation":"transform";
        deny.targetBearer=(i==0 || i==2)?&src:&dst;
        deny.op=(i==1 || i==4)?AccessOp::Write:AccessOp::Read;
        policy.addPolicyRule(deny);
        const auto denied=apply();
        assert(!denied.anyWrote() && denied.nodes.at(0).reason==Result::AccessDenied);
        policy.clearPolicyRules();
        assert(dst.getTransform()==base && read(dst,"ticket")==PropertyValue(std::string("old")));
    }
    const auto original=src.getTransform();
    for (float x:{0.f,-1.f}) {
        auto invalid=glm::mat4(1.f);
        invalid[0][0]=x;
        src.setTransform(invalid);
        assert(!apply().anyWrote() && dst.getTransform()==base);
    }
    auto shear=glm::mat4(1.f);
    shear[1][0]=.3f;
    src.setTransform(shear);
    assert(!apply().anyWrote() && dst.getTransform()==base);
    auto scaled=original;
    scaled[0]*=3.f; scaled[1]*=7.f; scaled[2]*=2.f;
    scaled[3]=glm::vec4(-1,4,5,1);
    src.setTransform(scaled);
    notices=0;
    Singular::setPropertyChangeCallback([&](Singular* obj,const std::string& key) {
        if (obj!=&dst) return;
        assert(key=="rotation" || key=="transform" || key=="ticket");
        ++notices;
        assert(read(dst,"ticket")==PropertyValue(std::string("new")));
        const auto matrix=dst.getTransform();
        assert(matrix[3]==base[3]);
        for (int i=0;i<3;++i)
            assert(glm::length(matrix[i]-original[i]*base[i][i])<1e-5f);
    });
    assert(apply().anyWrote() && notices==3);
    Singular::setPropertyChangeCallback(nullptr);
    selection.children.push_back(group.children[3]);
    show.setActionModel(selection);
    assert(!apply().anyWrote()); // a second writer to rotation
    Universe::instance().setProvider({});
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

static void testValidatedTogether() {
    Object study("validation-study");
    for (const auto& key:{"first","second","left","right","evidence"})
        study.setDynamicProperty(key,std::string(key));
    auto group=ActionNode::sequence({ActionNode::copyCell("left","first"),
                                     ActionNode::copyCell("right","second")});
    group.bindTogether=true;
    group.propertyName="selection";
    const auto spec=group.toJson();
    assert(spec.contains("validatedTogether") && !spec.contains("bindTogether"));
    const auto decoded=ActionNode::fromJson(spec);
    assert(decoded.toJson()==spec);
    for (const auto& key:{"children","afterWrite","bindTogether"}) {
        auto mixed=spec;
        mixed[key]=json::array();
        bool rejected=false;
        try { (void)ActionNode::fromJson(mixed); }
        catch (const std::invalid_argument&) { rejected=true; }
        assert(rejected);
    }
    Law choose("guarded-study",{&study});
    choose.setActionModel(decoded);
    auto apply=[&] {
        const auto result=choose.applyTo(study);
        assert(result==Law::ApplicationResult::Applied);
        return choose.applicationLog().back().trace.anyWrote();
    };
    auto read=[&](const char* key) {
        PropertyValue v;
        assert(study.getDynamicProperty(key,v));
        return std::get<std::string>(v);
    };
    assert(!apply());
    for (int trial=0;trial<6;++trial) {
        GroupedReadSet scope("selection",[&]{return trial!=1;});
        scope.watch("",study,"evidence",true);
        auto observe=[](const char* text) {
            GroupedReadSet::observe(PropertyPath::parse("evidence"),std::string(text));
        };
        if (trial!=0) observe(trial==2?"stale":"evidence");
        if (trial==3) observe("conflict");
        if (trial==4) study.setDynamicProperty("evidence",std::string("changed"));
        if (trial==5) observe("changed");
        const bool accepted=apply();
        assert(!accepted && read("left")=="left" && read("right")=="right");
    }
    GroupedReadSet scope("selection",[]{return true;});
    scope.watch("",study,"evidence",true);
    GroupedReadSet::observe(PropertyPath::parse("evidence"),std::string("changed"));
    assert(apply() && read("left")=="first" && read("right")=="second");
    assert(!apply());
}

static void testSharedGroup() {
    using Mode=CellOwnershipMode;
    Object o("shared-study");
    for (auto key:{"source","alias","target","peer","caption","title","evidence","weak"})
        o.setDynamicProperty(key,std::string(key));
    auto& table=PropertyCellTable::instance();
    auto make=[&](const char* key,const char* value) {
        auto id=Earthcall::StringInterner::intern(key);
        auto cell=table.allocateCell(std::string(value),Mode::Shared,&o,id);
        assert(o.bindPropertyCell(id,cell,Mode::Shared));
        return cell;
    };
    auto evidence=make("evidence","ok");
    assert(o.bindPropertyCell("weak",evidence,Mode::Weak));
    const auto source=make("source","new");
    const auto target=make("target","old");
    assert(o.bindPropertyCell("peer",target,Mode::Shared));
    Law law("select-shared",{&o});
    auto run=[&](ActionNode first,ActionNode last,auto mutate) {
        auto group=ActionNode::sequence({first,last});
        group.bindTogether=true;
        group.propertyName="trial";
        law.setActionModel(ActionNode::fromJson(group.toJson()));
        GroupedReadSet scope("trial",[]{return true;});
        scope.watch("",o,"weak",true);
        GroupedReadSet::observe(PropertyPath::parse("weak"),std::string("ok"));
        mutate();
        assert(law.applyTo(o)==Law::ApplicationResult::Applied);
        return law.applicationLog().back().trace.anyWrote();
    };
    auto copy=ActionNode::copyCell("target","source");
    auto label=ActionNode::copyCell("caption","title");
    auto share=ActionNode::shareCell("alias","source");
    auto noop=[]{};
    {
        GroupedReadSet scope("same-mode",[]{return true;});
        scope.watch("",o,"evidence",true);
        GroupedReadSet::observe(PropertyPath::parse("evidence"),std::string("ok"));
        assert(o.convertPropertyCellToShared("evidence"));
        assert(GroupedReadSet::consume("same-mode",o));
    }
    {
        GroupedReadSet scope("inline",[]{return true;});
        scope.watch("",o,"caption",true);
        GroupedReadSet::observe(PropertyPath::parse("caption"),std::string("caption"));
        assert(o.bindPropertyCell("caption",target,Mode::Shared));
        assert(o.unbindPropertyCell("caption"));
        assert(o.setDynamicProperty("caption",std::string("caption")));
        assert(!GroupedReadSet::consume("inline",o));
    }
    {
        Object bearer("move-trial");
        bearer.setDynamicProperty("flag",true);
        GroupedReadSet scope("move",[]{return true;});
        scope.watch("",bearer,"flag",true);
        GroupedReadSet::observe(PropertyPath::parse("flag"),true);
        Object away(std::move(bearer));
        bearer=std::move(away);
        assert(bearer.getDynamicPropertyPtr(Earthcall::StringInterner::intern("flag")));
        assert(!GroupedReadSet::consume("move",bearer));
    }
    // Reattachment to a still-live cell restores every endpoint comparison.
    // The outer dispatch must remember the break across a nested scope.
    assert(!run(share,label,[&]{
        GroupedReadSet nested("nested",[]{return true;});
        assert(o.unbindPropertyCell("weak"));
        assert(o.bindPropertyCell("weak",evidence,Mode::Weak));
        nested.watch("",o,"weak",true);
        GroupedReadSet::observe(PropertyPath::parse("weak"),std::string("ok"));
        assert(GroupedReadSet::consume("nested",o));
    }));
    assert(!o.hasPropertyCell("alias"));
    assert(!run(copy,ActionNode::copyCell("peer","title"),noop));
    assert(!run(share,label,[&]{assert(o.bindPropertyCell("weak",evidence,Mode::Shared));}));
    assert(o.bindPropertyCell("weak",evidence,Mode::Weak));
    assert(!run(share,label,[&]{assert(o.unbindPropertyCell("evidence"));}));
    assert(table.isExpired(evidence) && !o.hasPropertyCell("alias"));
    evidence=make("evidence","ok");
    assert(o.bindPropertyCell("weak",evidence,Mode::Weak));
    PolicyRule hook;
    hook.targetBearer=&o;
    hook.op=AccessOp::Write;
    hook.governingLaw=&law;
    hook.pathPattern="caption";
    bool fired=false;
    hook.filter=[&](const AccessContext&) {
        if (!fired) {
            fired=true;
            assert(o.bindPropertyCell("target",source,Mode::Shared));
        }
        return false;
    };
    TransferPolicy::instance().addPolicyRule(hook);
    assert(!run(copy,label,noop) && fired);
    TransferPolicy::instance().clearPolicyRules();
    assert(o.bindPropertyCell("target",target,Mode::Shared));
    assert(table.getCell(target)->value==PropertyValue(std::string("old")));
    PropertyValue v;
    assert(o.getDynamicProperty("caption",v) && std::get<std::string>(v)=="caption");
    // A later permission check can detach and restore an earlier destination.
    hook.filter=[&](const AccessContext&) {
        assert(o.unbindPropertyCell("target"));
        assert(o.bindPropertyCell("target",target,Mode::Shared));
        return false;
    };
    TransferPolicy::instance().addPolicyRule(hook);
    assert(!run(copy,label,noop));
    TransferPolicy::instance().clearPolicyRules();
    assert(table.getCell(target)->value==PropertyValue(std::string("old")));
    assert(o.getDynamicProperty("caption",v) && std::get<std::string>(v)=="caption");
    // An unrelated observer on the same cell is independent.
    assert(run(copy,label,[&]{
        assert(o.unbindPropertyCell("peer"));
        assert(o.bindPropertyCell("peer",target,Mode::Shared));
    }));
    assert(o.getDynamicProperty("peer",v) && std::get<std::string>(v)=="new");
    assert(o.getDynamicProperty("caption",v) && std::get<std::string>(v)=="title");
    assert(run(share,label,noop) && o.getPropertyCell("alias")==source);
}

static void testRelatedContinuity() {
    Object from("source"),to("target"),other("other"),twin("twin");
    from.setObjectID("origin");
    to.setObjectID("destination");
    twin.setObjectID("destination");
    other.setObjectID("unrelated");
    from.setDynamicProperty("proof",true);
    Zone zone("relation-trial","default");
    auto& graph=zone.formation();
    auto edge=std::make_shared<Relation>("trial-link",from,to,true);
    assert(graph.addRelation(edge));
    auto side=std::make_shared<Relation>("trial-link",other,to,true);
    assert(graph.addRelation(side));
    auto& world=Universe::instance();
    const auto previous=world.zones();
    world.setActiveZones({&zone});
    const auto condition=ConditionNode::related("trial-link","destination");
    auto direct=condition.compile();
    auto residual=condition.compileAssumingCategoryRoute("trial-link","destination");
    for (int trial=0;trial<6;++trial) {
        world.setActiveZones({&zone});
        GroupedReadSet scope("trial",[]{return true;});
        scope.watch("",from,"proof",true);
        GroupedReadSet::observe(PropertyPath::parse("proof"),true);
        ECA::Event event{};
        assert((trial%2?direct:residual)(event,from));
        assert(direct(event,other));
        if (trial==0) side->directed=false;
        if (trial==1) edge->bind(&from,&twin);
        if (trial==2) edge->directed=false;
        if (trial==3) edge->type="changed";
        if (trial==4) world.clearActiveZones();
        if (trial==5) {
            // Only mutate this disposable graph. Equal endpoints and type
            // on a replacement cannot attest to the original edge.
            assert(graph.removeRelation(edge));
            assert(graph.addRelation(std::make_shared<Relation>("trial-link",from,to,true)));
        }
        assert(GroupedReadSet::consume("trial",from)==(trial==0));
        edge->bind(&from,&to);
        edge->directed=side->directed=true;
        edge->type="trial-link";
    }
    world.setActiveZones(previous);
}

static void testAbsentRelation() {
    Object source("source"),target("target"),other("other");
    source.setObjectID("source");
    target.setObjectID("target");
    other.setObjectID("other");
    source.setDynamicProperty("proof",true);
    auto& world=Universe::instance();
    auto previous=world.zones();
    for (int trial=0;trial<10;++trial) {
        Zone zone("negative-trial","default");
        world.setActiveZones({&zone});
        GroupedReadSet scope("negative",[]{return true;});
        scope.watch("",source,"proof",true);
        GroupedReadSet::observe(PropertyPath::parse("proof"),true);
        if (trial==7) world.setApplicationEvent(&source,&target);
        auto absent=ConditionNode::negate(ConditionNode::related(
            trial==5?"":"suspended",trial==6?"":trial==7 || trial==8?"@event.object":"target")).compile();
        assert(absent(ECA::Event{},source));
        if (trial==7) world.clearApplicationEvent();
        auto edge=std::make_shared<Relation>(trial==4 || trial==5?"other-kind":"suspended",
            trial==1 || trial==2?target:source,
            trial==1 || trial==2?source:trial==3 || trial==6?other:target,trial!=2);
        if (trial==9) world.clearActiveZones();
        else if (trial!=8) assert(zone.formation().addRelation(edge));
        if (trial==0) edge->forgetEndpoint(&target);
        const bool accepted=GroupedReadSet::consume("negative",source);
        assert(accepted==(trial==1 || trial==3 || trial==4));
        world.clearActiveZones();
    }
    world.setActiveZones(previous);
}

static void testRelationAlternatives() {
    using C=ConditionNode;
    Object from("from"),to("to");
    from.setObjectID("origin");
    to.setObjectID("destination");
    from.setDynamicProperty("proof",true);
    auto& world=Universe::instance();
    const auto previous=world.zones();
    for (int trial=0;trial<8;++trial) {
        Zone zone("alternatives","default");
        world.setActiveZones({&zone});
        auto edge=[&](const std::string& type) {
            auto r=std::make_shared<Relation>(type,from,to,true,1.f);
            assert(zone.formation().addRelation(r));
            return r;
        };
        auto a=edge("a"),b=edge("b"),c=edge("c"),d=edge("d");
        auto has=[](const std::string& type){return C::related(type,"destination");};
        auto first=C::all({has("a"),has("b")});
        auto second=C::all({has("c"),has("d")});
        if (trial==2) d->type="inactive";
        if (trial==3) b->type="inactive"; // first branch fails after observing a
        if (trial==4) first=C::negate(has("block"));
        if (trial==5) second=C::all({has("c"),C::any({has("d"),has("other")})});
        auto formula=C::any({first,second});
        if (trial==6) formula=C::all({has("a"),formula});
        if (trial==7) formula=C::all({formula,C::any({has("a"),has("b")})});
        GroupedReadSet scope("trial",[]{return true;});
        scope.watch("",from,"proof",true);
        GroupedReadSet::observe(PropertyPath::parse("proof"),true);
        assert(formula.compile()(ECA::Event{},from));
        a->type="lost";
        if (trial==1) d->type="lost"; // b and c cannot form a new branch
        if (trial==2) d->type="d"; // late completion
        if (trial==4) edge("block");
        if (trial==7) b->type="lost"; // c and d survive, but the second Any fails
        const bool ok=GroupedReadSet::consume("trial",from);
        assert(ok==(trial==0 || trial==3 || trial==4 || trial==5));
        world.clearActiveZones();
    }
    world.setActiveZones(previous);
}

static void testMixedAlternatives() {
    using C=ConditionNode;
    auto& world=Universe::instance();
    const auto previous=world.zones();
    for (int trial=0;trial<7;++trial) {
        Object from("from"),to("to");
        from.setObjectID("origin");
        to.setObjectID("destination");
        from.setDynamicProperty("proof",true);
        from.setDynamicProperty("left",trial!=4);
        from.setDynamicProperty("right",true);
        Zone zone("mixed-trial","default");
        world.setActiveZones({&zone});
        auto edge=std::make_shared<Relation>("backup",from,to,true,1.f);
        assert(zone.formation().addRelation(edge));
        auto graph=C::related("backup","destination");
        auto cmp=C::comparePaths("left",C::Op::Eq,"right");
        auto formula=trial==2 ? C::any({graph,cmp}) : C::any({cmp,graph});
        if (trial==6) formula=C::any({C::all({formula,graph}),cmp});
        GroupedReadSet scope("trial",[]{return true;});
        scope.watch("",from,"proof",true);
        GroupedReadSet::observe(PropertyPath::parse("proof"),true);
        scope.watch("",from,"left",false,&from);
        scope.watch("",from,"right",false,trial==3 ? nullptr : &from);
        assert(formula.compile()(ECA::Event{},from));
        if (trial==1 || trial==2) edge->type="lost"; // skipped comparison cannot rescue trial 2
        if (trial==1 || trial==3) from.setDynamicProperty("right",false);
        else if (trial==5) from.setDynamicProperty("proof",false);
        else if (trial!=2) from.setDynamicProperty("left",trial==4);
        // Trial 3 lacks a branch declaration for the RHS. Trial 4's initial
        // comparison failed, so its reads cannot veto the surviving edge.
        assert(GroupedReadSet::consume("trial",from)==(trial==0 || trial==4 || trial==6));
        world.clearActiveZones();
    }
    world.setActiveZones(previous);
}

static void testSourceRosterContinuity() {
    Zone source("source","default"),other("other","default");
    auto a=std::make_shared<Object>("a"),b=std::make_shared<Object>("b");
    auto rev=source.objectRosterRevision();
    source.clearOwnedObjects();
    assert(!source.removeObject(a.get()));
    assert(source.objectRosterRevision()==rev);
    source.addObject(a);
    assert(source.objectRosterRevision()!=rev);
    const auto original=source.getOwnedObjects();
    rev=source.objectRosterRevision();
    other.addObject(b);
    source.replaceObjectProjection(original);
    assert(source.objectRosterRevision()==rev);
    assert(source.removeObject(a.get()));
    assert(source.objectRosterRevision()!=rev);
    source.addObject(a);
    assert(source.getOwnedObjects()==original && source.objectRosterRevision()!=rev);
    rev=source.objectRosterRevision();
    source.clearOwnedObjects();
    assert(source.objectRosterRevision()!=rev);
    source.replaceObjectProjection({a,b});
    rev=source.objectRosterRevision();
    source.replaceObjectProjection({b,a});
    assert(source.objectRosterRevision()!=rev);
    rev=source.objectRosterRevision();
    Zone away(std::move(source));
    assert(source.objectRosterRevision()!=rev);
    rev=source.objectRosterRevision();
    const auto awayRev=away.objectRosterRevision();
    source=std::move(away);
    assert(source.objectRosterRevision()!=rev && away.objectRosterRevision()!=awayRev);
    rev=source.objectRosterRevision();
    source=other;
    assert(source.objectRosterRevision()!=rev);
}

static void testNamedContinuity() {
    Zone source("source","default");
    auto a=std::make_shared<Object>("a"), b=std::make_shared<Object>("b");
    source.addObject(a);
    source.addObject(b);
    auto& f=source.formation();
    MembershipWatch roster;
    roster.requirePresent(source,a.get(),true);
    MembershipWatch formed;
    formed.requirePresent(f,a.get(),f.hasMember(a.get()));
    source.replaceObjectProjection({b,a});
    source.replaceObjectProjection({a});
    source.replaceObjectProjection({a,b});
    assert(f.releaseMember(b.get()));
    f.addMember(b.get());
    assert(roster.uninterrupted() && formed.uninterrupted());
    {
        MembershipWatch nested;
        nested.requirePresent(f,b.get(),f.hasMember(b.get()));
        assert(f.releaseMember(a.get()));
        f.addMember(a.get());
        assert(!formed.uninterrupted() && nested.uninterrupted() && roster.uninterrupted());
    }
    MembershipWatch fresh;
    fresh.requirePresent(f,a.get(),f.hasMember(a.get()));
    source.replaceObjectProjection({b});
    source.replaceObjectProjection({a,b});
    assert(!roster.uninterrupted() && fresh.uninterrupted());
    f.clearMembers();
    assert(!fresh.uninterrupted());
    MembershipWatch absent;
    absent.requirePresent(f,a.get(),f.hasMember(a.get()));
    f.addMember(a.get());
    assert(!absent.uninterrupted());
    MembershipWatch multiple;
    multiple.requirePresent(source,a.get(),true);
    multiple.requirePresent(source,b.get(),true);
    assert(source.removeObject(b.get()));
    source.addObject(b);
    assert(!multiple.uninterrupted());
    MembershipWatch moved;
    moved.requirePresent(source,a.get(),true);
    Zone away(std::move(source));
    source=std::move(away);
    assert(!moved.uninterrupted());
}

static void testRoleMembership() {
    auto origin=std::make_shared<Zone>("workshop","default");
    auto holder=std::make_shared<Zone>("gallery","default");
    auto work=std::make_shared<Object>("work"),other=std::make_shared<Object>("other");
    work->setObjectID("one");
    other->setObjectID("two");
    origin->addObject(work);
    origin->addObject(other);
    auto group=std::make_shared<Formation>();
    assert(group->setIdentifier("admitted") && holder->retainSingular(group));
    group->addMember(work.get());
    group->addMember(other.get());
    auto role=std::make_shared<Relation>("featured",*origin,*work,true);
    auto& graph=origin->formation();
    auto capture=[&](MembershipWatch& watch) {
        return watchRoleMembership(watch,origin,"featured",holder,"admitted");
    };
    MembershipWatch watch;
    auto missing=capture(watch);
    assert(graph.addRelation(role));
    assert(!missing());
    assert(!watchRoleMembership(watch,origin,"featured",origin,"admitted")());
    auto valid=capture(watch);
    assert(valid() && watch.uninterrupted());
    assert(group->releaseMember(other.get()));
    group->addMember(other.get());
    assert(valid() && watch.uninterrupted());
    role->bind(origin.get(),other.get());
    assert(!valid()); // both qualify, but the original participant changed
    MembershipWatch second;
    auto rerouted=capture(second);
    assert(rerouted());
    assert(group->releaseMember(other.get()));
    group->addMember(other.get());
    assert(!second.uninterrupted() && watch.uninterrupted());
    role->directed=false;
    assert(!capture(watch)());
    role->directed=true;
    auto rival=std::make_shared<Relation>("featured",*origin,*work,true);
    assert(graph.addRelation(rival));
    assert(!rerouted() && !capture(watch)());
    assert(graph.removeRelation(rival));
    assert(capture(watch)());
    auto before=capture(watch);
    holder->clearStoredSingulars();
    auto replacement=std::make_shared<Formation>();
    assert(replacement->setIdentifier("admitted"));
    replacement->addMember(other.get());
    assert(holder->retainSingular(replacement));
    assert(!before() && capture(watch)());
    auto pending=std::make_shared<Relation>("featured",origin->getIdentifier(),"unknown",true);
    assert(!graph.addRelation(pending));
    assert(!capture(watch)());
}

int main() {
    testRoleMembership();
    testNamedContinuity();
    testSourceRosterContinuity();
    testMixedAlternatives();
    testRelationAlternatives();
    testAbsentRelation();
    testRelatedContinuity();
    testSharedGroup();
    testValidatedTogether();
    std::cout << "Testing ActionModel...\n";
    testAfterWrite();
    testBindTogether();
    testGroupedObservation();
    testGroupedDottedSlots();
    testNativeProjection();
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
