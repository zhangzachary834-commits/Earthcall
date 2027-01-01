// Test-only native Engine witness, not a room installer or launcher.
// Codex / GPT-6 / 01a2b46a-b608-7d02-8ce3-8ea91a63df7d / 2026-12-26.
#include "../../tests/support/interaction_region_fixture.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Input/Keyboard/KeyboardHandler.hpp"
#include "Singularity/Screen/ScreenRecorder.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Network/WebSocketServer.hpp"
#include "ConstructedBeing/Material/Material.hpp"
#include "Person/Person.hpp"
#include <GLFW/glfw3.h>
#import <AppKit/AppKit.h>
#include "../../third_party/stb/stb_image.h"
#include <filesystem>
#include <fstream>
#include <chrono>
#include <iostream>
#include <thread>
using namespace InteractionRegionFixture;
static int passed=0,failed=0;
static void check(bool ok,const char* message) {
    (ok ? passed : failed)++;
    std::cout<<(ok ? "PASS " : "FAIL ")<<message<<"\n";
}
extern ZoneManager mgr;
struct _GLFWwindow;
extern "C" void _glfwInputMouseClick(_GLFWwindow*,int,int,int);
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-26 19:34 PST.
// Carbon's equal-width gaps. This test driver samples the current Property into
// a plate explicitly. No automatic invalidation or presentation fence is implied.
static auto blade(double center) {
    const auto x=ScalarForm::variable("x"), y=ScalarForm::variable("y");
    auto square=[](auto a){return a.times(a);};
    auto offset=[](auto a,double n){return a.plus(ScalarForm::constant(-n));};
    auto dx=offset(x,50), dy=offset(y,50);
    // 100-point lens with pointed ends. The 3-point-radius hole is wholly inside.
    auto width=offset(square(dx).times(ScalarForm::constant(.014)),35);
    auto outside=square(dy).plus(square(width).times(ScalarForm::constant(-1)));
    auto aperture=offset(square(offset(x,center)).plus(square(dy)),9);
    return field(outside.times(aperture));
}

static void scaleTrial(nlohmann::json& costs) {
    InteractionChannel input;
    auto region=blade(41);
    for(int count:{1,64,64,1}) {
        for(bool stacked:{false,true}) {
            if(count==1 && stacked)continue;
            std::vector<std::unique_ptr<Object>> owners;
            std::vector<Object*> targets;
            for(int i=0;i<count;++i) {
                auto o=std::make_unique<Object>();
                rect(*o,("probe-"+std::to_string(i)).c_str(),i);
                o->setDynamicProperty("interaction.region",region);
                if(!stacked)o->setX2D(100+i*110);
                targets.push_back(o.get());
                owners.push_back(std::move(o));
            }
            const auto sense=at(150,150);
            for(int warm=0;warm<12;++warm)input.observe(sense,targets);
            check(input.hoveredId==targets[stacked?count-1:0]->getIdentifier()
                  && input.regionRefusal.empty(),"expected winner before timing");
            const auto start=std::chrono::steady_clock::now();
            for(int i=0;i<250;++i)input.observe(sense,targets);
            const double us=std::chrono::duration<double,std::micro>(
                std::chrono::steady_clock::now()-start).count()/250;
            // Known by construction, not instrumented evaluation counts.
            costs.push_back({{"rectangles",count},{"overPointer",stacked?count:1},{"observeUs",us}});
            std::cout<<"COST observe: "<<count<<" rectangles, "<<(stacked?count:1)<<" under pointer, "<<us<<" us\n";
        }
    }
}

