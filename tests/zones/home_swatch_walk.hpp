// Zach's digital Home. Isolated independent saves, using the Chess Study harness pattern.
// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-11 20:43 PST
#pragma once
#include "Singularity/Storage/Serialization/ZonesOfEarth/ZoneSerialization.hpp"
#include "Singularity/Core/EventBus.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "support/test_harness.hpp"

#include <cstdlib>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <stdexcept>

namespace {
namespace fs = std::filesystem;
constexpr auto authorId = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga";
int checks = 0;
void require(bool condition, const std::string& message) {
    ++checks;
    if (!condition) throw std::runtime_error(message);
}
struct Trial {
    ZoneManager& zones;
    LawManager& lawManager;
    Singularity::Input::InteractionChannel* interaction;
    std::function<void(const char*)> capture = [](const char*) {};
};
Zone& zone(Trial& app, const char* id) {
    const auto index = app.zones.findZoneIndex(id);
    require(index < app.zones.zones().size(), std::string("Zone exists: ") + id);
    return *app.zones.zones()[index];
}
Object& object(Zone& zone, const std::string& id) {
    for (const auto& candidate : zone.getOwnedObjects()) {
        if (candidate && candidate->getIdentifier() == id) return *candidate;
    }
    throw std::runtime_error("Missing Object " + id);
}
PropertyValue read(Singular& subject, const std::string& path) {
    PropertyValue value;
    require(PropertyPath::parse(path).getValue(subject, value) == PropertyPath::PathResult::Ok,
            "read " + subject.getIdentifier() + "." + path);
    return value;
}

void ticks(Trial& app) {
    for (int i=0; i<4; ++i) app.lawManager.tick();
}

// Match InteractionChannel::step's active presentation, including every
// competing hit. No test event or Property write performs a tool action.
void click(Trial& app, float x, float y, bool captured=false) {
    require(app.interaction != nullptr, "interaction");
    for (bool held : {false,true,true,false}) {
        Singularity::Input::InteractionChannel::Sense sense;
        sense.windowWidth=1280;
        sense.windowHeight=720;
        sense.pointerX=x;
        sense.pointerY=y;
        sense.left=held;
        sense.uiCaptured=captured;
        app.interaction->pointerLocked=false;
        std::vector<Object*> reachable;
        for (auto& obj : app.zones.active().objects())
            if (obj) reachable.push_back(obj.get());
        app.interaction->observePending(sense,reachable);
        ticks(app);
    }
}

void useTools(Trial& app, bool returning) {
    auto& source = object(zone(app,"home-palette"), "home-swatch");
    auto& studio = zone(app,"BasicPixelChanger");
    require(app.zones.switchTo(app.zones.findZoneIndex("BasicPixelChanger")), "picker");
    ticks(app);
    auto& picker = object(studio,"material-color-picker");
    auto& target = object(studio,"material-color-target");
    auto& button = object(studio,"home-share-ink");
    auto& shareChip = object(studio,"home-share-chip");
    auto previewMat = materials.get(picker.materialId());
    auto targetMat = materials.get(target.materialId());
    require(previewMat != nullptr && targetMat != nullptr, "picker preview and target materials resolved");
    const auto before = read(source,"ink");
    const auto cobalt = read(object(studio,"swatch-cobalt"),"swatchColor");
    const auto amber = read(object(studio,"swatch-amber"),"swatchColor");
    const auto chosen = returning ? amber : cobalt;
    auto nearVec = [](const PropertyValue& a, const PropertyValue& b) {
        const auto va = std::get<glm::vec3>(a), vb = std::get<glm::vec3>(b);
        return glm::length(va - vb) < 1e-4f;
    };
    if (returning) {
        require(before==cobalt, "published ink survives restart");
        require(nearVec(PropertyValue(previewMat->baseColor), cobalt), "preview material survives restart");
    }
    require(before!=chosen, "published ink must change");
    click(app,50,returning ? 348 : 426);
    require(read(picker,"selectedColor")==chosen,"picker swatch selected");
    require(nearVec(PropertyValue(previewMat->baseColor), chosen), "preview material tracks local choice");
    require(nearVec(PropertyValue(targetMat->baseColor), chosen), "target material tracks local choice");
    require(read(source,"ink")==before, "choosing locally does not publish");
    require(read(shareChip,"color")==before, "share chip stays at prior ink until Share");
    click(app,75,622,true);
    require(read(source,"ink")==before,"captured press cannot publish");
    click(app,75,622);
    require(read(source,"ink")==chosen,"Share ink publishes");
    require(read(shareChip,"color")==chosen,"share chip updates after Share");
    app.capture("picker");
    require(source.getPropertyCell("ink").valid() &&
            source.getPropertyCell("ink")==button.getPropertyCell("ink"),"live editing cell");
    require(app.zones.persistZone(app.zones.findZoneIndex("home-palette")), "save Home color");
    require(app.zones.persistZone(app.zones.findZoneIndex("BasicPixelChanger")), "save studio preview");

    require(app.zones.switchTo(app.zones.findZoneIndex("ShapeGarden")), "garden");
    ticks(app);
    auto& garden = zone(app,"ShapeGarden");
    auto& preview = object(garden,"home-apply-ink");
    auto& applyChip = object(garden,"home-apply-chip");
    auto& forgeChip = object(garden,"home-forge-chip");
    require(read(preview,"ink")==chosen, "Garden observes palette");
    require(read(applyChip,"color")==chosen, "Apply chip shows Home ink");
    const auto initial = read(garden,"forge.color");
    require(initial!=chosen, "Apply must change Garden");
    require(read(forgeChip,"color")==initial, "Forge chip shows active Garden ink before Apply");
    click(app,370,40,true);
    require(read(garden,"forge.color")==initial, "captured press cannot apply");
    click(app,370,40);
    require(read(garden,"forge.color")==chosen, "Apply Home ink");
    require(read(forgeChip,"color")==chosen, "Forge chip updates after Apply");
    app.capture("applied");
    const auto identityFile = SaveSystem::rootPath() / "first-solid-id.txt";
    std::string originalId;
    if (returning) {
        std::ifstream in(identityFile);
        std::getline(in,originalId);
        require(!originalId.empty() && read(object(garden,originalId),"color")==cobalt,
                "original identity and paint before second creation");
    }
    // Observe the existing Create edge only for this operation. Never infer
    // its result from world order, object numbering or the latest selection.
    std::vector<std::pair<std::string,Singular*>> births;
    auto& bus = Core::EventBus::instance();
    const auto subscription = bus.subscribe<ECA::Event>([&](const ECA::Event& e) {
        if (e.type=="object-created" && e.subject && e.subject->hasDynamicProperty("shapeGardenGenerated"))
            births.emplace_back(e.subject->getIdentifier(),e.subject);
    });
    try { click(app,128,590); }
    catch (...) { bus.unsubscribe(subscription); throw; }
    bus.unsubscribe(subscription);
    require(births.size()==1,"one completed Garden birth per Create press");
    const auto& [bornId, born] = births.front();
    require(&object(garden,bornId)==born && bornId!=originalId,
            "the newborn belongs to the intended Garden");
    app.capture("created");
    std::set<std::string> solids;
    for (const auto& obj : garden.getOwnedObjects()) {
        if (!obj || !obj->hasDynamicProperty("shapeGardenGenerated")) continue;
        const auto id = obj->getIdentifier();
        require(!id.empty() && solids.insert(id).second,"distinct solid identity");
        require(read(*obj,"color")== (id==originalId ? cobalt : chosen),"solid retains paint");
    }
    require(solids.size()==(returning ? 2 : 1), "one creation per press");
    if (!returning) {
        std::ofstream out(identityFile);
        require(bool(out << bornId << std::flush),"record the verified birth");
    }
    else require(solids.count(originalId)==1, "original still present");
    require(app.zones.persistZone(app.zones.findZoneIndex("ShapeGarden")), "save Garden");
}

} // namespace
