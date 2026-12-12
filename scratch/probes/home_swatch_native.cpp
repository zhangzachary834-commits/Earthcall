// Native verification only. Share the precise tool walk with the headless test.
// Adapted from Sixth-One's Shape Garden probe, commissioned by Zach.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:45 PST
#include "zones/home_swatch_walk.hpp"
#include "../../third_party/stb/stb_image.h"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/Screen/ScreenRecorder.hpp"
#include "Singularity/Input/Keyboard/KeyboardHandler.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include <GLFW/glfw3.h>
#include <thread>

extern ZoneManager mgr;
// Compare the entire decoded frame, allowing only the new button and its
// one-point outline. GLFW gives hit coordinates in points, the PNG in pixels.
static void comparePicker(const fs::path& report) {
    int w=0,h=0,bw=0,bh=0;
    using Pixels = std::unique_ptr<stbi_uc,decltype(&stbi_image_free)>;
    Pixels before(stbi_load((report/"baseline.png").c_str(),&bw,&bh,nullptr,4),stbi_image_free);
    Pixels after(stbi_load((report/"picker.png").c_str(),&w,&h,nullptr,4),stbi_image_free);
    require(before && after && w==bw && h==bh,"matching picker viewport sizes");
    std::size_t inside=0, outside=0;
    for (int y=0;y<h;++y) for (int x=0;x<w;++x) {
        const auto offset = 4*(y*w+x);
        if (std::equal(before.get()+offset,before.get()+offset+4,after.get()+offset)) continue;
        if (x*1280>=25*w && x*1280<131*w && y*720>=605*h && y*720<643*h) ++inside;
        else ++outside;
    }
    std::cout<<"Picker "<<w<<"x"<<h<<" changes inside "<<inside<<" outside "<<outside<<std::endl;
    require(inside && !outside,"only the Share button changed");
}
int main(int argc, char** argv) {
    try {
        const std::string phase = argc==2 ? argv[1] : "";
        require(phase=="baseline" || phase=="first" || phase=="return","phase");
        const auto root = fs::current_path()/(phase=="baseline" ? "baseline" : "data");
        require(fs::is_regular_file(root/".home-swatch-trial") &&
                std::getenv("EARTHCALL_DATA") && fs::equivalent(root,std::getenv("EARTHCALL_DATA")),
                "isolated data root");
        SaveSystem::setSaveRoot(root.string());
        auto& engine = Core::Engine::instance();
        require(engine.init(1,argv),"native Engine init");
        engine.getKeyboardHandler()->disable();
        engine.getMouseHandler()->disable();
        engine.getMainMenu().close();
        glfwSetInputMode(engine.window(),GLFW_CURSOR,GLFW_CURSOR_NORMAL);
        auto& laws = *engine.getLawManager();
        auto* interaction = Singularity::Input::InteractionChannel::find(laws);
        auto* recorder = Singularity::Screen::ScreenRecorder::find(laws);
        require(interaction && recorder,"input and viewport channels");
        require(engine.getPerson()->setPersonId(Identity::SingularId::parse(authorId)), "fixture identity");
        interaction->setPointingPerson(engine.getPerson());
        engine.getPerson()->position()=glm::vec3(0,0,6);
        engine.getPerson()->cameraForward=glm::vec3(0,0,-1);
        engine.getCamera()->setFront(glm::vec3(0,0,-1));
        auto report = fs::current_path()/"report";
        if (phase=="return") report /= "return";
        lawSetValue(*recorder,PropertyPath::parse("recordCursor"),false);
        auto capture = [&](const char* name) {
            require(std::get<std::string>(read(*recorder,"mode"))=="viewport","viewport only");
            const auto folder = report/name;
            fs::create_directories(folder);
            lawSetValue(*recorder,PropertyPath::parse("outputPath"),folder.string());
            for (int frame=0; frame<8; ++frame) {
                if (frame==4) lawSetValue(*recorder,PropertyPath::parse("snapshot"),true);
                engine.tick(.016f);
                std::this_thread::sleep_for(std::chrono::milliseconds(25));
            }
            const fs::path path = std::get<std::string>(read(*recorder,"lastSnapshotPath"));
            require(fs::exists(path) && fs::equivalent(path.parent_path(),folder),"new viewport image");
            fs::copy_file(path,report/(std::string(name)+".png"));
        };
        Trial app{mgr,laws,interaction,capture};
        if (phase=="baseline") {
            require(mgr.switchTo(mgr.findZoneIndex("BasicPixelChanger")),"baseline picker");
            ticks(app);
            click(app,50,426);
            auto& studio = mgr.active();
            require(read(object(studio,"material-color-picker"),"selectedColor")==
                    read(object(studio,"swatch-cobalt"),"swatchColor"),"baseline selection");
            capture("baseline");
        } else {
            useTools(app,phase=="return");
            if (phase=="first") comparePicker(report);
        }
        engine.shutdown();
        std::cout<<"Native Home swatch passed "<<checks<<" checks\n";
    } catch (const std::exception& e) {
        std::cerr<<"Home swatch failed: "<<e.what()<<std::endl;
        return 1;
    }
}
