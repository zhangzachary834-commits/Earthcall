// Disposable pointer and viewport verification only. Not compiled into the launcher.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 22:12 PST
#pragma once
#include "home_swatch_offscreen.hpp"
#include "Singularity/OntoMath/LinearAlgebra.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "Singularity/Screen/ScreenRecorder.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "../../third_party/stb/stb_image.h"
#include <thread>

static PropertyValue read(Singular& obj,const std::string& key) {
    PropertyValue value;
    require(PropertyPath::parse(key).getValue(obj,value)==PropertyPath::PathResult::Ok,
            obj.getIdentifier()+" missing "+key);
    return value;
}

static void run(Session& session,const std::string& phase) {
    OffscreenTarget offscreen;
    offscreen.start();
    session.app.tick(.016f);
    session.finish(false);
    auto* input=Singularity::Input::InteractionChannel::find(session.laws);
    auto* recorder=Singularity::Screen::ScreenRecorder::find(session.laws);
    require(recorder && std::get<std::string>(read(*recorder,"mode"))=="viewport","viewport only");
    lawSetValue(*recorder,PropertyPath::parse("recordCursor"),false);
    auto capture=[&](const std::string& name) {
        const auto folder=fs::current_path()/name;
        fs::create_directories(folder);
        lawSetValue(*recorder,PropertyPath::parse("outputPath"),folder.string());
        for (int i=0; i<24; ++i) {
            if (i%6==4) lawSetValue(*recorder,PropertyPath::parse("snapshot"),true);
            session.app.tick(.016f);
            session.finish(false);
            std::this_thread::sleep_for(std::chrono::milliseconds(25));
            const auto path=fs::path(std::get<std::string>(read(*recorder,"lastSnapshotPath")));
            if (fs::exists(path) && fs::equivalent(path.parent_path(),folder)) {
                fs::copy_file(path,name+".png");
                return;
            }
        }
        throw std::runtime_error("No frame for "+name);
    };
    auto clickImpl=[&](float x,float y, bool captured, std::string* caughtError) {
        std::cerr<<"Click "<<x<<","<<y<<" in "<<mgr.active().getIdentifier()<<std::endl;
        for (bool held : {false,true,true,false}) {
            Singularity::Input::InteractionChannel::Sense sense;
            sense.windowWidth=1280;
            sense.windowHeight=720;
            sense.pointerX=x;
            sense.pointerY=y;
            sense.rayOrigin={0,.9f,6};
            sense.rayDirection=glm::normalize(glm::vec3(x-640,360-y,-870));
            sense.left=held;
            sense.uiCaptured=captured;
            input->pointerLocked=false;
            std::vector<Object*> reachable;
            for (auto& obj : mgr.active().objects()) if (obj) reachable.push_back(obj.get());
            input->observePending(sense,reachable);
            session.laws.tick();
            for (const auto& e : session.clicks) std::cerr<<"Hit "<<e.subject->getIdentifier()<<std::endl;
            for (const auto& e : session.requests) std::cerr<<"Request "<<e.type<<std::endl;
            if (caughtError) {
                try { session.finish(!held); }
                catch (const std::exception& ex) { *caughtError=ex.what(); }
            } else {
                session.finish(!held);
            }
        }
        session.settle();
    };
    auto click=[&](float x,float y, bool captured=false) { clickImpl(x,y,captured,nullptr); };
    auto clickExpectFail=[&](float x,float y, const std::string& substr) {
        std::string err;
        clickImpl(x,y,false,&err);
        require(err.find(substr)!=std::string::npos, "Expected error containing '"+substr+"', got '"+err+"'");
    };
    auto& home=*mgr.zones()[Session::index("SwatchHouse")];
    auto& garden=*mgr.zones()[Session::index("ShapeGarden")];
    auto& open=*Session::target("room-open");
    auto& view=*Session::target("room-form");
    auto works=[&](){
        std::vector<Object*> result;
        for (auto& obj : garden.getOwnedObjects())
            if (obj && obj->hasDynamicProperty("shapeGardenGenerated")) result.push_back(obj.get());
        return result;
    };
    require(&mgr.active()==&home,"Start at Home");
    if (phase.rfind("history-",0)==0) {
        click(176,80);
        auto& desk=*Session::target("atelier-artwork");
        auto depth=[&](int undo,int redo) {
            for (auto [key,count]:{std::pair<std::string,int>{"undo",undo},{"redo",redo}}) {
                for(int n=1;n<=4;++n) {
                    const auto suffix=n==1 ? std::string{} : std::to_string(n);
                    auto stored=read(desk,key+suffix);
                    auto flag=std::string(key=="undo"?"canUndo":"canRedo")+suffix;
                    require(read(desk,flag)==PropertyValue(n<=count),"History availability "+flag);
                    if (desk.hasDynamicProperty("historyEmpty")) {
                        require(std::get<std::string>(stored).empty()==(n>count),"Encoded history "+flag);
                        continue;
                    }
                    auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(stored);
                    require(field && field->astDefinition.pieces.size()==(n<=count?257u:1u),
                            "History payload "+key+suffix+" at "+std::to_string(count));
                }
            }
        };
        if (phase=="history-fill") {
            depth(0,0);
            for(int n=4;n<=10;++n) {
                click(945,457);
                require(read(desk,"page")==PropertyValue(double(n)),"New original "+std::to_string(n));
                depth(0,0);
            }
            if (desk.hasDynamicProperty("historyEmpty")) {
                PolicyRule deny;
                deny.allow=false;
                deny.op=AccessOp::Write;
                deny.targetBearer=&desk;
                deny.pathPattern="undo";
                deny.governingLaw=session.laws.find("atelier-pixel-0-0");
                require(deny.governingLaw,"Stroke Law");
                const auto canvas=read(desk,"canvas"), rev=read(desk,"revision");
                TransferPolicy::instance().addPolicyRule(deny);
                click(210,142);
                TransferPolicy::instance().clearPolicyRules();
                depth(0,0);
                require(read(desk,"canvas")==canvas && read(desk,"revision")==rev,
                        "Refused capture must stop the stroke");
            }
            for(int n=1;n<=4;++n) { click(182+28*n,142); depth(n,0); }
            for(int n=1;n<=4;++n) { click(1140,144); depth(4-n,n); }
        } else if (phase=="history-unavailable") {
            // Reopening and editing are independent of a dormant missing field.
            depth(0,4);
            std::vector<PropertyValue> before;
            for (const auto k:{"canvas","undo","redo","redo2","redo3","redo4","revision"})
                before.push_back(read(desk,k));
            click(1140,238);
            depth(0,4);
            size_t i=0;
            for (const auto k:{"canvas","undo","redo","redo2","redo3","redo4","revision"})
                require(read(desk,k)==before[i++],"Missing or corrupt payload moved a slot");
            return;
        } else if (phase=="history-drain") {
            depth(0,4);
            if (desk.hasDynamicProperty("historyEmpty")) {
                const auto prior=read(desk,"canvas");
                const auto top=read(desk,"redo");
                PolicyRule deny;
                deny.allow=false;
                deny.op=AccessOp::Write;
                deny.targetBearer=&desk;
                deny.pathPattern="redo4";
                deny.governingLaw=session.laws.find("atelier-tool-redo");
                require(deny.governingLaw,"Redo Law");
                TransferPolicy::instance().addPolicyRule(deny);
                click(1140,238);
                TransferPolicy::instance().clearPolicyRules();
                depth(0,4);
                require(read(desk,"canvas")==prior && read(desk,"redo")==top,"Denied restore moved history");
                require(desk.setDynamicProperty("redo",std::string("{broken")),"Inject invalid text");
                click(1140,238);
                depth(0,4);
                require(read(desk,"canvas")==prior && std::get<std::string>(read(desk,"redo"))=="{broken",
                        "Malformed snapshot changed canvas or shifted history");
                require(desk.setDynamicProperty("redo",top),"Restore disposable snapshot");
            }
            click(1140,238); depth(1,3);
            click(1140,144); depth(0,4);
            click(350,142); depth(1,0);
            click(1140,238); depth(1,0);
            click(1140,332); depth(2,0);
            click(1140,144); depth(1,1);
            click(740,220); depth(0,0);
        } else {
            depth(0,0);
            click(940,220); depth(1,1);
            auto canvas=std::get<std::shared_ptr<OntoMath::VectorField>>(read(desk,"canvas"));
            auto c=canvas->astDefinition.evaluate({{"u",350./1280.},{"v",142./720}});
            require(c && glm::length(std::get<glm::vec3>(*c)-glm::vec3(1,.84f,0))<.01f,
                    "Restored stroke after Clear and restart");
            click(1140,238); depth(2,0);
            click(1140,144); depth(1,1);
        }
        click(1140,610);
        return;
    }
    if (phase=="selection-denied") {
        click(176,80);
        auto& desk=*Session::target("atelier-artwork");
        auto& policy=TransferPolicy::instance();
        auto* a=Session::target("atelier-original-A");
        auto* b=Session::target("atelier-original-B");
        auto* label=Session::target("atelier-label");
        auto verify=[&](Singular* expected) {
            for (auto k:{"canvas","undo","redo","canUndo","canRedo","revision",
                         "undo2","redo2","canUndo2","canRedo2","undo3","redo3","canUndo3","canRedo3",
                         "undo4","redo4","canUndo4","canRedo4"})
                require(desk.getPropertyCell(k).valid() && desk.getPropertyCell(k)==expected->getPropertyCell(k),
                        std::string("Mixed selection at ")+k);
            require(read(desk,"activeWork")==read(*expected,"paintingKey") &&
                    read(desk,"page")==read(*expected,"page") &&
                    read(*label,"displayName")==read(*expected,"caption"),"Mixed selection metadata");
        };
        verify(a);
        auto blocked=[&](AccessOp op,Singular* target,const char* path,bool turn) {
            PolicyRule deny;
            deny.allow=false;
            deny.op=op;
            deny.targetBearer=target;
            deny.pathPattern=path;
            auto* law=session.laws.find(turn?"atelier-next-turn":"atelier-choose-B");
            require(law,"Selection Law loaded");
            deny.governingLaw=law;
            policy.addPolicyRule(deny);
            click(turn?940:950,turn?220:399);
            policy.clearPolicyRules();
            require(!law->applicationLog().empty(),"No selection attempt");
            const auto& trace=law->applicationLog().back().trace;
            require(!trace.anyWrote() && !trace.nodes.empty() &&
                    trace.nodes.back().reason==PropertyPath::PathResult::AccessDenied,"Expected policy refusal");
            verify(a);
            require(!b->getPropertyCell("canvas").valid(),"Denied selection promoted source");
        };
        blocked(AccessOp::Share,b,"undo3",false);
        blocked(AccessOp::Write,&desk,"redo4",false);
        blocked(AccessOp::Read,b,"caption",true);
        blocked(AccessOp::Write,label,"displayName",true);
        click(940,220); verify(b);
        click(740,220); verify(a);
        click(950,399); verify(b);
        click(1140,610);
        return;
    }
    if (phase.rfind("catalog-",0)==0) {
        auto& wall=*Session::target("atelier-exhibit");
        auto& tide=*mgr.zones()[Session::index("TideStudio")];
        auto* a=tide.formation().findMemberByIdentifier("plate-A");
        auto* b=tide.formation().findMemberByIdentifier("plate-B");
        auto* paint=mgr.zones()[Session::index("PixelAtelier")]->formation().findMemberByIdentifier("atelier-original-A");
        require(a && b && paint,"Missing collection members");
        auto pinned=[&](Singular* source) {
            bool sea=source!=paint;
            require(wall.getPropertyCell("canvas").valid() &&
                    wall.getPropertyCell("canvas")==source->getPropertyCell(sea?"horizon":"canvas") &&
                    read(wall,"pinnedKey")==read(*source,sea?"plate":"paintingKey") &&
                    read(wall,"pin")==PropertyValue(std::string(sea?"live-TideStudio":"live")),"Wrong catalog pin");
        };
        if (phase=="catalog-first") {
            click(1098,82); click(176,80); click(772,582); click(1140,610);
            capture("collections"); click(1180,496); pinned(b); capture("frost");
            click(1098,82); click(1180,374); pinned(paint);
        } else if (phase=="catalog-second") {
            pinned(paint); click(1098,82);
            const auto previous=wall.getPropertyCell("canvas");
            const auto saved=fs::current_path()/"data/homes/SwatchHouse/home.ecform";
            const auto stamp=fs::last_write_time(saved);
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::BorrowWeak;
            deny.targetBearer=a;
            deny.pathPattern="horizon";
            deny.governingLaw=session.laws.find("atelier-pin-live-TideStudio");
            require(deny.governingLaw,"Missing collection Law");
            TransferPolicy::instance().addPolicyRule(deny);
            clickExpectFail(1180,496,"Binding change refused");
            require(fs::last_write_time(saved)==stamp && wall.getPropertyCell("canvas")==previous &&
                    read(wall,"lastOfferPage-TideStudio")==PropertyValue(10.) &&
                    read(wall,"lastOfferPage")==PropertyValue(1.),"Denied offer moved a cursor or checkpoint");
            click(1180,374); pinned(paint);
            TransferPolicy::instance().clearPolicyRules();
            click(1098,82); click(1180,496); pinned(a); capture("dusk");
            click(1180,440); click(788,476); click(820,554); pinned(a);
        } else {
            pinned(a);
            require(read(*a,"published")==PropertyValue(false),"Withdrawal lost");
            click(1098,82); click(1180,496); pinned(b);
            click(1098,82); click(1180,496); pinned(b);
            click(1098,82); click(1180,374); pinned(paint);
        }
        return;
    }
    if (phase.rfind("scope-",0)==0) {
        auto& wall=*Session::target("atelier-exhibit");
        auto* tide=mgr.zones()[Session::index("TideStudio")]->formation().findMemberByIdentifier("tide-window");
        auto* a=mgr.zones()[Session::index("PixelAtelier")]->formation().findMemberByIdentifier("atelier-original-A");
        require(tide && a,"Invited members missing");
        auto check=[&](bool sea) {
            auto cell=wall.getPropertyCell("canvas");
            require(cell.valid() && wall.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                    cell==(sea?tide->getPropertyCell("sea"):a->getPropertyCell("canvas")) &&
                    read(wall,"pin")==PropertyValue(std::string(sea?"zone-10-TideStudio-A":"A")),"Wrong local A");
        };
        if (phase=="scope-hang") {
            click(1098,82);
            const auto empty=wall.getPropertyCell("canvas");
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::BorrowWeak;
            deny.targetBearer=tide;
            deny.pathPattern="sea";
            deny.governingLaw=session.laws.find("atelier-pin-zone-10-TideStudio-A");
            require(deny.governingLaw,"Missing scoped Law");
            TransferPolicy::instance().addPolicyRule(deny);
            clickExpectFail(1180,206,"Binding change refused");
            require(wall.getPropertyCell("canvas")==empty,"Denied tide changed wall");
            click(98,150); check(false);
            TransferPolicy::instance().clearPolicyRules();
            click(1098,82); click(1180,206); check(true); capture("ebb");
        } else if (phase=="scope-unlist") {
            check(true); click(1180,440);
            require(mgr.active().getIdentifier()=="TideStudio","Missing workshop route");
            click(820,348); click(820,244); capture("studio");
            require(read(*tide,"available")==PropertyValue(false),"Unlisting failed");
            click(820,554); check(true); capture("flow");
        } else {
            check(true); capture("flow-again");
            click(1098,82); click(1180,206);
            require(read(wall,"wantsPainting")==PropertyValue(false),"Unlisted tide still selectable");
            click(98,150); check(false);
            click(1180,440); click(820,348); click(820,554); check(false);
            click(1098,82); click(1180,206); check(true);
        }
        return;
    }
    if (phase.rfind("providers-",0)==0) {
        auto& wall=*Session::target("atelier-exhibit");
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto* a=studio.formation().findMemberByIdentifier("atelier-original-A");
        auto painting=[&] {
            require(a && wall.getPropertyCell("canvas").valid() &&
                    wall.getPropertyCell("canvas")==a->getPropertyCell("canvas") &&
                    read(wall,"pin")==PropertyValue(std::string("live")),"Painting pin changed");
        };
        auto* notice=home.formation().findMemberByIdentifier("room-exhibit-notice");
        auto feedback=[&](bool visible) {
            if (!notice) return;
            require(read(*notice,"unconfirmed")==PropertyValue(visible) &&
                    read(*notice,"x2D")==PropertyValue(visible?704.f:-400.f),"Wrong exhibition feedback");
        };
        auto solid=[&](int which) {
            painting();
            auto* obj=works().at(which);
            require(read(open,"listed")==PropertyValue(true) &&
                    read(open,"original")==PropertyValue(obj->getIdentifier()) &&
                    read(open,"serial")==read(*obj,"gallery.serial"),"Wrong sculpture selected");
            for (const auto* key:{"field.expr","field.extent","rotation","color"}) {
                if (notice && std::string_view(key)=="rotation") {
                    const auto a=std::get<glm::mat4>(read(view,"transform"));
                    const auto b=std::get<glm::mat4>(read(*obj,"transform"));
                    for (int i=0;i<3;++i)
                        require(glm::length(glm::normalize(glm::vec3(a[i]))-glm::normalize(glm::vec3(b[i])))<1e-5f,
                                "Home changed a basis direction");
                    require(std::abs(a[3].x-1.55f)<1e-5f,"Lost Home placement");
                    if (which==1) {
                        const auto preset=OntoMath::affineEulerXYZDegrees(glm::vec3(15,25,0));
                        require(preset && preset->toGlmMat4(),"Missing box preset");
                        const auto expected=*preset->toGlmMat4();
                        for (int i=0;i<3;++i)
                            require(glm::length(glm::normalize(glm::vec3(b[i]))-glm::vec3(expected[i]))<1e-5f,
                                    "Box drifted away from the workshop preset");
                    }
                } else require(read(view,key)==read(*obj,key),std::string("Wrong sculpture ")+key);
            }
        };
        if (phase=="providers-create" || phase=="providers-refuse") {
            click(1098,82); click(176,80); click(772,582); click(1140,610);
            click(1180,374); painting();
            click(280,626); click(128,590); click(124,534);
            if (notice) click(128,246);
            click(128,590);
            require(works().size()==2,"Two new solids");
            click(426,308); click(1018,676); click(747,308); click(1018,676);
            for (auto* obj:works()) require(read(*obj,"listedAtHome")==PropertyValue(true),"Both listed");
            capture("solid-listings");
            click(1100,66); click(1180,626); solid(0); feedback(false);
            // Deny one member of the next candidate. Its key must not move
            // independently of the serial and leave Home pointing at a hybrid.
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::Write;
            deny.targetBearer=&open;
            deny.pathPattern="serial";
            deny.governingLaw=session.laws.find("room-solid-candidate-"+works()[1]->getIdentifier());
            require(deny.governingLaw,"Missing second solid candidate Law");
            TransferPolicy::instance().addPolicyRule(deny);
            click(1180,626); solid(0); feedback(true);
            TransferPolicy::instance().clearPolicyRules();
            if (phase=="providers-refuse") {
                require(session.laws.find("room-solid-rank-"+works()[1]->getIdentifier()),"Missing rank Law");
                for (const auto op:{AccessOp::Read,AccessOp::Write}) {
                    for (const auto* field:{"field.expr","field.extent","rotation","color","transform"}) {
                        if (!notice && std::string_view(field)=="transform") continue;
                        deny.op=op;
                        deny.targetBearer=op==AccessOp::Read ? works()[1] : &view;
                        deny.pathPattern=field;
                        TransferPolicy::instance().addPolicyRule(deny);
                        click(1180,626);
                        TransferPolicy::instance().clearPolicyRules();
                        solid(0); feedback(true);
                        require(read(open,"displayName")==PropertyValue("Open "+works()[0]->getIdentifier()),
                                "Denied projection published its label");
                    }
                }
                capture("projection-refused");
                return;
            }
            click(1180,626); solid(1);
            capture("two-providers");
        } else if (phase=="providers-retry") {
            solid(0); feedback(true);
            capture("projection-reopened");
            click(1180,626); solid(1); feedback(false);
            capture("two-providers");
        } else if (phase=="providers-reopen") {
            solid(1); feedback(false); click(730,626); click(1160,676);
            require(read(*works()[1],"listedAtHome")==PropertyValue(false),"Unlist selected solid");
            click(1100,66); solid(1); click(1180,626); solid(0);
            click(176,80); click(940,582); click(1140,610); solid(0);
        } else {
            solid(0);
            require(read(*a,"listedAtHome")==PropertyValue(false) &&
                    read(*works()[1],"listedAtHome")==PropertyValue(false),"Unlisting lost");
            click(730,626); click(1160,676); click(1100,66); click(1180,626); solid(0);
            click(980,626); click(1180,626); painting();
            require(read(open,"listed")==PropertyValue(false),"Empty rotation restored a solid");
        }
        return;
    }
    if (phase.rfind("list-",0)==0) {
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto& exhibit=*Session::target("atelier-exhibit");
        auto* tool=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(tool,"Missing easel");
        auto& desk=*tool;
        auto sheet=[&](int page) -> Singular& {
            for (auto& obj:studio.getOwnedObjects())
                if (obj && obj->hasDynamicProperty("isPainting") && read(*obj,"page")==PropertyValue(double(page)))
                    return *obj;
            throw std::runtime_error("Missing listed sheet");
        };
        auto hang=[&](int page) {
            std::cerr<<"Expected "<<page<<" got "<<std::get<double>(read(desk,"offerPage"))<<std::endl;
            require(read(desk,"offeredKey")==read(sheet(page),"paintingKey"),"Wrong next listing");
            click(1180,374);
            require(exhibit.getPropertyCell("canvas").valid() &&
                    exhibit.getPropertyCell("canvas")==sheet(page).getPropertyCell("canvas") &&
                    read(exhibit,"lastOfferPage")==PropertyValue(double(page)),"Wrong rotation pin");
        };
        auto up=[&](int page,bool listed) {
            require(read(sheet(page),"listedAtHome")==PropertyValue(listed),"Listing changed on another page");
        };
        if (phase=="list-create") {
            click(1098,82); click(176,80);
            for(int i=4;i<=6;i++) {
                click(945,457); click(210+(i-4)*28,142);
                up(i,false);
                if (i!=5) click(772,582);
            }
            click(950,400); click(772,582);
            up(2,true); up(4,true); up(5,false); up(6,true);
            click(1140,610);
            const auto saved=fs::current_path()/"data/homes/SwatchHouse/home.ecform";
            const auto stamp=fs::last_write_time(saved);
            const auto empty=exhibit.getPropertyCell("canvas");
            require(read(desk,"offeredKey")==read(sheet(2),"paintingKey"),"Expected page two candidate");
            // Another authoring action removes a candidate between discovery and click.
            lawSetValue(sheet(2),PropertyPath::parse("listedAtHome"),false);
            clickExpectFail(1180,374,"Binding change refused");
            require(fs::last_write_time(saved)==stamp && exhibit.getPropertyCell("canvas")==empty &&
                    read(exhibit,"lastOfferPage")==PropertyValue(0.) &&
                    read(exhibit,"wantsPainting")==PropertyValue(false),"Stale listing reached the wall");
            hang(4);
            click(176,80); click(772,582); up(2,true); click(1140,610);
        } else if (phase=="list-reopen") {
            up(2,true); up(4,true); up(5,false); up(6,true);
            click(1098,82); hang(6); click(1098,82); hang(2); click(1098,82); hang(4);
            click(176,80); click(950,220); click(950,220);
            require(read(desk,"page")==PropertyValue(4.),"Expected page four");
            click(940,582); up(4,false); up(2,true); up(6,true);
            require(read(*Session::target("atelier-wall-status"),"displayName")==
                    PropertyValue(std::string("Home follows this painting")),"Easel omitted active pin");
            capture("unlisted-editor"); click(1140,610);
        } else {
            up(4,false); up(2,true); up(6,true);
            // docs/Reflections on Earthcall's Progression/The_Small_Difference_That_Carries_the_World.md#act-vi--the-hand-finds-what-another-hand-has-made
            // Unlisting and ending this pin are distinct in this fixture. Paint
            // AFTER reopening or an inert copy could look like a live view.
            capture("before-stroke");
            click(176,80); click(294,142); click(1140,610); capture("after-stroke");
            auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(exhibit,"canvas"));
            auto c=field->astDefinition.evaluate({{"u",294./1280},{"v",142./720}});
            require(c && glm::length(std::get<glm::vec3>(*c)-glm::vec3(1,.84f,0))<.01f &&
                    exhibit.getPropertyCell("canvas")==sheet(4).getPropertyCell("canvas"),"Post-withdrawal stroke lost");
            click(1098,82); hang(6); click(1098,82); hang(2); click(1098,82); hang(6);
        }
        return;
    }
    if (phase.rfind("live-",0)==0) {
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto& exhibit=*Session::target("atelier-exhibit");
        auto& choice=*Session::target("room-live-offer");
        auto* tool=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(tool,"Missing live offer source");
        auto& desk=*tool;
        auto original=[&]() -> Singular& {
            for (auto& obj:studio.getOwnedObjects())
                if (obj && obj->hasDynamicProperty("isPainting") && read(*obj,"page")==PropertyValue(4.))
                    return *obj;
            throw std::runtime_error("Missing offered original");
        };
        auto listed=[&](bool shown) {
            require((std::get<float>(read(choice,"x2D"))>0)==shown,"Wrong live choice visibility");
        };
        auto pinned=[&] {
            require(read(exhibit,"pin")==PropertyValue(std::string("live")) &&
                    read(exhibit,"pinnedKey")==read(original(),"paintingKey") &&
                    exhibit.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                    exhibit.getPropertyCell("canvas").valid() &&
                    exhibit.getPropertyCell("canvas")==original().getPropertyCell("canvas") &&
                    exhibit.getPropertyCell("canvas")!=desk.getPropertyCell("canvas"),"Lost live pin");
        };
        if (phase=="live-create") {
            click(1098,82); listed(false);
            click(176,80); click(945,457); click(210,142); click(772,582);
            require(read(desk,"offeredKey")==read(original(),"paintingKey"),"Live offer failed");
            capture("live-editor");
            click(772,399); click(1140,610); listed(true); capture("live-choice");
            const auto empty=exhibit.getPropertyCell("canvas");
            const auto path=fs::current_path()/"data/homes/SwatchHouse/home.ecform";
            const auto stamp=fs::last_write_time(path);
            auto* other=studio.formation().findMemberByIdentifier("atelier-original-B");
            require(other,"Missing duplicate fixture");
            const auto key=PropertyPath::parse("paintingKey");
            const auto saved=read(*other,"paintingKey");
            lawSetValue(*other,key,read(original(),"paintingKey"));
            clickExpectFail(1180,374,"Missing or ambiguous receipt source");
            lawSetValue(*other,key,saved);
            require(exhibit.getPropertyCell("canvas")==empty,"Ambiguous offer wrote to Home");
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::BorrowWeak;
            deny.targetBearer=&original();
            deny.pathPattern="canvas";
            deny.governingLaw=session.laws.find("atelier-pin-live");
            require(deny.governingLaw,"No live binding Law");
            TransferPolicy::instance().addPolicyRule(deny);
            clickExpectFail(1180,374,"Binding change refused");
            TransferPolicy::instance().clearPolicyRules();
            require(fs::last_write_time(path)==stamp && read(exhibit,"pinnedKey")==PropertyValue(std::string{}) &&
                    exhibit.getPropertyCell("canvas")==empty && read(exhibit,"wantsPainting")==PropertyValue(false),
                    "Refused live borrow changed the wall");
            listed(true); click(1180,374); pinned(); listed(false); capture("live-hung");
        } else if (phase=="live-reopen") {
            pinned();
            require(read(desk,"offeredKey")==read(original(),"paintingKey"),"Offer lost after restart");
            click(176,80); click(940,582); click(1140,610); pinned();
            require(read(desk,"offeredKey")==PropertyValue(std::string{}),"Offer still listed");
        } else {
            pinned(); capture("live-retained");
            require(read(desk,"offeredKey")==PropertyValue(std::string{}),"Withdrawal lost on reopen");
            click(1098,82); listed(false); click(1180,374);
            require(read(exhibit,"wantsPainting")==PropertyValue(false),"Hidden offer still hangs");
            click(176,80); click(772,582); click(1140,610); listed(true);
            click(1180,374);
            require(exhibit.getPropertyCell("canvas")==desk.getPropertyCell("canvas") &&
                    read(exhibit,"pinnedKey")==read(desk,"activeWork"),"Replacement offer failed");
        }
        return;
    }
    if (phase=="offer-hang" || phase=="offer-reopen") {
        auto& exhibit=*Session::target("atelier-exhibit");
        auto& provider=*mgr.zones()[Session::index("DawnStudy")];
        auto* source=provider.formation().findMemberByIdentifier("first-light");
        require(source!=nullptr,"Missing invited source");
        if (phase=="offer-hang") {
            click(1098,82);
            capture("offers");
            const auto saved=fs::current_path()/"data/homes/SwatchHouse/home.ecform";
            const auto stamp=fs::last_write_time(saved);
            const auto empty=exhibit.getPropertyCell("canvas");
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::BorrowWeak;
            deny.targetBearer=source;
            deny.pathPattern="light";
            deny.governingLaw=session.laws.find("atelier-pin-dawn");
            require(deny.governingLaw,"Missing generated offer Law");
            TransferPolicy::instance().addPolicyRule(deny);
            clickExpectFail(1180,150,"Binding change refused");
            TransferPolicy::instance().clearPolicyRules();
            require(fs::last_write_time(saved)==stamp && exhibit.getPropertyCell("canvas")==empty &&
                    read(exhibit,"wantsPainting")==PropertyValue(false) &&
                    read(exhibit,"pin")==PropertyValue(std::string("edit")),"Refused offer leaked state");
            click(1180,150);
        }
        require(read(exhibit,"pin")==PropertyValue(std::string("dawn")) &&
                exhibit.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                exhibit.getPropertyCell("canvas").valid() &&
                exhibit.getPropertyCell("canvas")==source->getPropertyCell("light"),"Wrong offered field");
        capture(phase=="offer-hang" ? "dawn" : "dawn-again");
        if (phase=="offer-reopen") {
            click(1098,82);
            click(98,150);
            require(read(exhibit,"pin")==PropertyValue(std::string("A")) &&
                    exhibit.getPropertyCell("canvas")!=source->getPropertyCell("light"),"Offer did not release");
        }
        return;
    }
    if (phase.rfind("pin-",0)==0) {
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto& exhibit=*Session::target("atelier-exhibit");
        auto* tool=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(tool!=nullptr,"Missing easel");
        auto& desk=*tool;
        auto pinned=[&](int n,int editing) {
            require(read(desk,"page")==PropertyValue(double(editing)),"Unexpected editing page");
            int hits=0;
            for (auto& o:studio.getOwnedObjects()) {
                if (!o || !o->hasDynamicProperty("isPainting") || read(*o,"isPainting")!=PropertyValue(true)
                    || read(*o,"page")!=PropertyValue(double(n))) continue;
                ++hits;
                require(read(exhibit,"pin")==PropertyValue(std::string("current")) &&
                        read(exhibit,"pinnedKey")==read(*o,"paintingKey"),"Wrong durable pin");
                require(exhibit.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                        exhibit.getPropertyCell("canvas").valid() &&
                        exhibit.getPropertyCell("canvas")==o->getPropertyCell("canvas"),"Detached pin");
                if(n!=editing) require(exhibit.getPropertyCell("canvas")!=desk.getPropertyCell("canvas"),
                                       "Pin followed editor");
            }
            require(hits==1,"Missing or duplicate page");
        };
        if (phase=="pin-create") {
            click(176,80); click(945,457); click(210,142); click(1140,610);
            click(1098,82); capture("pin-choices"); click(98,316); pinned(4,4);
            click(176,80); click(945,457); click(238,142); click(1140,610);
            pinned(4,5); capture("four");
        } else if (phase=="pin-reopen") {
            pinned(4,5); capture("four-again");
            click(1098,82); click(98,316); pinned(5,5);
            click(176,80); click(772,399); click(1140,610); pinned(5,1);
        } else {
            pinned(5,1); click(1098,82); click(1098,82);
            require(exhibit.getPropertyCell("canvas")==desk.getPropertyCell("canvas"),"Return to follow");
        }
        return;
    }
    // December 22 continuity snapshot only. Next after 6 is 7, then 2.
    if (phase.rfind("checked-",0)==0) {
        auto& scratch=*Session::target("room-next-solid");
        auto& notice=*Session::target("room-exhibit-notice");
        auto member=[&](const std::string& id) {
            auto* obj=garden.formation().findMemberByIdentifier(id);
            require(obj,"Missing fixture "+id);
            return obj;
        };
        auto* next=member("object-11");
        auto* other=member("object-6");
        auto selected=[&](int serial,bool refused) {
            const auto id="object-"+std::to_string(serial+4);
            require(read(open,"original")==PropertyValue(id) &&
                    read(open,"serial")==PropertyValue(double(serial)) &&
                    read(open,"listed")==PropertyValue(true) &&
                    read(open,"displayName")==PropertyValue("Open "+id),"Incorrect checked selection");
            require(read(notice,"unconfirmed")==PropertyValue(refused),"Incorrect checked feedback");
        };
        if (phase=="checked-mixed") {
            selected(6,false);
            require(garden.setDynamicProperty("fixtureBackup",true),"No backup");
            int attempts=0;
            bool fired=false;
            PolicyRule deny;
            deny.targetBearer=&garden;
            deny.op=AccessOp::Read;
            deny.pathPattern="fixtureBackup";
            deny.governingLaw=session.laws.find("room-solid-search");
            deny.allow=false;
            deny.filter=[&](const AccessContext&) { ++attempts; return true; };
            PolicyRule change;
            change.targetBearer=&view;
            change.op=AccessOp::Write;
            change.pathPattern="color";
            change.governingLaw=deny.governingLaw;
            change.filter=[&](const AccessContext&) {
                if (!fired && read(scratch,"best")==PropertyValue(7.)) {
                    fired=true;
                    require(garden.setDynamicProperty("fixtureFirst",false),"No late change");
                }
                return false;
            };
            auto& policy=TransferPolicy::instance();
            policy.addPolicyRule(deny);
            policy.addPolicyRule(change);
            require(garden.setDynamicProperty("fixtureFirst",true),"No first option");
            click(1180,626);
            require(fired && attempts==0,"Speculative backup read or missed callback");
            selected(6,true);
            click(1180,626);
            require(attempts>0,"Backup denial was not exercised");
            selected(6,true);
            auto permit=std::make_shared<Relation>("fixture-allowed",view,garden,true,1.0f);
            require(home.formation().addRelation(permit),"No independent route");
            require(garden.setDynamicProperty("fixtureFirst",true),"No restored option");
            fired=false;
            attempts=0;
            click(1180,626);
            policy.clearPolicyRules();
            require(fired && attempts==0,"Backup read despite successful first option");
            selected(7,false);
            return;
        }
        if (phase=="checked-alternatives") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            auto block=std::make_shared<Relation>("fixture-suspended",view,garden,true,1.0f);
            auto permit=std::make_shared<Relation>("fixture-allowed",view,garden,true,1.0f);
            for (int trial=0;trial<2;++trial) {
                bool fired=false;
                PolicyRule hook;
                hook.op=AccessOp::Write;
                hook.targetBearer=&view;
                hook.pathPattern="color";
                hook.governingLaw=session.laws.find("room-solid-search");
                hook.filter=[&](const AccessContext&) {
                    if (!fired && read(scratch,"best")==PropertyValue(7.)) {
                        fired=true;
                        if (!trial) {
                            require(home.formation().addRelation(block),"Missing late blocker");
                            require(home.formation().addRelation(permit),"Missing late alternative");
                        } else block->type="fixture-suspended";
                    }
                    return false;
                };
                TransferPolicy::instance().addPolicyRule(hook);
                click(1180,626);
                TransferPolicy::instance().clearPolicyRules();
                require(fired,"Alternative callback never ran");
                if (!trial) {
                    selected(6,true); // permit arrived too late
                    require(read(view,"field.expr")==before,"Late alternative changed geometry");
                    block->type="fixture-inactive";
                } else selected(7,false); // same permit held throughout
            }
            return;
        }
        if (phase=="checked-absence") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            auto blocker=std::make_shared<Relation>("fixture-suspended",view,garden,true,1.0f);
            bool fired=false;
            PolicyRule hook;
            hook.op=AccessOp::Write;
            hook.targetBearer=&view;
            hook.pathPattern="color";
            hook.governingLaw=session.laws.find("room-solid-search");
            hook.filter=[&](const AccessContext&) {
                if (!fired && read(scratch,"best")==PropertyValue(7.)) {
                    fired=true;
                    require(home.formation().addRelation(blocker),"Could not stage late Relation");
                }
                return false;
            };
            TransferPolicy::instance().addPolicyRule(hook);
            click(1180,626);
            TransferPolicy::instance().clearPolicyRules();
            require(fired,"Absent-edge callback never ran");
            selected(6,true);
            require(read(view,"field.expr")==before,"Late blocker changed exhibit");
            click(1180,626);
            selected(6,true); // already present at the initial evaluation
            blocker->type="fixture-inactive";
            click(1180,626);
            selected(7,false);
            return;
        }
        if (phase=="checked-relation") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto edges=home.formation().relations().getRelationsOfType("displays-from");
            require(edges.size()==1,"Expected one display Relation");
            auto& edge=*edges.front();
            require(edge.directed && edge.aId()=="room-form" && edge.bId()=="ShapeGarden",
                    "Unexpected display endpoints");
            const auto original=edge.type;
            for (int trial=0;trial<2;++trial) {
                bool fired=false;
                PolicyRule hook;
                hook.op=AccessOp::Write;
                hook.targetBearer=&view;
                hook.pathPattern="color";
                hook.governingLaw=session.laws.find("room-solid-search");
                hook.filter=[&](const AccessContext&) {
                    if (!fired && read(scratch,"best")==PropertyValue(7.)) {
                        fired=true;
                        if (trial==0) edge.type="fixture-inactive";
                        else edge.directed=false; // still matches the same positive condition
                    }
                    return false;
                };
                TransferPolicy::instance().addPolicyRule(hook);
                click(1180,626);
                TransferPolicy::instance().clearPolicyRules();
                edge.type=original;
                edge.directed=true;
                require(fired,"Missing display Relation callback");
                selected(6,true);
                require(read(view,"field.expr")==before,"Changed Relation published geometry");
            }
            click(1180,626);
            selected(7,false);
            return;
        }
        if (phase=="checked-cell") {
            using Mode=CellOwnershipMode;
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto key=Earthcall::StringInterner::intern("listedAtHome");
            auto& table=PropertyCellTable::instance();
            auto first=table.allocateCell(true,Mode::Shared,next,key);
            require(next->bindPropertyCell(key,first,Mode::Shared),"Missing shared listing");
            const auto* witness=session.laws.find("room-solid-recheck-object-5");
            require(witness,"No recheck witness");
            Object keeper("binding-fixture");
            for (int trial=0;trial<3;++trial) {
                bool changed=false;
                auto token=session.bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& e) {
                    if (changed || e.law!=witness || e.result!=Law::ApplicationResult::Applied) return;
                    changed=true;
                    if (!trial) {
                        require(next->unbindPropertyCell(key),"Cannot release original");
                        auto replacement=table.allocateCell(true,Mode::Shared,next,key);
                        require(first.slot==replacement.slot && first.generation!=replacement.generation &&
                                next->bindPropertyCell(key,replacement,Mode::Shared),"Slot reuse fixture failed");
                    } else if (trial==2) {
                        const auto cell=next->getPropertyCell(key);
                        const auto revision=table.getCell(cell)->revision;
                        require(keeper.bindPropertyCell(key,cell,Mode::Shared) &&
                                next->unbindPropertyCell(key) &&
                                next->bindPropertyCell(key,cell,Mode::Shared) &&
                                keeper.unbindPropertyCell(key) &&
                                next->getPropertyCell(key)==cell && table.getCell(cell)->revision==revision,
                                "Could not restore the identical live binding");
                    } else {
                        next->setDynamicProperty(key,false);
                        next->setDynamicProperty(key,true);
                    }
                });
                click(1180,626);
                session.bus.unsubscribe(token);
                require(changed && read(*next,"listedAtHome")==PropertyValue(true),"Expected equal listing");
                selected(6,true);
                require(read(view,"field.expr")==before,"Stale cell published geometry");
            }
            click(1180,626);
            selected(7,false);
            return;
        }
        if (phase=="checked-snapshot" || phase=="checked-continuous") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto* witness=session.laws.find("room-solid-recheck-object-5");
            require(witness,"Missing roster witness");
            bool changed=false;
            auto token=session.bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& e) {
                if (changed || e.law!=witness || e.result!=Law::ApplicationResult::Applied) return;
                changed=true;
                const auto original=garden.getOwnedObjects();
                auto reduced=original;
                auto it=std::find_if(reduced.begin(),reduced.end(),[&](const auto& obj){
                    return obj.get()==next;
                });
                require(it!=reduced.end(),"Missing roster participant");
                reduced.erase(it);
                const auto revision=garden.objectRosterRevision();
                garden.replaceObjectProjection(std::move(reduced));
                garden.replaceObjectProjection(original);
                require(garden.getOwnedObjects()==original && garden.objectRosterRevision()!=revision,
                        "Roster round trip was invisible");
            });
            click(1180,626);
            session.bus.unsubscribe(token);
            require(changed,"Missed temporary roster departure");
            if (phase=="checked-continuous") {
                selected(6,true);
                require(read(view,"field.expr")==before,"Published after interrupted membership");
                click(1180,626);
            }
            selected(7,false);
            return;
        }
        if (phase=="checked-named-roster" || phase=="checked-named-formation") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto* witness=session.laws.find("room-solid-recheck-object-5");
            require(witness,"Missing participant witness");
            const bool formation=phase=="checked-named-formation";
            auto interrupt=[&](Singular* participant,bool direct) {
                if (direct) {
                    auto& f=garden.formation();
                    require(f.releaseMember(participant),"No direct member");
                    f.addMember(participant);
                    require(f.hasMember(participant),"Missing restored member");
                } else {
                    const auto original=garden.getOwnedObjects();
                    auto reduced=original;
                    auto it=std::find_if(reduced.begin(),reduced.end(),[&](const auto& obj){
                        return obj.get()==participant;
                    });
                    require(it!=reduced.end(),"No roster member");
                    reduced.erase(it);
                    garden.replaceObjectProjection(std::move(reduced));
                    garden.replaceObjectProjection(original);
                }
            };
            for (bool named:{true,false}) {
                bool fired=false;
                auto token=session.bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& e) {
                    if (fired || e.law!=witness || e.result!=Law::ApplicationResult::Applied) return;
                    fired=true;
                    interrupt(named ? next : other,formation);
                    if (!named) interrupt(next,!formation);
                });
                click(1180,626);
                session.bus.unsubscribe(token);
                require(fired,"Missed participant interruption");
                selected(named ? 6 : 7,named);
                if (named) require(read(view,"field.expr")==before,"Changed field on refusal");
            }
            return;
        }
        if (phase.rfind("checked-role-save-",0)==0) {
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto& data=session.recipe.at("membershipFixture");
            auto resolve=[&](const std::string& id)->Singular* {
                if (id==garden.getIdentifier()) return &garden;
                return garden.formation().findMemberByIdentifier(id);
            };
            auto edge=std::make_shared<Relation>(Relation::fromJson(data.at("edge"),resolve));
            auto group=Formation::fromJson(data.at("group"),resolve);
            require(group && group->setIdentifier(data.at("group").at("identifier")) &&
                    group->hasMember(next) && group->hasMember(other) &&
                    home.retainSingular(group) && garden.formation().addRelation(edge),
                    "Cannot retain independent membership fixture");
            if (phase=="checked-role-save-precommit") {
                interruptTarget=SaveSystem::rootPath()/".zone-group-v1";
                interruptAfterRename=false;
            } else if (phase=="checked-role-save-object-11") {
                interruptTarget=SaveSystem::zoneIdentityPath("ShapeGarden");
                interruptAfterRename=true;
            }
            require(mgr.persistZoneGroup({Session::index("ShapeGarden"),Session::index("SwatchHouse")}),
                    "Cannot save both role identities");
            return;
        }
        if (phase.rfind("checked-role-",0)==0) {
            require(!session.recipe.contains("membershipFixture"),"Fixture replay after restart");
            selected(6,false);
            const auto before=read(view,"field.expr");
            const auto edges=garden.formation().relations().getRelationsOfType("featured-work");
            require(edges.size()==1 && edges.front()->a()==&garden && edges.front()->directed,
                    "Missing or duplicated restored role");
            auto edge=edges.front();
            const auto displays=home.formation().relations().getRelationsOfType("displays-from");
            require(displays.size()==1 && displays.front()->a()==&view &&
                    displays.front()->b()==&garden,"Broken cross-Zone display endpoints");
            std::shared_ptr<Formation> group;
            for (const auto& item:home.storedSingulars()) if (item->getIdentifier()=="exhibited")
                group=std::dynamic_pointer_cast<Formation>(item);
            require(group && group->getMembers().size()==2 && group->hasMember(next) &&
                    group->hasMember(other),"Restored group lost original works");
            for (auto* work:{next,other})
                require(std::count_if(garden.objects().begin(),garden.objects().end(),
                        [&](const auto& o){return o.get()==work;})==1,"Not the workshop original");
            auto* chosen=phase=="checked-role-object-11" ? next : other;
            auto* alternate=chosen==next ? other : next;
            require(edge->b()==chosen,"Wrong decoded work");
            const auto* witness=session.laws.find("room-solid-recheck-object-5");
            require(witness,"Missing role recheck");
            for (int trial=0;trial<3;++trial) {
                bool fired=false;
                auto token=session.bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& e) {
                    if (fired || e.law!=witness || e.result!=Law::ApplicationResult::Applied) return;
                    fired=true;
                    if (trial==1) edge->bind(&garden,alternate);
                    else {
                        auto* departed=trial==0 ? chosen : alternate;
                        require(group->releaseMember(departed),"No direct membership");
                        group->addMember(departed);
                    }
                });
                click(1180,626);
                session.bus.unsubscribe(token);
                require(fired,"Missed role interruption");
                if (trial==1) edge->bind(&garden,chosen);
                selected(trial==2 ? 7 : 6,trial!=2);
                if (trial!=2) require(read(view,"field.expr")==before,"Published on stale role");
            }
            return;
        }
        if (phase=="checked-change" || phase=="checked-late") {
            const bool recheck=session.recipe.contains("recheckedSearch");
            selected(6,false);
            const auto before=read(view,"field.expr");
            auto list=[&](bool on) {
                require(PropertyPath::parse("listedAtHome").setValue(*next,PropertyValue(on))==
                        PropertyPath::PathResult::Ok,"Could not change disposable listing");
            };
            auto during=[&](const std::string& lawId,bool on) {
                auto* witness=session.laws.find(lawId);
                require(witness!=nullptr,"Missing change witness");
                bool changed=false;
                const auto token=session.bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& e) {
                    if (changed || e.law!=witness || e.result!=Law::ApplicationResult::Applied) return;
                    changed=true;
                    list(on);
                });
                click(1180,626);
                session.bus.unsubscribe(token);
                require(changed,"Change did not occur during search");
            };
            if (phase=="checked-late") {
                list(false);
                during("room-solid-recheck-object-11",true);
                require(read(scratch,"rechecked")==PropertyValue(10.),"Late change was not staged");
                if (!session.recipe.contains("atomicSearch")) {
                    selected(2,false); // v22 counterexample
                    return;
                }
                auto unchanged=[&] {
                    selected(6,true);
                    require(read(view,"field.expr")==before,"Stale geometry published");
                };
                unchanged();
                // Change evidence inside a destination policy callback,
                // AFTER the candidate's own condition has passed.
                list(false);
                bool fired=false;
                PolicyRule hook;
                hook.op=AccessOp::Write;
                hook.targetBearer=&view;
                hook.pathPattern="color";
                hook.governingLaw=session.laws.find("room-solid-search");
                hook.filter=[&](const AccessContext&) {
                    if (!fired && read(scratch,"best")==PropertyValue(2.)) {
                        fired=true;
                        list(true);
                    }
                    return false;
                };
                TransferPolicy::instance().addPolicyRule(hook);
                click(1180,626);
                TransferPolicy::instance().clearPolicyRules();
                require(fired,"Preparation callback did not fire");
                unchanged();
                click(1180,626);
                selected(7,false);
                return;
            }
            // A withdrawn winner already fails the acquisition condition.
            during("room-solid-account-object-5",false);
            selected(6,true);
            // Now 7 starts unlisted. Restore it immediately after it was
            // counted as excluded. The provisional wrap to 2 is obsolete.
            during("room-solid-account-object-11",true);
            require(read(scratch,"best")==PropertyValue(2.) &&
                    read(scratch,"accounted")==PropertyValue(10.),"Wrong provisional rotation");
            selected(recheck?6:2,recheck);
            if (recheck) {
                require(read(scratch,"rechecked")==PropertyValue(9.) &&
                        read(view,"field.expr")==before,"Stale evidence changed exhibit");
                click(1180,626);
                selected(7,false);
                require(read(scratch,"rechecked")==PropertyValue(10.),"Incomplete retry");
            }
            return;
        }
        // Disposable counterexample. A second Law with its own identity
        // offers the same evidence for object-5 while object-6 goes missing.
        if (phase=="checked-duplicate" || phase=="checked-control") {
            selected(6,false);
            const auto original=session.laws.find("room-solid-account-object-5");
            require(original!=nullptr,"Missing accounting witness");
            auto data=original->toJson();
            const std::string id="duplicate-account-fixture";
            data["id"]=id;
            auto extra=Law::fromJson(data);
            require(extra && extra->getIdentifier()==id,"Could not clone accounting Law");
            extra->addAuthor(*session.app.getPerson());
            extra->addTarget(*Session::target("SwatchHouse"));
            session.laws.add(extra);
            const std::string event="solid-ranking-finished";
            session.laws.bindTrigger(id,event);
            const std::string missing="room-solid-account-object-6";
            session.laws.unbindTrigger(missing,event);
            click(1180,626);
            const bool control=phase=="checked-control";
            selected(control?7:6,!control);
            require(read(scratch,"accounted")==PropertyValue(control?10.:9.),"Unexpected participation total");
            session.laws.bindTrigger(missing,event);
            if (!control) {
                click(1180,626);
                selected(7,false);
                require(read(scratch,"accounted")==PropertyValue(10.),"Extra contribution survived");
            }
            session.laws.remove(id);
        } else if (phase=="checked-refuse") {
            selected(6,false);
            const auto before=read(view,"field.expr");
            auto reject=[&](Singular* target,const char* key,AccessOp op=AccessOp::Read) {
                PolicyRule deny;
                deny.op=op;
                deny.allow=false;
                deny.targetBearer=target;
                deny.pathPattern=key;
                deny.governingLaw=session.laws.find("room-solid-search");
                require(deny.governingLaw,"Missing search");
                std::cerr<<"Refuse "<<target->getIdentifier()<<" "<<key<<std::endl;
                TransferPolicy::instance().addPolicyRule(deny);
                click(1180,626);
                TransferPolicy::instance().clearPolicyRules();
                selected(6,true);
                require(read(view,"field.expr")==before,"Incomplete search replaced geometry");
            };
            for (const auto* key:{"listedAtHome","offerOrder","offerKey","gallery.serial","gallery.edition"})
                reject(next,key);
            reject(other,"offerOrder");
            reject(member("object-5"),"listedAtHome");
            reject(&garden,"forge.count");
            for (const auto* key:{"best","origin","accounted"})
                reject(&scratch,key,AccessOp::Write);
            if (session.recipe.contains("distinctSearch")) {
                reject(&scratch,"counted-object-5");
                reject(&scratch,"counted-object-5",AccessOp::Write);
            }
            if (session.recipe.contains("recheckedSearch")) {
                reject(&scratch,"rechecked");
                reject(&scratch,"rechecked",AccessOp::Write);
                reject(&scratch,"spent");
            }
            // Tie the first two eligible ranks. Neither may win by iteration order.
            auto change=[&](double n) {
                for (const auto* key:{"offerOrder","gallery.serial"})
                    require(PropertyPath::parse(key).setValue(*other,PropertyValue(n))==
                            PropertyPath::PathResult::Ok,"Could not stage tied fixture");
            };
            change(7.);
            click(1180,626); selected(6,true);
            change(2.);
            capture("incomplete");
        } else if (phase=="checked-retry") {
            selected(6,true); capture("incomplete-again");
            click(1180,626); selected(7,false); capture("accepted");
            click(1180,626); selected(2,false); capture("wrapped");
        } else {
            selected(2,false); capture("wrapped-again");
        }
        return;
    }
    // Recorded v17 continuity fixture. Exercise only a disposable copy.
    if (phase.rfind("continuity-",0)==0) {
        require(works().size()==10 && read(open,"original")==PropertyValue(std::string("object-10")) &&
                read(open,"listed")==PropertyValue(true),"Lost sculpture collection or selection");
        auto& wall=*Session::target("atelier-exhibit");
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto* pinned=studio.formation().findMemberByIdentifier("atelier-original-C");
        require(pinned && wall.getPropertyCell("canvas").valid() &&
                wall.getPropertyCell("canvas")==pinned->getPropertyCell("canvas"),"Lost pinned C");
        capture(phase+"-home");
    }
    if (phase.rfind("book-",0)==0 || phase.rfind("continuity-",0)==0) {
        click(176,80);
        auto& easel=*Session::target("atelier-artwork");
        auto page=[&](int n) {
            require(read(easel,"page")==PropertyValue(double(n)),"Expected page "+std::to_string(n));
            Singular* selected=nullptr;
            for(auto& o:mgr.active().getOwnedObjects()) {
                if (!o || !o->hasDynamicProperty("isPainting") || read(*o,"isPainting")!=PropertyValue(true)) continue;
                if (read(*o,"page")!=PropertyValue(double(n))) continue;
                require(!selected,"Duplicate page");
                selected=o.get();
            }
            require(selected && read(*selected,"paintingKey")==read(easel,"activeWork") &&
                    read(easel,"activeWork")!=PropertyValue(std::string{}),"Expected original "+std::to_string(n));
            for(auto key:{"canvas","undo","redo","undo4","redo4","revision"})
                require(selected->getPropertyCell(key).valid() &&
                        selected->getPropertyCell(key)==easel.getPropertyCell(key),std::string("Detached ")+key);
            std::cerr<<"Selected "<<n<<" "<<selected->getIdentifier()<<std::endl;
        };
        auto painted=[&](int column) {
            auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(easel,"canvas"));
            for(int i=0;i<5;i++) {
                auto c=field->astDefinition.evaluate({{"u",(210.+28*i)/1280.},{"v",142./720}});
                require(c && glm::length(std::get<glm::vec3>(*c)-(column==i ? glm::vec3(1,.84f,0):glm::vec3(1)))<.01f,
                        "Wrong paint at "+std::to_string(i));
            }
        };
        auto create=[&](int n) {
            const auto count=mgr.active().getOwnedObjects().size();
            click(945,457);
            require(mgr.active().getOwnedObjects().size()==count+1,"Create one original");
            page(n);
            painted(-1);
            require(read(easel,"canUndo")==PropertyValue(false),"Independent history");
            click(210+28*(n-4),142);
            painted(n-4);
        };
        if (phase=="continuity-first") {
            page(5);
            require(read(easel,"canUndo")==PropertyValue(true),"Missing inherited undo");
            capture("inherited");
            click(1140,144); page(5); capture("undone");
            click(1140,238); page(5); capture("redone");
            click(740,220); page(4);
            click(940,220); page(5);
            click(945,457); page(6);
            click(1140,610);
            return;
        } else if (phase=="continuity-return") {
            page(6);
            click(740,220); page(5); capture("inherited-again");
            click(1140,610);
            return;
        } else if (phase=="book-create") {
            page(1);
            click(740,220); page(1);
            click(945,457,true); page(1);
            for(int n=4;n<=6;++n) create(n);
            click(940,220); page(6);
            click(740,220); page(5); painted(1);
            capture("new-original");
        } else if (phase=="book-reopen") {
            page(5); painted(1);
            click(1140,144); painted(-1);
            click(1140,238); painted(1);
            click(740,220); page(4); painted(0);
            click(740,220); page(3);
            click(940,220); page(4); painted(0);
            create(7);
        } else {
            page(7); painted(3);
            click(772,399); page(1);
            for (int n=2;n<=7;++n) {
                click(940,220); page(n);
                if (n>=4) painted(n-4);
            }
        }
        click(1140,610);
        require(Session::target("atelier-exhibit")->getPropertyCell("canvas")==easel.getPropertyCell("canvas"),
                "Home follows created original");
        return;
    }
    if (phase=="portfolio") {
        // Run only on a disposable copy of a populated Gallery.
        capture("portfolio-A");
        click(100,380);
        click(1098,82);
        click(97,206);
        capture("portfolio-B");
        click(176,80);
        capture("portfolio-editor");
        click(772,458);
        capture("portfolio-C");
        return;
    }
    if (phase.rfind("gallery-",0)==0) {
        auto& atelier=*mgr.zones()[Session::index("PixelAtelier")];
        auto& view=*Session::target("atelier-exhibit");
        auto pinned=[&](const std::string& letter) {
            auto* original=atelier.formation().findMemberByIdentifier("atelier-original-"+letter);
            require(original && view.getPropertyCell("canvas").valid() &&
                    view.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                    view.getPropertyCell("canvas")==original->getPropertyCell("canvas"),"Pin "+letter);
        };
        auto ink=[&]() {
            auto& frame=*Session::target("room-ink-frame");
            require(std::get<float>(read(frame,"x2D"))>0,"Ink frame visible");
            capture(phase+"-ink");
            int w=0,h=0,c=0;
            std::unique_ptr<stbi_uc,decltype(&stbi_image_free)> image(
                stbi_load((phase+"-ink.png").c_str(),&w,&h,&c,4),stbi_image_free);
            require(image && w>=640 && h>=360,"Read ink frame");
            bool stroke=false, paper=false;
            for (int y=430*h/720;y<560*h/720;++y)
                for (int x=30*w/1280;x<160*w/1280;++x) {
                    const auto* rgb=image.get()+4*(y*w+x);
                    stroke |= rgb[0]>200 && rgb[1]<160 && rgb[2]<160;
                    paper |= rgb[0]>240 && rgb[1]>240 && rgb[2]>240;
                }
            require(stroke && paper,"Shared Ink stroke and paper survive rendering");
        };
        if (phase=="gallery-create") {
            click(510,626);
            click(410,350);
            click(76,672);
            click(100,380);
            ink();
            click(1098,82);
            capture("choices");
            click(97,150);
            pinned("A");
            click(176,80);
            click(950,399);
            for (int x=0;x<4;++x) click(210+28*x,142);
            click(1140,610);
            pinned("A");
        } else if (phase=="gallery-undo") {
            pinned("A");
            ink();
            click(176,80);
            auto& easel=*Session::target("atelier-artwork");
            require(read(easel,"activeWork")==PropertyValue(std::string("B")),"Editing B independently");
            auto verify=[&](int n) {
                auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(easel,"canvas"));
                for (int x=0;x<4;++x) {
                    auto color=field->astDefinition.evaluate({{"u",(210.+28*x)/1280.},{"v",142./720}});
                    require(color && glm::length(std::get<glm::vec3>(*color)-
                            (x<n ? glm::vec3(1,.84f,0) : glm::vec3(1)))<.01f, "History depth "+std::to_string(n));
                }
            };
            verify(4);
            for(int n=3;n>=0;--n) {click(1140,144); verify(n);}
            for(int n=1;n<=4;++n) {click(1140,238); verify(n);}
            click(1140,144);
            click(350,142);
            require(read(easel,"canRedo")==PropertyValue(false),"Stroke clears redo");
            click(772,458);
            require(read(easel,"activeWork")==PropertyValue(std::string("C")) &&
                    read(easel,"canUndo")==PropertyValue(false),"Fresh C");
            click(406,338);
            click(1140,610);
            pinned("A");
            click(1098,82);
            click(97,262);
            pinned("C");
        } else {
            pinned("C");
            ink();
            click(1098,82);
            click(97,206);
            pinned("B");
            click(100,380);
            require(std::get<float>(read(*Session::target("room-ink-frame"),"x2D"))<0,"Ink hidden");
        }
        return;
    }
    if (phase=="pair-sanctum") {
        auto* screen=Singularity::Screen::ScreenChannel::find(session.laws);
        require(screen && read(*screen,"output.colorPath")==PropertyValue(std::string("@SwatchHouse.atelier-exhibit.canvas")), "Home has picture");
        const auto sanctum=mgr.findZoneIndex("Sanctum of Beginnings");
        auto leave=[&]() {
            require(mgr.switchTo(sanctum),"Enter Sanctum");
            session.settle();
            require(!screen->hasDynamicProperty("output.colorPath") &&
                    !screen->hasDynamicProperty("output.opacityPath"),"Picture remained in Sanctum");
        };
        leave();
        capture("sanctum-from-home");
        require(mgr.switchTo(Session::index("PixelAtelier")),"Enter Atelier directly");
        session.settle();
        require(read(*screen,"output.colorPath")==PropertyValue(std::string("@PixelAtelier.atelier-artwork.canvas")),
                "Atelier shows the easel");
        leave();
        require(mgr.switchTo(Session::index("SwatchHouse")),"Revisit Home");
        session.settle();
        // Another presenter has replaced only the mask. The outgoing
        // presenter no longer owns the exact pair and must leave it alone.
        const std::string mask="@PixelAtelier.atelier-artwork.frame";
        screen->setDynamicProperty("output.opacityPath",PropertyValue(mask));
        require(mgr.switchTo(sanctum),"Enter Sanctum with another mask");
        session.settle();
        require(read(*screen,"output.opacityPath")==PropertyValue(mask) &&
                read(*screen,"output.colorPath")==PropertyValue(std::string("@SwatchHouse.atelier-exhibit.canvas")),
                "Unrelated Screen pair was removed");
        return;
    }
    if (phase=="pair-paint" || phase=="pair-reopen") {
        if (phase=="pair-reopen") capture("pair-cold-home");
        click(176,80);
        auto& easel=*Session::target("atelier-artwork");
        auto& a=*Session::target("atelier-original-A");
        auto& b=*Session::target("atelier-original-B");
        auto selected=[&](Singular& work) {
            for (auto key : {"canvas","undo","redo","canUndo","canRedo","revision"})
                require(easel.getPropertyCell(key).valid() && easel.getPropertyCell(key)==work.getPropertyCell(key),
                        std::string("Attached ")+work.getIdentifier()+" "+key);
        };
        auto center=[&](Singular& work) {
            auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(work,"canvas"));
            return std::get<glm::vec3>(*field->astDefinition.evaluate({{"u",406./1280},{"v",338./720}}));
        };
        const glm::vec3 teal(0,.8f,.85f), gold(1,.84f,0), white(1);
        require(glm::length(center(a)-teal)<.01f,"First painting retained");
        if (phase=="pair-paint") {
            selected(a);
            click(950,399);
            selected(b);
            require(glm::length(center(b)-white)<.01f,"Second starts blank");
            click(110,270);
            click(406,338);
        }
        selected(b);
        capture(phase+"-easel");
        require(glm::length(center(b)-gold)<.01f,"Second painted");
        click(1140,144);
        require(glm::length(center(b)-white)<.01f,"Second undo");
        click(772,399);
        selected(a);
        require(glm::length(center(a)-teal)<.01f,"First untouched");
        click(1140,144);
        require(glm::length(center(a)-gold)<.01f,"First undo");
        click(1140,238);
        click(950,399);
        click(1140,238);
        require(glm::length(center(b)-gold)<.01f && glm::length(center(a)-teal)<.01f,"Independent redo");
        click(1140,610);
        auto& view=*Session::target("atelier-exhibit");
        require(glm::length(center(view)-gold)<.01f && view.getPropertyCell("canvas")==b.getPropertyCell("canvas")
                && view.getPropertyCellMode("canvas")==CellOwnershipMode::Weak,"Home observes the second original");
        capture(phase+"-home");
        return;
    }
    const bool renameTrial=phase=="before-rename" || phase=="after-rename" || phase=="recover-rename";
    if (renameTrial || phase=="paint" || phase=="repaint" || phase=="revisit" ||
        phase=="unhang" || phase=="rehang" || phase=="before-save" ||
        phase=="after-save" || phase=="recover") {
        auto& atelier=*mgr.zones()[Session::index("PixelAtelier")];
        auto& exhibit=*Session::target("atelier-exhibit");
        auto* screen=Singularity::Screen::ScreenChannel::find(session.laws);
        auto picture=[&](const std::string& name, bool editor, bool teal) {
            require(&mgr.active()==(editor ? &atelier : &home),"Unexpected painting presentation");
            const std::string prefix=editor ? "@PixelAtelier.atelier-artwork." : "@SwatchHouse.atelier-exhibit.";
            require(screen && read(*screen,"output.colorPath")==PropertyValue(prefix+"canvas") &&
                    read(*screen,"output.opacityPath")==PropertyValue(prefix+"frame"),"Paired picture output");
            auto& owner=editor ? *Session::target("atelier-artwork") : exhibit;
            auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(owner,"canvas"));
            require(field && field->astDefinition.pieces.size()==257,"Artwork only");
            auto sample=field->astDefinition.evaluate({{"u",406./1280},{"v",338./720}});
            const glm::vec3 expected=teal ? glm::vec3(0,.8f,.85f) : glm::vec3(1,.84f,0);
            if (editor) {
                // Undo changes the picture. The brush remains teal.
                auto brush=name=="sun" ? expected : glm::vec3(0,.8f,.85f);
                require(glm::length(std::get<glm::vec3>(read(*Session::target("atelier-chip"),"color"))-brush)<.01f,
                        "Current ink follows the brush");
            }
            capture(name.c_str());
            require(sample && glm::length(std::get<glm::vec3>(*sample)-expected)<.01f,"Artwork center value");
            int w=0,h=0,c=0;
            std::unique_ptr<stbi_uc,decltype(&stbi_image_free)> pixels(
                stbi_load((name+".png").c_str(),&w,&h,&c,4),stbi_image_free);
            require(pixels && w>0 && h>0,"Read viewport");
            const auto* rgb=pixels.get()+4*((338*h/720)*w+(406*w/1280));
            std::cerr<<name<<" center RGB "<<int(rgb[0])<<","<<int(rgb[1])<<","<<int(rgb[2])<<std::endl;
            require(rgb[1]>150 && (teal ? rgb[0]<32 && rgb[2]>150 : rgb[0]>210 && rgb[2]<32),
                    "Visible artwork color");
        };
        auto* work=atelier.formation().findMemberByIdentifier("atelier-artwork");
        require(work,"Workshop retains its original outside the active view");
        auto& original=*work;
        auto displayed=[&](bool wanted) {
            require(&mgr.active()==&home && read(open,"listed")==PropertyValue(true),
                    "Only the painting changes at Home");
            require(read(exhibit,"wantsPainting")==PropertyValue(wanted) &&
                    std::get<std::string>(read(*Session::target("room-hang"),"displayName"))==
                        (wanted ? "Take down painting" : "Hang painting"),"Painting action label");
            const auto* label=session.laws.find(wanted ? "room-hang-label-true" : "room-hang-label-false");
            require(label && !label->applicationLog().empty() &&
                    label->applicationLog().back().targetId==exhibit.getIdentifier(),
                    "An authored Law consumed the write event");
            const auto observed=exhibit.getPropertyCell("canvas");
            require(observed.valid() && exhibit.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                    observed==(wanted ? original.getPropertyCell("canvas") : exhibit.getPropertyCell("emptyFrame")) &&
                    (observed==original.getPropertyCell("canvas"))==wanted, "Correct observation target");
        };
        auto empty=[&](const std::string& name) {
            displayed(false);
            auto field=std::get<std::shared_ptr<OntoMath::VectorField>>(read(exhibit,"canvas"));
            require(field && field->astDefinition.pieces.size()==2,"Empty frame has no artwork grid");
            capture(name);
            int w=0,h=0,c=0;
            std::unique_ptr<stbi_uc,decltype(&stbi_image_free)> pixels(
                stbi_load((name+".png").c_str(),&w,&h,&c,4),stbi_image_free);
            require(pixels && w>0 && h>0,"Read empty frame");
            const auto* rgb=pixels.get()+4*((338*h/720)*w+(406*w/1280));
            require(rgb[0]<60 && rgb[1]<60 && rgb[2]<80,"No painting in rendered center");
        };
        auto denyChange=[&](bool currentlyShown, bool competingWriter=false, bool sameLaw=false,
                            bool replay=false) {
            const auto homeFile=fs::current_path()/"data/homes/SwatchHouse/home.ecform";
            const auto saved=fs::last_write_time(homeFile);
            PolicyRule deny;
            deny.allow=false;
            deny.op=currentlyShown ? AccessOp::Write : AccessOp::BorrowWeak;
            deny.targetBearer=currentlyShown ? &exhibit : &original;
            deny.pathPattern="canvas";
            deny.governingLaw=session.laws.find(currentlyShown ? "atelier-home-empty" : "atelier-home-bind");
            require(deny.governingLaw,"Binding Law available");
            // A different Law can bind the SAME slot and publish the SAME
            // spelling before the denied request settles. Neither is proof.
            auto& bus=Core::EventBus::instance();
            Law other("independent-writer",{session.app.getPerson()});
            const auto before=exhibit.getPropertyCell("canvas");
            bool intervened=false, denied=false, siblingWrote=false;
            std::string requestedId, siblingId;
            if (competingWriter) {
                exhibit.setDynamicProperty("otherCanvas",read(exhibit,"emptyFrame"));
                auto pair=ActionNode::sequence({ActionNode::weakCell("canvas","otherCanvas"),
                                                 ActionNode::publish("painting-observation-bound")});
                pair.afterWrite=true;
                other.setActionModel(pair);
            }
            if (sameLaw) {
                // Allow the second attempt after the first refusal. It may
                // carry a fresh occurrence or be a replay of the first.
                deny.filter=[&](const AccessContext& ctx) {
                    const auto* cause=Universe::instance().applicationEvent();
                    return ctx.authorizingLaw==deny.governingLaw && cause &&
                           !denied;
                };
            }
            const auto token=bus.subscribe<Law::AppliedEvent>([&](const Law::AppliedEvent& event) {
                if (event.law!=deny.governingLaw || event.target!=&exhibit ||
                    event.result!=Law::ApplicationResult::Applied) return;
                const auto& trace=event.law->applicationLog().back().trace;
                const auto* cause=Universe::instance().applicationEvent();
                if (sameLaw && cause && cause->occurrenceId()==siblingId) {
                    siblingWrote=trace.nodes.size()==2 && trace.nodes[0].wrote && trace.nodes[1].wrote &&
                                 exhibit.getPropertyCell("canvas")!=before;
                    return;
                }
                if (denied || trace.nodes.empty() ||
                    trace.nodes.front().reason!=PropertyPath::PathResult::AccessDenied) return;
                denied=true;
                if (sameLaw) {
                    require(cause && cause->type=="painting-observation-requested","Missing request occurrence");
                    requestedId=cause->occurrenceId();
                    ECA::Event sibling=replay ? *cause : ECA::Event{
                        cause->type,cause->subject,cause->object,cause->timestamp(),cause->author};
                    siblingId=sibling.occurrenceId();
                    bus.publish(sibling);
                } else if (competingWriter) {
                    other.applyTo(exhibit);
                    const auto& nodes=other.applicationLog().back().trace.nodes;
                    intervened=nodes.size()==2 && nodes[0].wrote && nodes[1].wrote &&
                               exhibit.getPropertyCell("canvas")!=before;
                }
            });
            auto& policy=TransferPolicy::instance();
            policy.addPolicyRule(deny);
            clickExpectFail(1098,82,"Binding change refused");
            bus.unsubscribe(token);
            require(denied,"TransferPolicy denied the requested change before recovery");
            if (sameLaw) {
                require(siblingWrote && !requestedId.empty() && (siblingId==requestedId)==replay,
                        "The same Law and observer succeeded on the second attempt");
                std::cerr<<(replay ? "Replay" : "Same Law")<<" denied "<<requestedId
                         <<", succeeded "<<siblingId<<std::endl;
            }
            if (competingWriter) {
                require(intervened,"Independent writer ran inside denied dispatch");
                exhibit.unbindPropertyCell("otherCanvas");
                exhibit.removeDynamicProperty("otherCanvas");
            }
            displayed(currentlyShown);
            require(fs::last_write_time(homeFile)==saved,"Refusal never checkpoints the request");
            policy.clearPolicyRules();
        };
        const auto stamp=PropertyPath::parse("paintingOccurrence");
        auto verifyRequest=[&](const std::string& name, bool current) {
            std::string expected;
            std::ifstream(name+".id") >> expected;
            require(!expected.empty() && CheckpointOccurrence::matches(exhibit,stamp,expected)==current,
                    "Unexpected checkpoint occurrence for "+name);
        };
        if (renameTrial || phase=="before-save" || phase=="after-save" || phase=="recover") {
            const bool committed=phase=="recover" || phase=="recover-rename";
            verifyRequest("unhang",!committed);
            if (committed || phase=="after-rename" || phase=="after-save")
                verifyRequest(renameTrial ? "before-rename" : "before-save",false);
            require(read(exhibit,"wantsPainting")==PropertyValue(committed),"Cold checkpoint intent");
            if (committed) {
                verifyRequest(renameTrial ? "after-rename" : "after-save",true);
                displayed(true);
                return;
            }
            session.interruption=phase;
            click(1098,82);
            throw std::runtime_error("Missed interruption");
        }
        if (phase=="revisit" && session.recipe.at("schema")==4) {
            verifyRequest("rehang",true);
            verifyRequest("unhang",false);
        }
        if (phase=="unhang") {
            session.interruption=phase;
            displayed(true);
            click(1098,82,true);
            displayed(true);
            denyChange(true);
            click(1098,82);
            empty("taken-down");
            return;
        }
        if (phase=="rehang") {
            if (session.recipe.at("schema")==4) verifyRequest("unhang",true);
            empty("still-down");
            denyChange(false);
            denyChange(false,true);
            if (session.recipe.at("schema")>=3) {
                denyChange(false,false,true);
                denyChange(false,false,true,true);
            }
            if (session.recipe.at("schema")==4) {
                for (const auto& [writer,path] : {std::pair{"room-record-request","paintingRequest"},
                                                 std::pair{"room-record-change","paintingOccurrence"}}) {
                    PolicyRule deny;
                    deny.allow=false;
                    deny.op=AccessOp::Write;
                    deny.targetBearer=&exhibit;
                    deny.pathPattern=path;
                    deny.governingLaw=session.laws.find(writer);
                    require(deny.governingLaw,"Missing checkpoint writer");
                    TransferPolicy::instance().addPolicyRule(deny);
                    clickExpectFail(1098,82,"Binding change refused");
                    TransferPolicy::instance().clearPolicyRules();
                    displayed(false);
                    verifyRequest("unhang",true);
                }
            }
            session.interruption=phase;
            empty("still-down-after-denial");
            click(176,80);
            click(1140,144); // Undo while the painting is off the wall.
            picture("unlisted-undo",true,false);
            click(1140,610);
            empty("edited-off-wall");
            click(1098,82);
            displayed(true);
            picture("rehung",false,false);
            click(176,80);
            click(1140,238);
            click(1140,610);
            displayed(true);
            picture("restored-painting",false,true);
            return;
        }
        if (phase=="paint") {
            click(176,80,true);
            require(&mgr.active()==&home,"Captured entry refused");
            click(176,80);
            require(&mgr.active()==&atelier,"Atelier opens");
            // Draw a small sun. Verify the center on the actual GPU as well as the field.
            for (auto [x,y] : std::vector<std::pair<int,int>>{{7,3},{4,4},{10,4},{7,5},{6,6},{7,6},
                    {8,6},{3,7},{5,7},{6,7},{8,7},{9,7},{11,7},{6,8},{7,8},{8,8},{7,9},
                    {4,10},{10,10},{7,11},{7,7}}) click(210+28*x,142+28*y);
            picture("sun",true,false);
            click(1140,610);
            picture("hung",false,false);
            click(280,626);
            require(&mgr.active()==&garden,"Workshop reachable after painting");
            click(128,590);
            click(426,308);
            click(830,66);
            require(read(open,"listed")==PropertyValue(true),"Sculpture listed");
            picture("together",false,false);
        } else {
            require(works().size()==1 && read(open,"listed")==PropertyValue(true),"Sculpture retained");
            picture(phase+"-home",false,phase=="revisit");
            click(176,80);
            require(&mgr.active()==&atelier,"Painting editable after restart");
            if (phase=="repaint") {
                click(110,354);
                click(406,338);
                picture("blue-heart",true,true);
                click(1140,144);
                picture("undo",true,false);
                click(1140,238);
                picture("redo",true,true);
                click(1140,610);
                picture("repainted",false,true);
            } else {
                click(1140,144);
                picture("undo-reopened",true,false);
                click(1140,238);
                click(1140,610);
                click(510,626);
                require(mgr.active().getIdentifier()=="BasicPixelChanger","Ink studio still reachable");
                require(!screen->hasDynamicProperty("output.colorPath") &&
                        !screen->hasDynamicProperty("output.opacityPath"),"No picture over the picker");
                click(76,672);
                click(980,626);
                require(read(open,"listed")==PropertyValue(false),"Only sculpture withdrawn");
                picture("painting-alone",false,true);
            }
        }
        return;
    }
    if (phase=="safety-write-failures") {
        // 1. Fail first write (ShapeGarden read-only), preserve in-memory works, retry succeeds.
        click(280,626);
        click(128,590);
        click(124,534);
        click(128,590);
        require(works().size()==2,"Two works created before fault");
        auto* first=works()[0];
        auto* second=works()[1];
        click(747,308);
        const auto ro=fs::perms::owner_read|fs::perms::owner_exec|fs::perms::group_read|fs::perms::group_exec|fs::perms::others_read|fs::perms::others_exec;
        const auto rw=ro|fs::perms::owner_write;
        struct PermGuard {
            fs::path path;
            fs::perms restore;
            PermGuard(fs::path p, fs::perms mode, fs::perms orig) : path(std::move(p)), restore(orig) {
                fs::permissions(path, mode);
            }
            ~PermGuard() {
                std::error_code ec;
                fs::permissions(path, restore, ec);
            }
        };
        const auto gardenDir=fs::current_path()/"data/zones/ShapeGarden";
        const auto homeDir=fs::current_path()/"data/homes/SwatchHouse";
        {
            PermGuard guard(gardenDir,ro,rw);
            clickExpectFail(830,66,"Save failed for ShapeGarden");
            require(&mgr.active()==&garden && works().size()==2,"First write failure stays in ShapeGarden with works intact");
            require(std::get<std::string>(read(*Session::target("room-guide"),"displayName")).find("Save failed")!=std::string::npos,
                    "In-world feedback on first write failure");
        }
        click(830,66);
        require(&mgr.active()==&home && read(open,"original")==PropertyValue(second->getIdentifier()),
                "Retry after first write failure succeeds");

        // 2. Fail second write (SwatchHouse read-only after ShapeGarden succeeds), preserve ShapeGarden, retry via room-title.
        click(280,626);
        click(426,308);
        require(read(*Session::target("room-show"),"selected")==PropertyValue(first->getIdentifier()),"First selected");
        {
            PermGuard guard(homeDir,ro,rw);
            clickExpectFail(830,66,"Arrival save failed for SwatchHouse");
            require(&mgr.active()==&home && read(open,"original")==PropertyValue(first->getIdentifier()) &&
                    read(open,"savePending")==PropertyValue(true),
                    "Second write failure keeps in-memory listing and marks savePending");
            require(std::get<std::string>(read(*Session::target("room-title"),"displayName")).find("SAVE FAILED")!=std::string::npos,
                    "In-world retry prompt shown on second write failure");
        }
        std::ofstream("safety.txt")<<first->getIdentifier()<<" "<<second->getIdentifier()<<std::endl;
        // Leave homeDir writable now, but verify in-world retry via clicking room-title succeeds!
        click(640,82);
        require(read(open,"savePending")==PropertyValue(false) &&
                read(open,"original")==PropertyValue(first->getIdentifier()) &&
                std::get<std::string>(read(*Session::target("room-title"),"displayName")).find(first->getIdentifier())!=std::string::npos,
                "Retry via room-title persists SwatchHouse and restores title");

        // 3. Fail after withdrawal + retry via Remove exhibit.
        {
            PermGuard guard(homeDir,ro,rw);
            clickExpectFail(980,626,"Arrival save failed for SwatchHouse");
            require(read(open,"listed")==PropertyValue(false) && read(open,"savePending")==PropertyValue(true),
                    "Withdrawal failure keeps unlisted state and marks savePending");
        }
        click(980,626);
        require(read(open,"listed")==PropertyValue(false) && read(open,"savePending")==PropertyValue(false),
                "Withdrawal retry via Remove exhibit clears savePending");
        return;
    }
    if (phase=="safety-second-write-disk" || phase=="safety-withdraw-disk") {
        // Trigger second-write or withdrawal failure and exit BEFORE retry to verify disk state on restart.
        const auto ro=fs::perms::owner_read|fs::perms::owner_exec|fs::perms::group_read|fs::perms::group_exec|fs::perms::others_read|fs::perms::others_exec;
        const auto rw=ro|fs::perms::owner_write;
        const auto homeDir=fs::current_path()/"data/homes/SwatchHouse";
        struct PermGuard {
            fs::path path;
            fs::perms restore;
            PermGuard(fs::path p, fs::perms mode, fs::perms orig) : path(std::move(p)), restore(orig) {
                fs::permissions(path, mode);
            }
            ~PermGuard() {
                std::error_code ec;
                fs::permissions(path, restore, ec);
            }
        };
        if (phase=="safety-second-write-disk") {
            click(280,626);
            click(128,590);
            click(124,534);
            click(128,590);
            auto* first=works()[0];
            auto* second=works()[1];
            click(747,308);
            click(830,66);
            std::ofstream("safety_ids.txt")<<first->getIdentifier()<<" "<<second->getIdentifier()<<std::endl;
            click(280,626);
            click(426,308);
            PermGuard guard(homeDir,ro,rw);
            clickExpectFail(830,66,"Arrival save failed for SwatchHouse");
        } else {
            PermGuard guard(homeDir,ro,rw);
            clickExpectFail(980,626,"Arrival save failed for SwatchHouse");
        }
        return;
    }
    if (phase=="safety-reopen-prior") {
        std::string firstId, secondId;
        std::ifstream("safety_ids.txt")>>firstId>>secondId;
        require(works().size()==2,"ShapeGarden saved works survived failed second write");
        require(read(open,"original")==PropertyValue(secondId) && read(open,"listed")==PropertyValue(true),
                "Disk SwatchHouse retained prior valid exhibit across failed second write");
        return;
    }
    if (phase=="safety-reopen-withdrawn-prior") {
        require(read(open,"listed")==PropertyValue(true),"Disk SwatchHouse retained listed=true across failed withdrawal save");
        return;
    }
    if (phase=="safety-entry-fail") {
        // BasicPixelChanger law removed externally -> switchTo fails, stays in SwatchHouse, Shape Garden reachable.
        clickExpectFail(510,626,"Cannot open BasicPixelChanger");
        require(&mgr.active()==&home,"Failed entry keeps Home active");
        require(std::get<std::string>(read(*Session::target("room-title"),"displayName")).find("Cannot open BasicPixelChanger")!=std::string::npos,
                "In-world entry failure feedback");
        click(280,626);
        require(&mgr.active()==&garden,"Other activities remain reachable after entry failure");
        return;
    }
    if (phase=="safety-link-unavailable" || phase=="safety-link-duplicate") {
        require(read(open,"listed")==PropertyValue(true) && !std::get<std::string>(read(open,"original")).empty(),
                "Recoverable reference preserved");
        require(read(view,"field.expr")==PropertyValue(std::string("1")),"Stale geometry hidden");
        require(read(open,"displayName")==PropertyValue(std::string("Unavailable")),"Button marks unavailable");
        if (phase=="safety-link-duplicate") {
            require(std::get<std::string>(read(*Session::target("room-title"),"displayName")).find("Duplicate work ID")!=std::string::npos,
                    "Duplicate work ID feedback shown");
        }
        click(740,626);
        require(&mgr.active()==&home,"Refused wrong opening");
        click(280,626);
        require(&mgr.active()==&garden,"Shape Garden still reachable");
        click(1080,66);
        click(510,626);
        require(mgr.active().getIdentifier()=="BasicPixelChanger","Ink studio still reachable");
        return;
    }
    if (phase=="safety-repeat-and-scale") {
        // Check repeated entry does not accumulate transient Laws.
        const size_t baseHomeLaws = session.laws.getAll().size();
        for (int i=0; i<10; ++i) {
            click(280,626);
            require(&mgr.active()==&garden,"Repeat entry to ShapeGarden");
            click(1080,66);
            require(&mgr.active()==&home,"Repeat return to SwatchHouse");
        }
        require(session.laws.getAll().size()==baseHomeLaws,
                "Repeated entry does not accumulate transient Laws");
        // Measure per-birth incremental template bind at N = 1, 10, 25, 50 works.
        click(280,626);
        for (int targetN : {1, 10, 25, 50}) {
            while (int(works().size()) < targetN) {
                click(128,590);
            }
            std::cout<<"[measure] incremental bind works="<<session.lastBoundWorks
                     <<" tempLaws="<<session.temporary.size()
                     <<" bindMs="<<session.lastBindMs<<std::endl;
        }
        session.clear();
        session.bind();
        std::cout<<"[measure] cold-entry bind works="<<session.lastBoundWorks
                 <<" tempLaws="<<session.temporary.size()
                 <<" bindMs="<<session.lastBindMs<<std::endl;
        return;
    }
    if (phase=="screen-reference") {
        // The normal Take down / Pin current route is an independent
        // rendering reference for the candidate. Run last as it saves Home.
        click(1098,82);
        click(98,316);
        auto& wall=*Session::target("atelier-exhibit");
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto* desk=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(desk && read(wall,"pinnedKey")==read(*desk,"activeWork") &&
                wall.getPropertyCell("canvas").valid() &&
                wall.getPropertyCell("canvas")==desk->getPropertyCell("canvas"),"Reference pin failed");
        capture(phase);
        return;
    }
    if (phase=="screen-retain" || phase=="screen-release" || phase=="screen-accept") {
        auto& wall=*Session::target("atelier-exhibit");
        auto* screen=Singularity::Screen::ScreenChannel::find(session.laws);
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto* desk=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(screen && desk,"Missing Screen or easel");
        const bool withdrawn=phase=="screen-release", accept=phase=="screen-accept";
        const auto pin=read(wall,"pinnedKey");
        const auto original=wall.getPropertyCell("canvas");
        const auto incoming=desk->getPropertyCell("canvas");
        require(original.valid() && incoming.valid() && original!=incoming,"Need distinct paintings");
        auto send=[&](const char* event) {
            session.bus.publish(ECA::Event{event,&wall,nullptr,std::time(nullptr)});
            session.settle();
        };
        if (withdrawn) send("trial-pin-paused");
        const auto prior=withdrawn?wall.getPropertyCell("emptyFrame"):original;
        require(prior.valid() && wall.getPropertyCell("canvas")==prior &&
                read(wall,"pausedKey")== (withdrawn?pin:PropertyValue(std::string{})),"Unexpected prior view");
        const auto candidate=wall.getPropertyCell("nextCanvas");
        Law veto("trial-screen-veto",{session.app.getPerson()});
        auto hits=std::make_shared<int>(0);
        if (!accept) {
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::Write;
            deny.targetBearer=screen;
            deny.pathPattern="output.colorPath";
            deny.governingLaw=&veto;
            deny.filter=[hits](const AccessContext& ctx) {
                if (!ctx.authorizingLaw || ctx.authorizingLaw->getIdentifier()!="trial-screen-request") return false;
                ++*hits;
                return true;
            };
            TransferPolicy::instance().addPolicyRule(deny);
        }
        send("trial-screen-request");
        require(accept || *hits>0,"Final Screen write never reached policy");
        auto path=[&](const char* k,const char* leaf) {
            return read(*screen,k)==PropertyValue(std::string("@SwatchHouse.atelier-exhibit.")+leaf);
        };
        require(path("output.colorPath",accept?"nextCanvas":"canvas") &&
                path("output.opacityPath",accept?"nextFrame":"frame") &&
                wall.getPropertyCell("nextCanvas")== (accept?incoming:candidate) &&
                (!accept || wall.getPropertyCellMode("nextCanvas")==CellOwnershipMode::Weak) &&
                wall.getPropertyCell("canvas")==prior && read(wall,"pinnedKey")==pin,
                "Screen group published mixed paths or revived the old view");
        capture(phase);
        // Exercise the same real Edit button after the attempted replacement.
        click(176,80);
        require(mgr.currentIndex()==Session::index(!withdrawn && !accept?"PixelAtelier":"SwatchHouse"),
                "Edit acted for the wrong presentation");
        return;
    }
    const bool cold=phase=="canvas-cold";
    const bool separate=cold || phase=="canvas-pause" || phase=="canvas-resumed" ||
                        phase=="canvas-split-write" || phase=="canvas-split-reopen" ||
                        phase=="canvas-suspend" || phase=="canvas-return";
    const bool writing=phase=="canvas-write" || phase=="canvas-split-write";
    if (phase=="canvas-create" || writing || phase=="canvas-reopen" || separate) {
        auto& studio=*mgr.zones()[Session::index("PixelAtelier")];
        auto* desk=studio.formation().findMemberByIdentifier("atelier-artwork");
        require(desk,"Missing sized desk");
        if (phase=="canvas-create") {
            click(176,80); click(945,457); click(394,610);
            click(209,154); click(1140,610);
            require(read(*desk,"columns")==PropertyValue(17.),"Width did not change");
            return;
        }
        if (writing) {
            click(176,80); click(630,154); click(1140,610);
            click(1098,82); click(98,316);
            if (separate) {
                // Keep the landscape pinned while creating a portrait on the easel.
                click(176,80); click(945,457); click(622,610);
                click(433,563); click(1140,610);
            }
        }
        auto& wall=*Session::target("atelier-exhibit");
        auto cell=wall.getPropertyCell("canvas");
        const auto pin=read(wall,"pinnedKey"), edit=read(*desk,"activeWork");
        require((pin!=edit)==separate && cell.valid() &&
                wall.getPropertyCellMode("canvas")==CellOwnershipMode::Weak,
                "Unexpected pin or wall ownership");
        Singular* original=nullptr;
        int pinned=0, edited=0;
        for (auto& o:studio.getOwnedObjects()) {
            if (!o || !o->hasDynamicProperty("isPainting") || read(*o,"isPainting")!=PropertyValue(true)) continue;
            const auto key=read(*o,"paintingKey");
            if (key==pin) {
                ++pinned;
                original=o.get();
                require((cold || cell==o->getPropertyCell("canvas")) && read(*o,"columns")==PropertyValue(17.) &&
                        read(*o,"rows")==PropertyValue(16.),"Wrong original on wall");
            }
            if (key==edit) {
                ++edited;
                for (const auto* path:{"canvas","columns","rows"}) {
                    const auto binding=desk->getPropertyCell(path);
                    require(binding.valid() && binding==o->getPropertyCell(path),"Detached easel binding");
                }
                require(read(*desk,"columns")==PropertyValue(separate?16.:17.) &&
                        read(*desk,"rows")==PropertyValue(separate?17.:16.),"Wrong easel size");
            }
        }
        require(pinned==1 && edited==1 && (cell!=desk->getPropertyCell("canvas"))==separate,
                "Pin and easel did not resolve independently");
        if (writing) {
            interruptTarget=SaveSystem::zoneIdentityPath("PixelAtelier");
            interruptAfterRename=true;
            mgr.persistZoneGroup({Session::index("PixelAtelier"),Session::index("SwatchHouse")});
            throw std::runtime_error("Missed interrupted painting save");
        }
        if (phase=="canvas-pause" || cold || phase=="canvas-resumed") {
            // The fixture's authored Laws own the pause. This driver only sends
            // events and tests whether the ordinary borrow is still governed.
            auto send=[&](const char* event) {
                session.bus.publish(ECA::Event{event,&wall,nullptr,std::time(nullptr)});
                session.settle();
            };
            const auto empty=PropertyValue(std::string{});
            auto check=[&](bool paused,bool visible) {
                const auto frame=wall.getPropertyCell("emptyFrame");
                const auto source=original->getPropertyCell("canvas");
                require(frame.valid() && source.valid() && frame!=source &&
                        read(wall,"pausedKey")== (paused?pin:empty) &&
                        read(wall,"pinnedKey")==pin && read(wall,"wantsPainting")==PropertyValue(true) &&
                        read(wall,"pin")==PropertyValue(std::string("current")) &&
                        read(*desk,"activeWork")==edit && wall.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                        wall.getPropertyCell("canvas")== (visible?source:frame),"Wrong durable observation state");
            };
            check(cold,!cold);
            if (phase=="canvas-resumed") {
                capture("resumed");
                // Match the second capture in the cold process. The animated
                // background can differ between the first and second frames.
                capture("resumed-late");
                return;
            }
            if (!cold) {
                // Veto either end of the final transfer. The key must still
                // be empty and the original view live after each request.
                for (auto op:{AccessOp::BorrowWeak,AccessOp::Write}) {
                    Law veto("trial-pause-veto",{session.app.getPerson()});
                    PolicyRule deny;
                    deny.allow=false;
                    deny.op=op;
                    deny.targetBearer=&wall;
                    deny.pathPattern=op==AccessOp::BorrowWeak?"emptyFrame":"canvas";
                    deny.governingLaw=&veto;
                    auto hit=std::make_shared<bool>(false);
                    deny.filter=[hit](const AccessContext& ctx) {
                        if (!ctx.authorizingLaw || ctx.authorizingLaw->getIdentifier()!="trial-pin-paused")
                            return false;
                        *hit=true;
                        return true;
                    };
                    TransferPolicy::instance().addPolicyRule(deny);
                    send("trial-pin-paused");
                    require(*hit,"Missing pause veto");
                    check(false,true);
                }
                send("trial-pin-paused");
                check(true,false);
                require(mgr.persistZone(Session::index("SwatchHouse")),"Pause checkpoint failed");
                return;
            }
            capture("cold");
            auto attempts=std::make_shared<unsigned>(0);
            {
                Law veto("trial-borrow-veto",{session.app.getPerson()});
                PolicyRule deny;
                deny.allow=false;
                deny.op=AccessOp::BorrowWeak;
                deny.targetBearer=original;
                deny.pathPattern="canvas";
                deny.governingLaw=&veto;
                deny.filter=[attempts](const AccessContext& ctx) {
                    if (!ctx.authorizingLaw || ctx.authorizingLaw->getIdentifier()!="atelier-restore-pin") return false;
                    ++*attempts;
                    return true;
                };
                TransferPolicy::instance().addPolicyRule(deny);
                send("painting-observation-requested");
                check(true,false);
                require(!*attempts,"Paused restoration reached the borrow");
                send("trial-pin-resumed");
                check(false,false);
                require(!*attempts,"Resume implicitly requested access");
                send("painting-observation-requested");
                require(*attempts,"Resume never reached the independent veto");
                check(false,false);
            }
            check(false,false);
            send("painting-observation-requested");
            check(false,true);
            capture("live");
            require(mgr.persistZone(Session::index("SwatchHouse")),"Resume checkpoint failed");
            return;
        }
        if (phase=="canvas-suspend") {
            // This fixture explicitly releases an existing observation. Unlisting
            // governs discovery, and refusing a new borrow cannot revoke an old one.
            Law suspend("trial-suspend-observation",{session.app.getPerson()});
            suspend.setActionModel(ActionNode::weakCell("canvas","emptyFrame"));
            suspend.applyTo(wall);
            auto parked=[&] {
                const auto frame=wall.getPropertyCell("emptyFrame");
                require(frame.valid() && frame!=cell && frame!=desk->getPropertyCell("canvas") &&
                        wall.getPropertyCellMode("canvas")==CellOwnershipMode::Weak &&
                        wall.getPropertyCell("canvas")==frame && read(wall,"pinnedKey")==pin &&
                        read(wall,"pin")==PropertyValue(std::string("current")) &&
                        read(wall,"wantsPainting")==PropertyValue(true) && read(*desk,"activeWork")==edit,
                        "Suspension lost intent or exposed another painting");
            };
            parked();
            PolicyRule deny;
            deny.allow=false;
            deny.op=AccessOp::BorrowWeak;
            deny.targetBearer=original;
            deny.pathPattern="canvas";
            // The suspension governs the refusal. The remountable restoration
            // Law is the requester. Making it the governor also retires the
            // refusal when Home releases that Law on exit.
            deny.governingLaw=&suspend;
            auto attempts=std::make_shared<unsigned>(0);
            deny.filter=[attempts](const AccessContext& ctx) {
                if (!ctx.authorizingLaw || ctx.authorizingLaw->getIdentifier()!="atelier-restore-pin") return false;
                ++*attempts;
                return true;
            };
            TransferPolicy::instance().addPolicyRule(deny);
            // A trip between rooms is not proof of a new observation attempt.
            session.bus.publish(ECA::Event{"painting-observation-requested",&wall,nullptr,std::time(nullptr)});
            session.settle();
            require(*attempts>0,"Explicit observation missed the denied borrow");
            const auto beforeVisit=*attempts;
            parked();
            click(176,80); click(407,563); click(1140,610);
            require(*attempts>beforeVisit,"Reentry did not retry the suspended observation");
            parked();
            require(mgr.persistZone(Session::index("SwatchHouse")),"Cannot checkpoint suspended Home");
            capture("suspended-painting");
            parked();
            // Destruction of suspend retires only its own rule.
            return;
        }
        capture(phase=="canvas-return" ? "returned-painting" : "recovered-painting");
        return;
    }
    if (phase=="layout-write" || phase=="layout-read") {
        click(176,80);
        auto prop=[](const std::string& id,const std::string& path) {
            return read(*Session::target(id),path);
        };
        const std::string extra="palette-pixelatelier-extra-moss", neighbor="atelier-ink-1";
        auto at=[&](const std::string& id,int x,int y) {
            require(std::get<float>(prop(id,"x2D"))==x && std::get<float>(prop(id,"y2D"))==y,
                    id+" placement");
        };
        if (phase=="layout-write") {
            at(neighbor,98,282);
            click(125,45);
            at(extra,98,282); at(neighbor,22,331);
            click(120,300);
            require(prop("atelier-chip","color")==prop(extra,"swatchColor"),"Inserted button takes click");
            click(125,694);
            click(55,45);
            at(neighbor,22,331);
            require(std::get<float>(prop(extra,"x2D"))<0,"Optional button withdrawn");
            click(120,300);
            require(prop("atelier-chip","color")==prop(extra,"swatchColor"),"Vacancy does not select neighbor");
        } else {
            at(neighbor,22,331);
            click(55,694);
            at(neighbor,98,282);
            click(120,300);
            require(prop("atelier-chip","color")==prop(neighbor,"swatchColor"),"Moved button takes click");
            click(125,45); click(155,253);
            at("atelier-ink-11",22,576);
            click(55,45);
            at("atelier-ink-11",98,527);
        }
        capture(phase);
        click(1140,610);
        require(&mgr.active()==&home,"Layout saved");
        return;
    }
    if (phase=="palette-write" || phase=="palette-read") {
        const bool write=phase=="palette-write";
        auto exercise=[&](std::string id, std::string first, std::string last, int x, int y, int setX, int setY,
                          int hueX, int hueY, std::string source, std::string field) {
            auto prop=[](const std::string& key,const std::string& path) {
                return read(*Session::target(key),path);
            };
            const auto panel="palette-"+id+"-set";
            if(write) {
                const auto original=prop(first,"swatchColor");
                click(hueX,hueY);
                const auto bright=prop(source,field);
                click(hueX,id=="pixelatelier" ? 214 : id=="shapegarden" ? 288 : 420);
                require(prop(source,field)!=bright,id+" brightness changes ink");
                const auto chosen=prop(source,field);
                require(chosen!=original,id+" spectrum selects a different ink");
                click(setX,setY);
                require(std::get<bool>(prop(panel,"armed")),id+" armed");
                click(x,y);
                require(prop(first,"swatchColor")==chosen,id+" writes chosen ink");
                require(prop(first,"color")==chosen,id+" renders chosen ink");
                click(setX+68,setY);
            }
            const auto name=phase+"-"+id;
            capture(name);
            int w=0,h=0,c=0;
            std::unique_ptr<stbi_uc,decltype(&stbi_image_free)> pixels(
                stbi_load((name+".png").c_str(),&w,&h,&c,4),stbi_image_free);
            require(pixels && w>0 && h>0,id+" viewport");
            const auto* rgb=pixels.get()+4*((y*h/720)*w+(x*w/1280));
            auto expected=std::get<glm::vec3>(prop(first,"swatchColor"));
            for(int lane=0;lane<3;++lane)
                require(std::abs(float(rgb[lane])-255.f*expected[lane])<3,id+" visible slot matches ink");
            require(prop(first,"swatchColor")==prop(panel,"sample"),id+" retained sample");
            require(std::get<float>(prop(last,"x2D"))<0,id+" count hides last button");
            click(setX+98,setY);
            require(std::get<float>(prop(last,"x2D"))>0,id+" count restores button");
            click(setX+68,setY);
            click(hueX+28,hueY);
            require(prop(source,field)!=prop(first,"swatchColor"),id+" second hue");
            click(x,y);
            require(prop(source,field)==prop(first,"swatchColor"),id+" recalls ink");
        };
        click(176,80);
        exercise("pixelatelier","atelier-ink-0","atelier-ink-11",50,300,55,253,65,98,"atelier-chip","color");
        click(1140,610);
        click(510,626);
        exercise("basicpixelchanger","swatch-black","swatch-magenta",50,268,748,684,810,150,"material-color-picker","selectedColor");
        click(75,672);
        click(280,626);
        click(1120,118);
        exercise("shapegarden","palette-shapegarden-0","palette-shapegarden-7",1080,380,1095,327,1110,185,"home-forge-chip","color");
        click(1120,118);
        require(std::get<float>(read(*Session::target("palette-shapegarden-0"),"x2D"))<0,"Fold palette");
        click(1100,66);
        require(&mgr.active()==&home,"Palette walk returns home");
        return;
    }
    if (phase=="choose") {
        capture("start");
        click(640,200);
        require(&mgr.active()==&home && input->hoveredId.empty(),"Empty space click in Home stays at Home");
        session.bus.publish(ECA::Event{"visit-requested",Session::target("room-make"),&garden,std::time(nullptr)});
        session.finish(true);
        click(280,626,true);
        require(&mgr.active()==&home,"Unpaired request and captured click ignored");
        click(510,626);
        require(mgr.active().getIdentifier()=="BasicPixelChanger","Ink studio opens");
        click(50,426);
        click(75,622);
        const auto cobalt=read(*Session::target("swatch-cobalt"),"swatchColor");
        require(read(*Session::target("home-share-ink"),"ink")==cobalt,"Cobalt published");
        capture("ink");
        click(75,672);
        require(&mgr.active()==&home,"Ink saved");
        click(280,626);
        require(&mgr.active()==&garden,"Workshop opens");
        click(370,66);
        click(128,590);
        require(works().size()==1,"First birth");
        auto* first=works().front();
        require(read(*first,"color")==cobalt,"Shared ink used for first work");
        click(124,534);
        click(128,590);
        require(works().size()==2,"Second birth");
        auto* second=works()[0]==first ? works()[1] : works()[0];
        require(read(*first,"color")!=read(*second,"color"),"Different colors");
        require(read(*first,"gallery.serial")!=read(*second,"gallery.serial"),"Different serials");
        click(747,308);
        capture("choice");
        require(read(*Session::target("room-show"),"selected")==PropertyValue(second->getIdentifier()),"Second selected");
        click(640,180);
        require(input->hoveredId.empty() &&
                read(*Session::target("room-show"),"selected")==PropertyValue(second->getIdentifier()),
                "Empty space click in Garden preserves selection");
        std::ofstream("chosen.txt")<<second->getIdentifier()<<" "<<first->getIdentifier()<<std::endl;
        click(830,66);
        require(&mgr.active()==&home && read(open,"original")==PropertyValue(second->getIdentifier()),"Second listed");
        require(read(view,"color")==read(*second,"color"),"Second paint projected");
        capture("listed");
        // Verify same-process reopen does not lose runtime-created works on switchTo.
        click(740,626);
        require(&mgr.active()==&garden && works().size()==2 &&
                read(*Session::target("room-show"),"selected")==PropertyValue(second->getIdentifier()),
                "Same-process reopen retains both created works and selection");
        click(1080,66);
        require(&mgr.active()==&home && read(open,"original")==PropertyValue(second->getIdentifier()) &&
                read(view,"color")==read(*second,"color"),"Same-process return preserves exhibit");
        return;
    }
    std::string id, other;
    std::ifstream("chosen.txt")>>id>>other;
    require(works().size()==2,"Both works retained");
    auto* chosen=works()[0]->getIdentifier()==id ? works()[0] : works()[1];
    auto* first=works()[0]==chosen ? works()[1] : works()[0];
    require(chosen->getIdentifier()==id && first->getIdentifier()==other,"Both identifiers retained");
    auto empty=[&](){
        click(740,626);
        require(&mgr.active()==&home && read(open,"listed")==PropertyValue(false) &&
                read(view,"field.expr")==PropertyValue(std::string("1")),"Removed, cannot open");
    };
    if (phase=="return") {
        empty();
        capture("reopened");
        click(280,626);
        require(&mgr.active()==&garden,"Garden retained");
        click(426,308);
        click(830,66);
        require(&mgr.active()==&home && read(open,"original")==PropertyValue(other),"Can change selection");
        capture("first");
        click(280,626);
        click(128,320);
        click(128,590);
        require(works().size()==3,"Can create torus again after a restart");
        std::set<std::string> ids;
        std::set<double> serials;
        for (auto* obj : works()) {
            ids.insert(obj->getIdentifier());
            serials.insert(std::get<double>(read(*obj,"gallery.serial")));
            if (obj!=chosen && obj!=first) {
                const auto expr=std::get<std::string>(read(*obj,"field.expr"));
                require(expr!=std::get<std::string>(read(*first,"field.expr")) &&
                        expr.find("0.7")!=std::string::npos,"A torus form after restart");
            }
        }
        require(ids.size()==3 && serials.size()==3,"No identifier or birth serial reused");
        click(1080,66);
        require(&mgr.active()==&home && read(open,"original")==PropertyValue(other),"Exhibit retained");
        return;
    }
    require(read(open,"original")==PropertyValue(id) && read(open,"listed")==PropertyValue(true) &&
            read(view,"field.expr")==read(*chosen,"field.expr") && read(view,"color")==read(*chosen,"color"),
            "Linked work restored");
    const PropertyValue rose(glm::vec3(.92f,.30f,.48f));
    const auto before=read(*first,"color");
    if (phase=="edit") {
        capture("restored");
        click(740,626);
        require(&mgr.active()==&garden && read(*Session::target("room-show"),"selected")==PropertyValue(id),
                "Reopened exact selection");
        require(read(*chosen,"color")!=rose,"Repaint must change");
        click(222,534);
        click(580,66);
        require(read(*chosen,"color")==rose && read(*first,"color")==before,"Only selected repainted");
        capture("paint");
        click(1080,66);
        require(&mgr.active()==&home && read(view,"color")==rose,"Updated after return");
        capture("updated");
    } else {
        require(read(*chosen,"color")==rose && before!=rose,"Updated paint persisted");
        auto* remove=Session::target("room-remove");
        session.bus.publish(ECA::Event{"object-clicked",remove,session.app.getPerson(),std::time(nullptr)});
        session.laws.tick();
        session.finish(false);
        require(read(open,"listed")==PropertyValue(true),"No release cannot withdraw");
        click(980,626);
        empty();
        capture("removed");
    }
}
