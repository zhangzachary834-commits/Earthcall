// Zach's first one-work Home. Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-12 19:51 PST
#pragma once
#include "home_swatch_walk.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"

namespace {
// Desktop navigation is still a First Mover act. Observe the authored request,
// finish the input frame, then exercise the existing console operations. This
// witness is deliberately not a production event-to-save permission grant.
void requestVisit(Trial& app, Object& button, float x, float y, Zone& expected, bool save,
                  bool refuse=false, const std::function<void()>& beforeSwitch={}) {
    auto& bus = Core::EventBus::instance();
    std::vector<std::pair<Singular*,Singular*>> requests;
    const auto type = save ? "save-and-return-requested" : "presentation-requested";
    const auto sub = bus.subscribe<ECA::Event>([&](const ECA::Event& event) {
        if (event.type==type) requests.emplace_back(event.subject,event.object);
    });
    try { click(app,x,y); }
    catch (...) { bus.unsubscribe(sub); throw; }
    bus.unsubscribe(sub);
    if (refuse) {
        require(requests.empty(),"withdrawn or unavailable exhibit does not open");
        return;
    }
    require(requests.size()==1 && requests[0].first==&button && requests[0].second==&expected,
            std::string("one exact request from ")+button.getIdentifier());
    const auto destination = app.zones.findZoneIndex(requests[0].second->getIdentifier());
    if (save) require(app.zones.persistZone(app.zones.currentIndex()),"save original before leaving");
    if (beforeSwitch) beforeSwitch();
    require(app.zones.switchTo(destination) && &app.zones.active()==&expected,"presentation changed");
    ticks(app);
}

void exhibitWalk(Trial& app, const std::string& phase) {
    auto& home = zone(app,"SwatchHouse");
    require(home.isHome() && app.zones.switchTo(app.zones.findZoneIndex("SwatchHouse")),"open trial Home");
    ticks(app);
    auto& open = object(home,"gallery-open");
    auto& display = object(home,"gallery-form");
    const auto id = std::get<std::string>(read(open,"original"));
    auto& garden = zone(app,"ShapeGarden");
    if (phase=="missing" || phase=="reused") {
        if (phase=="reused") require(!object(garden,id).hasDynamicProperty("gallery.selection"),
                                     "same identifier without selection marker");
        else require(garden.objects().empty(),"empty workshop");
        require(read(open,"listed")==PropertyValue(true) && !id.empty(),"recoverable link retained");
        require(read(display,"field.expr")==PropertyValue(std::string("1")) &&
                read(open,"displayName")==PropertyValue(std::string("Unavailable")),"stale surface hidden");
        requestVisit(app,open,500,614,garden,false,true);
        return;
    }
    auto& original = object(garden,id);
    const auto position = read(original,"position");
    const auto cobalt = read(object(zone(app,"BasicPixelChanger"),"swatch-cobalt"),"swatchColor");
    const auto amber = read(object(zone(app,"BasicPixelChanger"),"swatch-amber"),"swatchColor");
    const PropertyValue rose(glm::vec3(.92f,.30f,.48f));
    const auto expected = phase=="exhibit" ? cobalt : rose;
    require(read(original,"color")==expected,"original paint across reopen");
    require(&original!=&display && !app.lawManager.find("shape-garden-law-0"),"passive Home view");
    auto checkOthers = [&] {
        int others=0;
        for (const auto& o : garden.getOwnedObjects()) {
            if (!o || !o->hasDynamicProperty("shapeGardenGenerated") || o.get()==&original) continue;
            ++others;
            require(read(*o,"color")==amber,"unrelated solid unchanged");
        }
        require(others==1 && read(original,"position")==position,"both originals retained in place");
        for (const auto& o : home.objects())
            require(o && o->getIdentifier()!=id && !o->hasDynamicProperty("shapeGardenGenerated"),
                    "no second Garden definition at Home");
    };
    auto checkDisplay = [&] {
        require(read(display,"field.expr")==read(original,"field.expr") && display.hasField(),"derived field");
        require(read(display,"field.extent")==read(original,"field.extent"),"derived extent");
        require(read(display,"color")==read(original,"color"),"derived color");
        require(read(display,"material")!=read(original,"material"),"local Material");
        require(read(display,"position")==PropertyValue(glm::vec3(0,1,0)),"local placement");
        require(!app.lawManager.find("gallery-repaint"),"workshop dormant");
        checkOthers();
    };
    checkOthers();
    if (phase!="withdrawn") checkDisplay();
    if (phase=="refresh") {
        // An independent writer edits the source on successive ticks while
        // Garden is dormant. Re-entering the Home must not be necessary.
        for (const auto& ink : {cobalt,rose}) {
            require(PropertyPath::parse("color").setValue(original,ink)==PropertyPath::PathResult::Ok,
                    "independent source mutation");
            app.lawManager.tick();
            checkDisplay();
        }
        return;
    }
    if (phase=="replaced") {
        requestVisit(app,open,500,614,garden,false);
        auto* screen = Singularity::Screen::ScreenChannel::find(app.lawManager);
        require(screen!=nullptr,"screen channel");
        const std::string replacement="@other.panel";
        requestVisit(app,object(garden,"gallery-back"),810,46,home,true,false,[&] {
            require(screen->setDynamicProperty("output.colorPath",replacement),"another writer intervenes");
        });
        require(read(*screen,"output.colorPath")==PropertyValue(replacement) &&
                read(*screen,"output.opacityPath")==PropertyValue(std::string("@ShapeGarden.forge.opacity")),
                "mismatched pair left untouched");
        require(read(open,"returning")==PropertyValue(false),"stale return consumed");
        return;
    }
    if (phase=="exhibit") {
        app.capture("home");
        click(app,500,614,true);
        require(read(open,"editing")==PropertyValue(false),"captured open refused");
        requestVisit(app,open,500,614,garden,false);
        require(&object(garden,id)==&original && read(open,"editing")==PropertyValue(true),
                "reopen exact original");
        click(app,222,534);
        require(read(garden,"forge.color")==rose,"Garden preset selected");
        click(app,580,46,true);
        require(read(original,"color")==cobalt,"captured repaint refused");
        click(app,580,46);
        require(read(original,"color")==rose,"edit original through Garden");
        checkOthers();
        app.capture("edited");
        auto* screen = Singularity::Screen::ScreenChannel::find(app.lawManager);
        require(screen && read(*screen,"output.colorPath")==PropertyValue(std::string("@ShapeGarden.forge.panel"))
                && read(*screen,"output.opacityPath")==PropertyValue(std::string("@ShapeGarden.forge.opacity")),
                "Garden owns both sidebar bindings");
        requestVisit(app,object(garden,"gallery-back"),810,46,home,true);
        require(!screen->hasDynamicProperty("output.colorPath") &&
                !screen->hasDynamicProperty("output.opacityPath"),"Garden sidebar released");
        require(read(open,"editing")==PropertyValue(false),"editing ended");
        checkDisplay();
        app.capture("updated");
    } else {
        if (phase=="withdraw") {
            click(app,770,614,true);
            require(read(open,"listed")==PropertyValue(true),"captured removal refused");
            click(app,770,614);
        }
        require(read(open,"listed")==PropertyValue(false),"withdrawal retained");
        require(read(display,"field.expr")==PropertyValue(std::string("1")),"no visible surface");
        requestVisit(app,open,500,614,garden,false,true);
        require(read(original,"color")==rose,"withdrawal preserves the edited original");
        checkOthers();
        app.capture("empty");
    }
    require(app.zones.persistZone(app.zones.findZoneIndex("SwatchHouse")),"save Home");
    const auto saved = SaveSystem::readHomeIdentity("SwatchHouse");
    for (const auto& row : saved.at("world").at("objects"))
        require(row.at("objectID")!=id,"Home cannot serialize the source");
}
} // namespace