int main(int argc,char** argv) {
    std::cout.setf(std::ios::unitbuf);
    const bool eyelet=argc==3 && std::string(argv[2])=="--eyelet";
    if(!eyelet && argc!=2 && !(argc==3 && std::string(argv[2])=="--hold"))return 2;
    namespace fs=std::filesystem;
    const fs::path root=argv[1], stage=fs::current_path()/"data";
    fs::create_directories(stage/"zones/LawLine");
    auto source=root/"saves/zones/LawLine/zone.ecform";
    if(!fs::exists(source))source=root/"saves/zones/LawLine/zone.json";
    auto doc=SaveSystem::readSaveData(source.string());
    doc["world"]["objects"]=nlohmann::json::array();
    doc["lawRefs"]=nlohmann::json::array();
    std::ofstream(stage/"zones/LawLine/zone.json")<<doc.dump();
    fs::create_directories(stage/"persons");
    std::ofstream(stage/"persons/Zach.json")<<nlohmann::json{{"displayName","Zach"},{"soulName","Zach"},
        {"position",{0,5,3}},{"velocity",{0,0,0}},{"body",{{"shape","humanoid"},{"height",1.8}}},
        {"injected_by","Codex / GPT-6 / disposable picker witness; no private key"}};
    SaveSystem::setSaveRoot(stage.string());
    auto& engine=Core::Engine::instance();
    check(engine.init(1,argv),"production WebGPU Engine initialized");
    if(failed)return 1;
    Singularity::Network::WebSocketServer::instance().stop();
    engine.getKeyboardHandler()->disable();engine.getMouseHandler()->disable();
    engine.getMouseHandler()->setCursorLocked(false);
    engine.getMainMenu().close();
    check(mgr.switchTo(mgr.findZoneIndex("LawLine")),"isolated fixture Zone loaded");
    auto* window=engine.window();
    [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
    [NSApp activateIgnoringOtherApps:YES];
    glfwSetWindowTitle(window,"Earthcall authored interaction region witness");
    glfwSetWindowAttrib(window,GLFW_FLOATING,GLFW_TRUE);
    glfwShowWindow(window);glfwFocusWindow(window);
    glfwSetInputMode(window,GLFW_CURSOR,GLFW_CURSOR_NORMAL);
    auto& laws=*engine.getLawManager();
    auto* channel=InteractionChannel::find(laws);
    auto* recorder=Singularity::Screen::ScreenRecorder::find(laws);
    check(channel && recorder,"native input and recorder channels available");
    auto lower=std::make_shared<Object>(),upper=std::make_shared<Object>();
    rect(*lower,"region-native-lower",1);rect(*upper,"region-native-upper",2);
    lower->setFaceColor(0,.05f,.25f,.9f);upper->setFaceColor(0,1,1,1);
    auto paint=upper->ownMaterial();paint->faceTextures.resize(1);
    auto& texture=paint->faceTextures[0];texture.create(128,128,0);
    for(int y=0;y<128;++y)for(int x=0;x<128;++x) {
        const double dx=(x+.5)/128-.5,dy=(y+.5)/128-.5,r2=dx*dx+dy*dy;
        const auto i=(y*128+x)*4;
        texture.pixels[i]=230;texture.pixels[i+1]=90;texture.pixels[i+2]=35;
        texture.pixels[i+3]=r2>=.0625 && r2<=.25 ? 255 : 0;
    }
    upper->setDynamicProperty("interaction.region",ring());
    mgr.active().addObject(lower);mgr.active().addObject(upper);
    for(auto object:{lower,upper}) {
        object->setDynamicProperty("nativeClicks",0.);
        auto law=std::make_shared<Law>("native region click",std::vector<Singular*>{engine.getPerson()});
        law->setLawIdentifier("native-click-"+object->getIdentifier());
        law->setActivation(Law::Activation::OnEvent);law->setScope(Law::Scope::Subject);
        law->ecaLoop().eventType="object-clicked";
        law->setConditionModel(ConditionNode::identity(object->getIdentifier()));
        ActionNode add;add.kind=ActionNode::Kind::Add;add.path=PropertyPath::parse("nativeClicks");add.operand=1.;
        law->setActionModel(add);laws.add(law);laws.bindTrigger(law->getIdentifier(),"object-clicked");
    }
    auto tick=[&] {glfwPollEvents();engine.tick(.016f);std::this_thread::sleep_for(std::chrono::milliseconds(20));};
    auto point=[&](int x,int y) {glfwSetCursorPos(window,x,y);tick();tick();};
    // GLFW's test seam updates its real polled level and invokes the installed
    // Engine callback. No fake focus bit or alternate picker is supplied.
    const auto edge=[&](int action) {_glfwInputMouseClick(reinterpret_cast<_GLFWwindow*>(window),0,action,0);};
    auto click=[&](int x,int y) {point(x,y);edge(GLFW_PRESS);edge(GLFW_RELEASE);tick();tick();};
    const auto clicks=[&](Object& o) {PropertyValue v;double n=0;lawGetValue(o,PropertyPath::parse("nativeClicks"),v);propertyValueToNumber(v,n);return n;};
    for(int i=0;i<8;++i)tick();
    check(glfwGetWindowAttrib(window,GLFW_FOCUSED),"native window focused");
    click(150,150);
    check(clicks(*lower)==1 && clicks(*upper)==0,"native hole click fires lower control Law");
    click(190,150);
    check(clicks(*upper)==1,"native filled band fires upper control Law");
    click(101,101);
    check(clicks(*lower)==2,"native empty corner passes to lower control");
    lawSetValue(*upper,PropertyPath::parse("x2D"),400.f);
    point(190,150);check(channel->hoveredId==lower->getIdentifier(),"native reflow vacates old target");
    point(490,150);check(channel->hoveredId==upper->getIdentifier(),"native region follows displayed reflow");
    // The injected GLFW level remains held while the displayed target moves.
    edge(GLFW_PRESS);tick();
    glfwSetCursorPos(window,475,150);tick();
    check(channel->dragging,"native callback travel starts drag");
    lawSetValue(*upper,PropertyPath::parse("x2D"),100.f);
    upper->setDynamicProperty("interaction.region",std::string("invalid during capture"));
    glfwSetCursorPos(window,150,150);tick();
    check(channel->hoveredId==upper->getIdentifier() && channel->pressedId==upper->getIdentifier(),"native capture survives reflow and invalid region");
    edge(GLFW_RELEASE);tick();tick();
    check(channel->pressedId.empty() && clicks(*upper)==1,"native captured release adds no click");
    point(190,150);
    check(channel->hoveredId==lower->getIdentifier() && !channel->regionRefusal.empty(),"native invalid region passes through after capture");
    upper->removeDynamicProperty("interaction.region");click(150,150);
    check(clicks(*upper)==2,"native opt-out restores rectangular click in painted hole");
    upper->setDynamicProperty("interaction.region",ring());point(190,150);
    lawSetValue(*recorder,PropertyPath::parse("outputPath"),std::string("captures"));
    lawSetValue(*recorder,PropertyPath::parse("recordCursor"),false);
    PropertyValue previous,path;
    lawGetValue(*recorder,PropertyPath::parse("lastSnapshotPath"),previous);
    for(int i=0;i<30;++i) {
        lawSetValue(*recorder,PropertyPath::parse("snapshot"),true);tick();
        lawGetValue(*recorder,PropertyPath::parse("lastSnapshotPath"),path);
        if(path!=previous)break;
    }
    check(path!=previous && std::holds_alternative<std::string>(path),"fresh native framebuffer recorded");
    if(path==previous) {
        PropertyValue status,error;
        lawGetValue(*recorder,PropertyPath::parse("status"),status);
        lawGetValue(*recorder,PropertyPath::parse("lastError"),error);
        std::cerr<<"Recorder: "<<std::get<std::string>(status)<<" "<<std::get<std::string>(error)<<"\n";
    }
    if(path!=previous && std::holds_alternative<std::string>(path)) {
        int w,h,c;auto* bytes=stbi_load(std::get<std::string>(path).c_str(),&w,&h,&c,4);
        check(bytes && w>0 && h>0,"native PNG decodes");
        if(bytes) {
            int ww,wh;glfwGetWindowSize(window,&ww,&wh);
            auto pixel=[&](int x,int y,int k){return bytes[((y*h/wh)*w+(x*w/ww))*4+k];};
            check(pixel(150,150,2)>pixel(150,150,0)+60,"native painted hole shows lower blue control");
            check(pixel(190,150,0)>pixel(190,150,2)+60,"native filled ring shows orange control");
            stbi_image_free(bytes);
        }
        fs::copy_file(std::get<std::string>(path),"native-regions.png",fs::copy_options::overwrite_existing);
    }
    nlohmann::json costs=nlohmann::json::array();
    // Report only: same visible two-control fixture, same pointer and pixels.
    // ABBA reduces order bias; these are not inhabited Garden Room economics.
    for(bool shaped:{false,true,true,false}) {
        if(shaped)upper->setDynamicProperty("interaction.region",ring());else upper->removeDynamicProperty("interaction.region");
        point(190,150);
        const auto start=std::chrono::steady_clock::now();
        for(int i=0;i<2000;++i)channel->step(window,*engine.getCamera(),mgr,false);
        const double input=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count()/2000;
        const auto frames=std::chrono::steady_clock::now();
        for(int i=0;i<30;++i)engine.tick(.016f);
        const double frame=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-frames).count()/30;
        costs.push_back({{"region",shaped},{"inputMicroseconds",input},{"engineFrameMilliseconds",frame}});
        std::cout<<"COST region="<<shaped<<" native step us="<<input<<" Engine frame ms="<<frame<<"\n";
    }
    if(eyelet) {
        const auto region=PropertyPath::parse("interaction.region");
        auto original=blade(41), shifted=blade(59);
        upper->setDynamicProperty("interaction.region",original);
        const auto fixed=upper->getRect2D();
        auto edit=[&](const auto& next) {
            const bool ok=lawSetValue(*upper,region,next)==PropertyPath::PathResult::Ok;
            check(ok,"checked region rebind with stationary frame");
            return ok;
        };
        auto activeField=[&]() -> std::shared_ptr<ScalarField> {
            PropertyValue value;
            if(!lawGetValue(*upper,region,value))return {};
            auto read=std::get_if<std::shared_ptr<ScalarField>>(&value);
            return read?*read:nullptr;
        };
        auto raster=[](const std::shared_ptr<ScalarField>& source) {
            std::vector<uint8_t> rgba(100*100*4);
            for(int j=0;j<100;++j)for(int i=0;i<100;++i) {
                const double x=i+.5,y=j+.5;
                auto v=source->astDefinition.evaluate({{"x",x},{"y",y},{"z",0.0}});
                double d=0;
                if(!v || !propertyValueToNumber(*v,d) || !std::isfinite(d)) {
                    return std::vector<uint8_t>{};
                }
                const bool slit=x>=70 && x<76 && y>=39 && y<61;
                auto* pixel=&rgba[(100*j+i)*4];
                pixel[0]=231;pixel[1]=96;pixel[2]=38;pixel[3]=(d<=0 && !slit)?255:0;
            }
            return rgba;
        };
        auto& plate=upper->ownMaterial()->faceTextures.at(0);
        plate.create(100,100,0);
        auto sample=[&](const auto& expected) {
            auto source=activeField();
            check(source==expected,"visual sampler read the exact rebound field");
            if(source!=expected)return;
            auto pixels=raster(source);
            check(!pixels.empty(),"finite plate samples");
            if(!pixels.empty())plate.pixels.swap(pixels);
        };
        auto see=[&](const char* label,int hole,int filled) {
            point(250,250);
            PropertyValue before,after;
            auto last=PropertyPath::parse("lastSnapshotPath");
            lawGetValue(*recorder,last,before);
            for(int i=0;i<30;++i) {
                lawSetValue(*recorder,PropertyPath::parse("snapshot"),true);tick();
                lawGetValue(*recorder,last,after);
                if(after!=before)break;
            }
            int w=0,h=0,c=0,ww=0,wh=0;
            glfwGetWindowSize(window,&ww,&wh);
            auto file=std::get_if<std::string>(&after);
            auto* pixels=file && before!=after?stbi_load(file->c_str(),&w,&h,&c,4):nullptr;
            if(!pixels || ww<=200 || wh<=200) {
                stbi_image_free(pixels);check(false,"fresh eyelet readback");return;
            }
            auto redMinusBlue=[&](int x) {
                auto* p=pixels+4*((150*h/wh)*w+x*w/ww);
                return int(p[0])-int(p[2]);
            };
            check(upper->getRect2D()==fixed && redMinusBlue(hole)<-60 &&
                  redMinusBlue(filled)>60 && redMinusBlue(173)<-60,label);
            stbi_image_free(pixels);
            fs::copy_file(*file,std::string(label)+".png",fs::copy_options::overwrite_existing);
        };
        auto hit=[&](int x,bool through,const char* message) {
            const double a=clicks(*lower),b=clicks(*upper);
            click(x,150);
            check(channel->regionRefusal.empty() && clicks(*lower)==a+int(through)
                  && clicks(*upper)==b+int(!through),message);
        };
        sample(original);
        see("eyelet-original",141,159);
        hit(141,true,"eyelet reaches backing only");
        hit(159,false,"future eyelet is blade");
        hit(173,false,"equally transparent slit catches click");
        edit(shifted);
        // Negative control: deliberately hold the old plate across Engine ticks.
        see("eyelet-stale",141,159);
        hit(141,false,"negative control: stale blue eyelet already catches");
        hit(159,true,"negative control: stale orange blade already passes through");
        sample(shifted);
        see("eyelet-shifted",159,141);
        hit(141,false,"old center is blade");
        hit(159,true,"new center reaches backing only");
        hit(173,false,"slit stays on blade");
        edit(original);sample(original);
        see("eyelet-restored",141,159);
        hit(141,true,"restored eyelet reaches backing");
        hit(159,false,"restored blade catches");
        hit(173,false,"restored slit catches");
        // Compare staging on the Engine thread with the same delayed input.
        // No tick between the checked write and pixel swap. This only covers
        // this driver, not concurrent consumers or a compositor presentation.
        auto candidate=blade(59);
        auto pending=raster(candidate);
        check(!pending.empty() && activeField()==original,"preparation preserves the live binding");
        see("eyelet-pending",141,159);
        hit(141,true,"pending: visible eyelet still passes through");
        hit(159,false,"pending: visible blade still catches");
        hit(173,false,"pending: decorative slit still catches");
        if(!pending.empty() && edit(candidate))plate.pixels.swap(pending);
        check(activeField()==candidate,"published binding is the field used for the staged pixels");
        see("eyelet-published",159,141);
        hit(141,false,"published: old center catches");
        hit(159,true,"published: new center reaches backing");
        hit(173,false,"published: decorative slit catches");
        scaleTrial(costs);
    }
    std::ofstream("result.json")<<nlohmann::json{{"passed",passed},{"failed",failed},{"nativeWindow",true},
        {"input","production GLFW callback injection + live cursor + Engine ticks; no physical human acceptance"},
        {"eyelet",eyelet},{"fixtureRoot",stage.string()},{"costSamples",costs},{"harness","Codex"},{"model","GPT-6"},
        {"session",eyelet?"01a1fc29-5539-7f12-bc32-783dde165cfc":"01a2b46a-b608-7d02-8ce3-8ea91a63df7d"}}.dump(2);
    std::cout<<"Native region witness: "<<passed<<" passed, "<<failed<<" failed\n";
    if(argc==3 && !eyelet && !failed) {
        upper->setDynamicProperty("interaction.region",ring());
        while(!glfwWindowShouldClose(window)) {
            tick();
            const std::string title="Earthcall region trial - blue lower: "+std::to_string(int(clicks(*lower)))+
                " | orange ring: "+std::to_string(int(clicks(*upper)))+" | close window to finish";
            glfwSetWindowTitle(window,title.c_str());
        }
    }
    return failed?1:0;
}
