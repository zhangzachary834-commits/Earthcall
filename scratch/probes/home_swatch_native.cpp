// Native verification only. Share the precise tool walk with the headless test.
// Adapted from Sixth-One's Shape Garden probe, commissioned by Zach.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:45 PST
#include "zones/home_exhibition_walk.hpp"
#include "home_swatch_offscreen.hpp"
#include "../../third_party/stb/stb_image.h"
#include "Singularity/Core/Engine.hpp"
#include "Singularity/Screen/ScreenRecorder.hpp"
#include "Singularity/Input/Keyboard/KeyboardHandler.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include <GLFW/glfw3.h>
#include <thread>

extern ZoneManager mgr;
extern MaterialManager materials;
// Compare the decoded picker frame against baseline and verify repaired swatches,
// preview/target plates, Share chip, and preserved canvas pixels.
static void checkPickerPixels(const fs::path& imagePath, const glm::vec3& expectedRgb,
                              const fs::path* baselinePath) {
    int w=0,h=0;
    using Pixels = std::unique_ptr<stbi_uc,decltype(&stbi_image_free)>;
    Pixels after(stbi_load(imagePath.c_str(),&w,&h,nullptr,4),stbi_image_free);
    require(after && w>0 && h>0,"picker image loaded");
    auto sampleAt=[&](float wx,float wy) {
        const int px=std::clamp(int(wx*w/1280.0f),0,w-1);
        const int py=std::clamp(int(wy*h/720.0f),0,h-1);
        const stbi_uc* p=after.get()+4*(py*w+px);
        return glm::vec3(p[0]/255.0f,p[1]/255.0f,p[2]/255.0f);
    };
    auto nearColor=[](const glm::vec3& a,const glm::vec3& b) {
        return std::abs(a.r-b.r)<0.03f && std::abs(a.g-b.g)<0.03f && std::abs(a.b-b.b)<0.03f;
    };
    // Preview (1040,100..1230,220) and Target (1040,255..1230,375) corner away from label,
    // plus Share chip (110..122, 612..636) and palette swatches.
    require(nearColor(sampleAt(1055,115), expectedRgb), "preview plate pixels match chosen ink");
    require(nearColor(sampleAt(1055,270), expectedRgb), "target plate pixels match chosen ink");
    require(nearColor(sampleAt(116,624), expectedRgb), "share chip pixels match chosen ink");
    require(nearColor(sampleAt(34,420), glm::vec3(0.18f,0.38f,0.92f)), "cobalt swatch renders blue");
    require(nearColor(sampleAt(34,342), glm::vec3(0.96f,0.55f,0.10f)), "amber swatch renders amber");
    if (baselinePath) {
        int bw=0,bh=0;
        Pixels before(stbi_load(baselinePath->c_str(),&bw,&bh,nullptr,4),stbi_image_free);
        require(before && bw==w && bh==h,"matching picker viewport sizes");
        std::size_t canvasDiff=0;
        for (int y=h*110/720;y<h*600/720;++y)
            for (int x=w*165/1280;x<w*665/1280;++x) {
                const auto off=4*(std::size_t(y)*w+x);
                if (std::memcmp(before.get()+off,after.get()+off,4)!=0) ++canvasDiff;
            }
        require(canvasDiff==0,"original canvas preserved byte-for-byte");
    }
}
// The returned Home should differ only within the displayed work. This
// catches a retained workshop sidebar even when the Property checks pass.
static void compareHome(const fs::path& report) {
    int w=0,h=0;
    using Pixels = std::unique_ptr<stbi_uc,decltype(&stbi_image_free)>;
    auto image = [&](const char* file) {
        int width=0,height=0;
        Pixels pixels(stbi_load((report/file).c_str(),&width,&height,nullptr,4),stbi_image_free);
        require(pixels && width>0 && height>0 && (!w || (width==w && height==h)),"Home frame sizes");
        w=width;
        h=height;
        return pixels;
    };
    auto blue=image("exhibit/home.png");
    auto rose=image("exhibit/updated.png");
    auto empty=image("withdraw/empty.png");
    auto reopened=image("withdrawn/empty.png");
    std::size_t changed=0, outside=0, residual=0;
    for (int y=0;y<h;++y) for (int x=0;x<w;++x) {
        const std::size_t offset=4*(std::size_t(y)*w+x);
        const bool center=x>w/3 && x<2*w/3 && y>h/4 && y<3*h/4;
        if (std::memcmp(blue.get()+offset,rose.get()+offset,4)) {
            if (center) ++changed;
            else ++outside;
        }
        if (center && std::memcmp(empty.get()+offset,empty.get(),4)) ++residual;
    }
    std::cout<<"Home repaint "<<changed<<" center, "<<outside<<" outside, "<<residual
             <<" non-background after withdrawal"<<std::endl;
    require(changed>std::size_t(w)*h/100 && !outside && !residual,"Home repaint and withdrawal");
    require(!std::memcmp(empty.get(),reopened.get(),std::size_t(w)*h*4),"empty Home survives restart");
}
int main(int argc, char** argv) {
    try {
        const std::string phase = argc==2 ? argv[1] : "";
        const bool gallery = phase=="exhibit" || phase=="withdraw" || phase=="withdrawn";
        require(phase=="baseline" || phase=="first" || phase=="return" || gallery,"phase");
        const auto root = fs::current_path()/(gallery ? "exhibition" : phase=="baseline" ? "baseline" : "data");
        require(fs::is_regular_file(root/".home-swatch-trial") &&
                std::getenv("EARTHCALL_DATA") && fs::equivalent(root,std::getenv("EARTHCALL_DATA")),
                "isolated data root");
        SaveSystem::setSaveRoot(root.string());
        auto& engine = Core::Engine::instance();
        require(engine.init(1,argv),"native Engine init");
        std::unique_ptr<OffscreenTarget> offscreen;
        if (std::getenv("EARTHCALL_TRIAL_OFFSCREEN")) {
            offscreen=std::make_unique<OffscreenTarget>();
            offscreen->start();
        }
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
        if (phase=="return" || gallery) report /= phase;
        lawSetValue(*recorder,PropertyPath::parse("recordCursor"),false);
        auto capture = [&](const char* name) {
            require(std::get<std::string>(read(*recorder,"mode"))=="viewport","viewport only");
            const auto folder = report/name;
            fs::create_directories(folder);
            require(lawSetValue(*recorder,PropertyPath::parse("outputPath"),folder.string())==
                    PropertyPath::PathResult::Ok,"snapshot folder");
            fs::path path;
            for (int frame=0; frame<24; ++frame) {
                if (frame%6==4)
                    require(lawSetValue(*recorder,PropertyPath::parse("snapshot"),true)==
                            PropertyPath::PathResult::Ok,"snapshot request");
                engine.tick(.016f);
                std::this_thread::sleep_for(std::chrono::milliseconds(25));
                if (frame%6==5) {
                    path = std::get<std::string>(read(*recorder,"lastSnapshotPath"));
                    if (fs::exists(path) && fs::equivalent(path.parent_path(),folder)) break;
                    std::cerr<<"Snapshot "<<name<<" "<<std::get<std::string>(read(*recorder,"status"))<<" "
                             <<std::get<std::string>(read(*recorder,"lastError"))<<" path="<<path<<std::endl;
                }
            }
            require(fs::exists(path) && fs::equivalent(path.parent_path(),folder),"new viewport image");
            fs::copy_file(path,report/(std::string(name)+".png"));
        };
        Trial app{mgr,laws,interaction,capture};
        if (gallery) {
            exhibitWalk(app,phase);
            if (phase=="withdrawn") compareHome(report.parent_path());
        } else if (phase=="baseline") {
            require(mgr.switchTo(mgr.findZoneIndex("BasicPixelChanger")),"baseline picker");
            ticks(app);
            click(app,50,426);
            auto& studio = mgr.active();
            require(read(object(studio,"material-color-picker"),"selectedColor")==
                    read(object(studio,"swatch-cobalt"),"swatchColor"),"baseline selection");
            capture("baseline");
        } else {
            useTools(app,phase=="return");
            if (phase=="first") {
                const fs::path base = report/"baseline.png";
                checkPickerPixels(report/"picker.png", glm::vec3(0.18f,0.38f,0.92f), &base);
            } else {
                checkPickerPixels(report/"picker.png", glm::vec3(0.96f,0.55f,0.10f), nullptr);
            }
        }
        offscreen.reset();
        engine.shutdown();
        std::cout<<"Native Home swatch passed "<<checks<<" checks\n";
    } catch (const std::exception& e) {
        std::cerr<<"Home swatch failed: "<<e.what()<<std::endl;
        return 1;
    }
}
