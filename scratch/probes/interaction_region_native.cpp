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
int main(int argc,char** argv) {
    std::cout.setf(std::ios::unitbuf);
    if(argc!=2 && !(argc==3 && std::string(argv[2])=="--hold"))return 2;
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
    std::ofstream("result.json")<<nlohmann::json{{"passed",passed},{"failed",failed},{"nativeWindow",true},
        {"input","production GLFW callback injection + live cursor + Engine ticks; no physical human acceptance"},
        {"fixtureRoot",stage.string()},{"costSamples",costs},{"harness","Codex"},{"model","GPT-6"},
        {"session","01a2b46a-b608-7d02-8ce3-8ea91a63df7d"}}.dump(2);
    std::cout<<"Native region witness: "<<passed<<" passed, "<<failed<<" failed\n";
    if(argc==3 && !failed) {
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
