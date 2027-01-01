// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:47 PST
#include "home_exhibition_walk.hpp"
#include "Singularity/Core/CreationChannel.hpp"

namespace {
std::string quote(const std::string& value) {
    std::string out = "'";
    for (const auto c : value) out += c == '\'' ? "'\\''" : std::string(1, c);
    return out + "'";
}
void visit(const std::string& phase) {
    const bool returning = phase=="return" || phase=="tools-return";
    const bool tools = phase=="tools" || phase=="tools-return";
    TestSupport::BootedEngineHarness harness("Zach");
    Trial app{harness.zones, harness.lawManager, harness.interaction};
    TransferPolicy::instance().syncRegisterMemoryLaws(app.lawManager);
    require(harness.player.setPersonId(Identity::SingularId::parse(authorId)), "fixture identity");
    Universe::instance().bumpStructuralRevision();
    Universe::instance().setClock(0.0, 1.0 / 60.0);
    if (phase!="first" && phase!="return") {
        Singularity::Core::CreationChannel::syncRegister(app.lawManager);
        Singularity::Screen::ScreenChannel::syncRegister(app.lawManager);
        return tools ? useTools(app,returning) : exhibitWalk(app,phase);
    }
    require(app.zones.switchTo(app.zones.findZoneIndex("home-palette")), "palette");
    const char* first = returning ? "home-preview" : "home-picker";
    const char* second = returning ? "home-picker" : "home-preview";
    require(app.zones.mountZone(first) && app.zones.mountZone(second), "mount participants");
    auto& source = object(zone(app,"home-palette"), "home-swatch");
    auto& editor = object(zone(app,"home-picker"), "swatch-editor");
    auto& view = object(zone(app,"home-preview"), "swatch-view");
    ticks(app);
    auto path = PropertyPath::parse("ink");
    const glm::vec3 blue(0,0,1), gold(1,0.75,0);
    const auto expected = returning ? blue : glm::vec3(1);
    require(read(source,"ink")==PropertyValue(expected), "saved swatch");
    require(source.getPropertyCell("ink").valid() && source.getPropertyCell("ink")==editor.getPropertyCell("ink"),
            "authored Law joins independent cells");
    require(read(view,"ink")==PropertyValue(expected), "observer restored");
    for (auto id : {"wrong-end", "reversed"}) {
        auto& probe = object(zone(app,"home-picker"),id);
        require(app.lawManager.rete().hasRelationStateFact(&probe,"share-palette"),
                std::string("candidate fact present for ") + id);
        require(read(probe,"ink")==PropertyValue(glm::vec3(0)) &&
                !probe.getPropertyCell("ink").valid(), std::string("refuse invalid edge for ") + id);
    }
    require(path.setValue(view,PropertyValue(glm::vec3(0)))!=PropertyPath::PathResult::Ok,"weak refusal");
    require(read(source,"ink")==PropertyValue(expected),"refused write has no effect");
    const auto next = returning ? gold : blue;
    require(path.setValue(editor,PropertyValue(next))==PropertyPath::PathResult::Ok,"edit");
    ticks(app);
    require(read(source,"ink")==PropertyValue(next) && read(view,"ink")==PropertyValue(next),"live propagation");
    if (!returning) {
        Core::EventBus::instance().publish(ECA::Event{"swatch-sampled",&view,nullptr,std::time(nullptr)});
        ticks(app);
    }
    require(read(view,"sample")==PropertyValue(blue),"copy retains first color");
    for (auto id : {"home-palette","home-picker","home-preview"})
        require(app.zones.persistZone(app.zones.findZoneIndex(id)), "persist participant");
}
}
int main(int argc, char** argv) {
    try {
        if (argc==3) {
            const std::string phase(argv[1]);
            require(phase=="first" || phase=="return" || phase=="tools" || phase=="tools-return" ||
                    phase=="exhibit" || phase=="withdraw" || phase=="withdrawn" ||
                    phase=="missing" || phase=="reused" || phase=="replaced" || phase=="refresh",
                    "unknown trial phase");
            require(fs::is_regular_file(fs::path(argv[2])/".home-swatch-trial"),
                    "expected a disposable Home swatch root");
            SaveSystem::setSaveRoot(argv[2]);
            visit(phase);
            return 0;
        }
        require(argc==1, "run through scripts/home_swatch_trial.py");
        auto script = fs::path(__FILE__).parent_path().parent_path().parent_path()/"scripts/home_swatch_trial.py";
        return std::system(("python3 "+quote(script.string())+" "+quote(fs::absolute(argv[0]).string())).c_str())==0 ? 0 : 1;
    } catch (const std::exception& e) {
        std::cerr << e.what() << std::endl;
        return 1;
    }
}
