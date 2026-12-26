// Pass 4A + 4B witness: Living Instrument optional shared ink & durable Pixel Atelier.
// Antigravity / Gemini 4 Hydrogen / session 70a22166-cb42-458f-8eb5-b20dcddbadc7 / 2026-12-13
#include "Singularity/Core/EventBus.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "Singularity/Storage/Serialization/Person/PersonSerialization.hpp"
#include "Singularity/TransferPolicy.hpp"
#include "Relation/Relation.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Law.hpp"
#include "support/test_harness.hpp"

#include <chrono>
#include <cmath>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
namespace fs = std::filesystem;
constexpr auto kAuthorId = "did:earthcall:dmvokvvtp4jwmhhkyzv23xanzyukspdv5aykm7okru3mdidyncga";
int checks = 0;

void require(bool ok, const std::string& msg) {
    ++checks;
    if (!ok) throw std::runtime_error(msg);
}

std::string quote(const std::string& v) {
    std::string out = "'";
    for (char c : v) out += c == '\'' ? "'\\''" : std::string(1, c);
    return out + "'";
}

bool near(double a, double b, double eps = 1e-4) { return std::abs(a - b) <= eps; }

Zone& zone(TestSupport::BootedEngineHarness& app, const char* id) {
    const auto idx = app.zones.findZoneIndex(id);
    require(idx < app.zones.zones().size(), std::string("Zone exists: ") + id);
    return *app.zones.zones()[idx];
}

Object& object(Zone& z, const std::string& id) {
    for (const auto& o : z.getOwnedObjects()) {
        if (o && o->getIdentifier() == id) return *o;
    }
    throw std::runtime_error("Missing Object: " + id);
}

PropertyValue read(Singular& s, const std::string& path) {
    PropertyValue v;
    require(PropertyPath::parse(path).getValue(s, v) == PropertyPath::PathResult::Ok,
            "read " + s.getIdentifier() + "." + path);
    return v;
}

double num(Singular& s, const std::string& path) {
    double v = 0.0;
    require(propertyValueToNumber(read(s, path), v), "numeric " + path);
    return v;
}

bool flag(Singular& s, const std::string& path) {
    auto v = read(s, path);
    if (auto* b = std::get_if<bool>(&v)) return *b;
    double n = 0.0;
    require(propertyValueToNumber(v, n), "bool " + path);
    return n != 0.0;
}

std::string str(Singular& s, const std::string& path) {
    return std::get<std::string>(read(s, path));
}

glm::vec3 vec(Singular& s, const std::string& path) {
    return std::get<glm::vec3>(read(s, path));
}

void ticks(TestSupport::BootedEngineHarness& app, double dt = 0.05, int n = 4) {
    static double t = 10.0;
    for (int i = 0; i < n; ++i) {
        t += dt;
        Universe::instance().setClock(t, dt);
        app.lawManager.tick();
    }
}

void setupApp(TestSupport::BootedEngineHarness& app) {
    TransferPolicy::instance().syncRegisterMemoryLaws(app.lawManager);
    Singularity::Screen::ScreenChannel::syncRegister(app.lawManager);
    require(app.player.setPersonId(Identity::SingularId::parse(kAuthorId)), "author DID attached");
    Universe::instance().bumpStructuralRevision();
    Universe::instance().setClock(10.0, 1.0 / 60.0);
}

std::vector<Object*> strokeSegments(Zone& z) {
    std::vector<Object*> out;
    for (const auto& o : z.getOwnedObjects()) {
        if (!o) continue;
        PropertyValue name;
        if (o->getDynamicProperty("displayName", name) && name == PropertyValue(std::string("Stroke"))) {
            out.push_back(o.get());
        }
    }
    return out;
}

void drawStrokeStep(TestSupport::BootedEngineHarness& app, Object&, const glm::vec3& pt) {
    require(app.interaction != nullptr, "interaction channel exists");
    app.interaction->pointerWorld = pt;
    app.interaction->leftDown = true;
    app.interaction->dragging = true;
    app.interaction->dragX = 8.0;
    ticks(app, 0.05, 5);
}

void endStroke(TestSupport::BootedEngineHarness& app, Object&) {
    app.interaction->leftDown = false;
    app.interaction->dragging = false;
    app.interaction->dragX = 0.0;
    ticks(app, 0.05, 3);
}

void exerciseLivingInstrument() {
    struct Cleanup {
        ~Cleanup() {
            TransferPolicy::instance().clearPolicyRules();
            registerAudioSink(nullptr);
            registerWorldReading("@world.pointerOver", nullptr);
        }
    } cleanup;

    TestSupport::BootedEngineHarness app("Zach");
    setupApp(app);
    registerWorldReading("@world.pointerOver", [](Singular& subject, PropertyValue& out) {
        out = PropertyValue(subject.getIdentifier() == "studio.easel.canvas");
        return true;
    });

    std::vector<double> soundedHz;
    registerAudioSink([&](Singular&, double freq, double, const std::string&, std::string&) {
        soundedHz.push_back(freq);
        return true;
    });

    require(app.zones.switchTo(app.zones.findZoneIndex("SynthesisStudio.LivingInstrument")),
            "enter LivingInstrument");
    ticks(app);

    auto& studioZone = zone(app, "SynthesisStudio.LivingInstrument");
    auto& state = object(studioZone, "state.studio");
    auto& easel = object(studioZone, "studio.easel.canvas");
    auto& toggleBtn = object(studioZone, "home-studio-ink");
    auto& chip = object(studioZone, "home-studio-chip");
    auto& soundToggle = object(studioZone, "hud.living.sound-ink");
    auto& solarBtn = object(studioZone, "hud.resonance.ink.solar");
    auto& tidalBtn = object(studioZone, "hud.resonance.ink.tidal");
    auto& padC5 = object(studioZone, "hud.pad.c5");
    auto& padE5 = object(studioZone, "hud.pad.e5");
    auto& caption = object(studioZone, "hud.resonance.ink-caption");
    auto& swatch = object(zone(app, "home-palette"), "home-swatch");

    require(!flag(state, "homeInkLinked"), "starts unlinked from shared Home ink");
    require(str(toggleBtn, "controlLabel") == "HOME INK: OFF", "button stays clear when unlinked");
    easel.setDynamicProperty("pointerOver", false);
    state.setDynamicProperty("drawMode", true);

    // 1. Local palette works & Home stays unlinked.
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &tidalBtn, nullptr, std::time(nullptr)});
    ticks(app);
    require(!flag(state, "homeInkLinked"), "tidal keeps homeInk unlinked");
    require(str(caption, "label2D") == "INK / TIDAL", "local palette tidal sets caption");

    // 2. Note-first ordering: enable sound ink, play C5, verify audio + C5 pigment, draw stroke #1.
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &soundToggle, nullptr, std::time(nullptr)});
    ticks(app);
    require(flag(state, "soundInk"), "soundInk toggled ON");
    const size_t soundsBeforeC5 = soundedHz.size();
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &padC5, nullptr, std::time(nullptr)});
    ticks(app);
    require(soundedHz.size() > soundsBeforeC5 && near(soundedHz.back(), 523.25, 0.1),
            "note-first C5 reaches PlayAudio sink");
    require(near(num(state, "inkR"), 0.91) && near(num(state, "inkG"), 0.28) && near(num(state, "inkB"), 0.37),
            "note-first C5 drives drawing ink");

    drawStrokeStep(app, easel, {0.2f, 0.0f, 0.0f});
    endStroke(app, easel);
    auto segs1 = strokeSegments(studioZone);
    require(segs1.size() == 1, "note-first stroke #1 spawned");
    const glm::vec3 noteStrokeColor = vec(*segs1[0], "color");
    require(near(noteStrokeColor.r, 0.91) && near(noteStrokeColor.g, 0.28) && near(noteStrokeColor.b, 0.37),
            "stroke #1 has note C5 color");

    // 3. Shared Home swatch changes while unlinked -> studio stays untouched; chip previews waiting swatch.
    require(PropertyPath::parse("ink").setValue(swatch, PropertyValue(glm::vec3(0.18f, 0.38f, 0.92f))) ==
                PropertyPath::PathResult::Ok,
            "Home swatch set to cobalt");
    ticks(app);
    require(near(num(state, "inkR"), 0.91) && near(vec(chip, "color").b, 0.92),
            "unlinked ink stays unchanged while Home chip mirrors cobalt");

    // 4. Enable HOME INK, sample one coherent RGB per stroke, change swatch mid-drag, preserve old strokes.
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &toggleBtn, nullptr, std::time(nullptr)});
    ticks(app);
    require(flag(state, "homeInkLinked") && str(toggleBtn, "controlLabel") == "HOME INK: ON",
            "HOME INK toggle turns link ON");
    drawStrokeStep(app, easel, {0.4f, 0.0f, 0.0f});
    auto segs2 = strokeSegments(studioZone);
    require(segs2.size() == 2, "shared Home stroke #2 spawned cleanly");
    const glm::vec3 cobaltSeg = vec(*segs2.back(), "color");
    require(near(cobaltSeg.r, 0.18) && near(cobaltSeg.g, 0.38) && near(cobaltSeg.b, 0.92),
            "stroke #2 uses coherent sampled cobalt");
    require(vec(*segs1[0], "color") == noteStrokeColor, "old stroke #1 keeps note C5 color");

    // Change Home swatch mid-drag -> current stroke keeps its sampled cobalt until pointer release.
    require(PropertyPath::parse("ink").setValue(swatch, PropertyValue(glm::vec3(0.96f, 0.55f, 0.10f))) ==
                PropertyPath::PathResult::Ok,
            "Home swatch changes mid-stroke to amber");
    drawStrokeStep(app, easel, {0.6f, 0.0f, 0.0f});
    auto segsMid = strokeSegments(studioZone);
    require(segsMid.size() == 3, "mid-drag segment #3 spawned");
    const glm::vec3 midCol = vec(*segsMid.back(), "color");
    require(near(midCol.r, 0.18) && near(midCol.b, 0.92),
            "single stroke keeps one coherent RGB sample across drag");
    endStroke(app, easel);

    // 5. Leave shared ink explicitly for a local palette (SOLAR).
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &solarBtn, nullptr, std::time(nullptr)});
    ticks(app);
    require(!flag(state, "homeInkLinked") && str(toggleBtn, "controlLabel") == "HOME INK: OFF",
            "local palette leaves shared Home ink cleanly");
    require(near(num(state, "inkR"), 1.0) && near(num(state, "inkG"), 0.85) && near(num(state, "inkB"), 0.15),
            "SOLAR local ink applies cleanly");

    // 6. Paint-first -> note ordering & sound path alive.
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &toggleBtn, nullptr, std::time(nullptr)});
    ticks(app);
    drawStrokeStep(app, easel, {0.8f, 0.0f, 0.0f});
    endStroke(app, easel);
    auto segs3 = strokeSegments(studioZone);
    require(segs3.size() == 4 && near(vec(*segs3.back(), "color").r, 0.96) && near(vec(*segs3.back(), "color").g, 0.55),
            "paint-first next stroke samples coherent amber");
    const size_t soundsBeforeE5 = soundedHz.size();
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &padE5, nullptr, std::time(nullptr)});
    ticks(app);
    require(soundedHz.size() > soundsBeforeE5 && near(soundedHz.back(), 659.25, 0.1),
            "paint-first E5 still drives audio sink");
    require(!flag(state, "homeInkLinked") && near(num(state, "inkR"), 0.92) && near(num(state, "inkG"), 0.79),
            "paint-first E5 transitions cleanly to note pigment");

    // 7. TransferPolicy denies writing one component (inkG): no mixed RGB, explicit rollback & clean denial.
    require(PropertyPath::parse("ink").setValue(swatch, PropertyValue(glm::vec3(0.62f, 0.22f, 0.88f))) ==
                PropertyPath::PathResult::Ok,
            "Home swatch set to violet for partial-denial test");
    Core::EventBus::instance().publish(ECA::Event{"control-activated", &toggleBtn, nullptr, std::time(nullptr)});
    ticks(app);
    auto inkGCell = state.getPropertyCell("inkG");
    if (!inkGCell.valid()) {
        inkGCell = PropertyCellTable::instance().allocateCell(
            read(state, "inkG"), CellOwnershipMode::Unique, &state, Earthcall::StringInterner::intern("inkG"));
        state.bindPropertyCell("inkG", inkGCell, CellOwnershipMode::Unique);
    }
    Law denyLaw("deny-inkG-law");
    denyLaw.addAuthor(app.player);
    denyLaw.grantAuthority(10);
    PolicyRule denyRule;
    denyRule.cellId = inkGCell;
    denyRule.op = AccessOp::Write;
    denyRule.allow = false;
    denyRule.governingLaw = &denyLaw;
    TransferPolicy::instance().addPolicyRule(denyRule);

    const size_t strokesBeforeDeny = strokeSegments(studioZone).size();
    drawStrokeStep(app, easel, {1.0f, 0.0f, 0.0f});
    require(strokeSegments(studioZone).size() == strokesBeforeDeny,
            "denied component spawns ZERO mixed-color stroke segments");
    require(near(num(state, "inkR"), 0.92) && near(num(state, "inkG"), 0.79) && near(num(state, "inkB"), 0.34),
            "state.studio rolls back atomically to prior coherent E5 ink instead of mixed (0.62, 0.79, 0.88)");
    require(!flag(state, "homeInkLinked") && str(caption, "label2D") == "INK / HOME DENIED",
            "denied component unlinks and surfaces INK / HOME DENIED");
    endStroke(app, easel);
    TransferPolicy::instance().clearPolicyRules();
    std::cout << checks << " Living Instrument Pass 4A checks passed\n";
}

// ---------------------------------------------------------------------------
// Pass 4B: Durable Pixel Atelier on an Object + artwork-only Home display
// ---------------------------------------------------------------------------

glm::vec3 evalField(const PropertyValue& fieldVal, double u, double v) {
    require(std::holds_alternative<std::shared_ptr<OntoMath::VectorField>>(fieldVal), "VectorField present");
    const auto& vf = std::get<std::shared_ptr<OntoMath::VectorField>>(fieldVal);
    require(vf != nullptr, "VectorField non-null");
    auto out = vf->astDefinition.evaluate({{"u", u}, {"v", v}});
    require(out && std::holds_alternative<glm::vec3>(*out), "VectorField evaluates to vec3");
    return std::get<glm::vec3>(*out);
}

void atelierPoint(TestSupport::BootedEngineHarness& app, double u, double v, bool held) {
    Singularity::Input::InteractionChannel::Sense sense;
    sense.windowWidth = 1000.0;
    sense.windowHeight = 500.0;
    sense.pointerX = u * 1000.0;
    sense.pointerY = v * 500.0;
    sense.left = held;
    sense.uiCaptured = false;
    app.interaction->pointerLocked = false;
    app.interaction->observePending(sense, {});
    ticks(app, 0.02, 3);
}

void atelierClick(TestSupport::BootedEngineHarness& app, double u, double v) {
    atelierPoint(app, u, v, false);
    atelierPoint(app, u, v, true);
    atelierPoint(app, u, v, false);
}

void exerciseAtelierSave(const fs::path& root) {
    TestSupport::BootedEngineHarness app("Zach");
    setupApp(app);

    // 1. Contrast Person custody: Person dynamic properties do NOT persist via personToJson/personFromJson.
    app.player.setDynamicProperty("atelier.volatile", PropertyValue(glm::vec3(0.4f, 0.5f, 0.6f)));
    const auto personSnapshot = personToJson(app.player);
    std::ofstream(root / "person_zach.json") << personSnapshot.dump(2);

    // 2. Durable Object custody in PixelAtelier.
    require(app.zones.switchTo(app.zones.findZoneIndex("PixelAtelier")), "enter PixelAtelier");
    ticks(app);
    auto& atelier = zone(app, "PixelAtelier");
    auto& artwork = object(atelier, "atelier-artwork");
    auto* screen = Singularity::Screen::ScreenChannel::find(app.lawManager);
    require(screen && str(*screen, "output.colorPath") == "@PixelAtelier.atelier-artwork.canvas",
            "PixelAtelier attaches artwork canvas cleanly");

    // Paint pixel (2, 3) with default gold (1.0, 0.84, 0.0), test Undo/Redo, pick swatch 6 teal, paint (5, 4).
    const double u23 = 0.18 + 0.62 * (2.5 / 16.0);
    const double v23 = 0.12 + 0.76 * (3.5 / 16.0);
    atelierPoint(app, u23, v23, false);
    atelierPoint(app, u23, v23, true);
    atelierPoint(app, u23, v23, false);
    auto c23 = evalField(read(artwork, "canvas"), u23, v23);
    require(near(c23.r, 1.0) && near(c23.g, 0.84) && near(c23.b, 0.0), "pixel (2,3) painted gold");

    atelierClick(app, 0.89, 0.20); // Undo
    c23 = evalField(read(artwork, "canvas"), u23, v23);
    require(near(c23.r, 1.0) && near(c23.g, 1.0) && near(c23.b, 1.0), "authored undo restores (2,3)");

    atelierClick(app, 0.89, 0.33); // Redo
    c23 = evalField(read(artwork, "canvas"), u23, v23);
    require(near(c23.r, 1.0) && near(c23.g, 0.84) && near(c23.b, 0.0), "authored redo restores (2,3)");

    // Select palette ink 6 (0, 0.8, 0.85) at u=0.08, v=0.12 + 6*0.059 + 0.02
    atelierClick(app, 0.08, 0.12 + 6 * 0.059 + 0.02);
    const double u54 = 0.18 + 0.62 * (5.5 / 16.0);
    const double v54 = 0.12 + 0.76 * (4.5 / 16.0);
    atelierClick(app, u54, v54);
    auto c54 = evalField(read(artwork, "canvas"), u54, v54);
    require(near(c54.r, 0.0) && near(c54.g, 0.8) && near(c54.b, 0.85), "pixel (5,4) painted teal");

    require(app.zones.persistZone(app.zones.findZoneIndex("PixelAtelier")), "persist PixelAtelier");
    std::cout << checks << " Atelier save phase checks passed\n";
}

void exerciseAtelierReopen(const fs::path& root) {
    TestSupport::BootedEngineHarness app("Zach");
    setupApp(app);

    // 1. Verify Person custody loses dynamic atelier property on restart.
    Person reloadedPerson(Soul("Zach"), Body("humanoid", "default"), "default");
    personFromJson(SaveSystem::readSaveData((root / "person_zach.json").string()), reloadedPerson);
    PropertyValue dropped;
    require(!reloadedPerson.getDynamicProperty("atelier.volatile", dropped),
            "Person serialization drops dynamic atelier property across restart");

    // 2. Reopen PixelAtelier from disk -> artwork survives, change one more pixel (7, 6).
    require(app.zones.switchTo(app.zones.findZoneIndex("PixelAtelier")), "reopen PixelAtelier");
    ticks(app);
    auto& artwork = object(zone(app, "PixelAtelier"), "atelier-artwork");
    const double u23 = 0.18 + 0.62 * (2.5 / 16.0);
    const double v23 = 0.12 + 0.76 * (3.5 / 16.0);
    const double u54 = 0.18 + 0.62 * (5.5 / 16.0);
    const double v54 = 0.12 + 0.76 * (4.5 / 16.0);
    auto c23 = evalField(read(artwork, "canvas"), u23, v23);
    auto c54 = evalField(read(artwork, "canvas"), u54, v54);
    require(near(c23.r, 1.0) && near(c23.g, 0.84) && near(c54.b, 0.85),
            "saved 16x16 artwork survives fresh-process restart");

    // Pick palette ink 2 coral (1.0, 0.25, 0.35) and change pixel (7, 6).
    atelierClick(app, 0.08, 0.12 + 2 * 0.059 + 0.02);
    const double u76 = 0.18 + 0.62 * (7.5 / 16.0);
    const double v76 = 0.12 + 0.76 * (6.5 / 16.0);
    atelierClick(app, u76, v76);
    auto c76 = evalField(read(artwork, "canvas"), u76, v76);
    require(near(c76.r, 1.0) && near(c76.g, 0.25) && near(c76.b, 0.35),
            "reopened pattern accepts pixel (7,6) edit cleanly");

    require(app.zones.persistZone(app.zones.findZoneIndex("PixelAtelier")), "persist updated PixelAtelier");
    std::cout << checks << " Atelier reopen+edit checks passed\n";
}

// Codex / GPT-6.3 Astra / 01a1fc29-5539-7f12-bc32-783dde165cfc / 2026-12-14
// No Atelier names or UI. Keep the same compiled Law through every edge change.
void exerciseParticipants() {
    using Result = PropertyPath::PathResult;
    Object display, left, right, twin;
    display.setObjectID("dial");
    display.setDynamicProperty("shown", -1.0);
    for (auto* o : {&left, &right, &twin}) o->setObjectID("meter");
    left.setDynamicProperty("reading", 12.0);
    right.setDynamicProperty("reading", 34.0);
    twin.setDynamicProperty("reading", 56.0);
    Zone a("north", "default"), b("south", "default"), outside("offline", "default");
    a.addToFormation(&left);
    b.addToFormation(&right);
    outside.addToFormation(&twin);
    Relation link("measures", display, a, true), other("measures", display, b, true);
    Relation reverse("measures", a, display, true), symmetric("measures", display, b, false);
    Relation replaced("superseded-by", link, other, true);
    auto& world = Universe::instance();
    world.setActiveZones({&a, &b});
    std::vector<Relation*> edges;
    world.setRelationProvider([&](std::vector<Relation*>& out) { out = edges; });
    const std::string source = "@viaZone(measures).meter.reading";
    const auto spec = ActionNode::weakCell("shown", source).toJson();
    Law observe("observe-reading");
    observe.addAuthor(display);
    observe.setActionModel(ActionNode::fromJson(spec));
    auto apply = [&](bool expected, const std::string& label) {
        require(observe.applyTo(display) == Law::ApplicationResult::Applied, label + " applied");
        const auto& record = observe.applicationLog().back();
        require(!record.trace.nodes.empty() && record.changedSomething() == expected, label);
    };
    edges = {&reverse, &symmetric};
    apply(false, "only directed outgoing edges qualify");
    edges = {&link, &other};
    apply(false, "two candidates refuse");
    edges = {&link};
    link.bind(&display, &outside);
    apply(false, "unloaded Zone refuses");
    link.bind(&display, &right);
    apply(false, "member is not a Zone");
    link.bind(&display, &a);
    link.forgetEndpoint(&a);
    apply(false, "remembered name alone refuses");
    link.bind(&display, &a);
    left.setObjectID("changed");
    apply(false, "no fallback to south's meter");
    left.setObjectID("meter");
    require(!display.hasPropertyCell("shown") && !left.hasPropertyCell("reading") &&
            !right.hasPropertyCell("reading"), "lookup failure allocates nothing");
    auto& policy = TransferPolicy::instance();
    for (auto op : {AccessOp::BorrowWeak, AccessOp::Write}) {
        PolicyRule deny;
        deny.op = op;
        deny.pathPattern = op == AccessOp::BorrowWeak ? "reading" : "shown";
        deny.allow = false;
        deny.governingLaw = &observe;
        policy.addPolicyRule(deny);
        apply(false, "policy refusal");
        require(observe.applicationLog().back().trace.nodes.front().reason == Result::AccessDenied &&
                !display.hasPropertyCell("shown") && !left.hasPropertyCell("reading"),
                "both access gates precede promotion");
        policy.clearPolicyRules();
    }
    apply(true, "north");
    require(num(display, "shown") == 12.0 && display.getPropertyCell("shown") == left.getPropertyCell("reading"),
            "one original cell");
    require(PropertyPath::parse("shown").setValue(display, 88.0) == Result::ReadOnly, "weak write refusal");
    require(PropertyPath::parse("reading").setValue(left, 13.0) == Result::Ok &&
            num(display, "shown") == 13.0, "live observation without reapplication");
    link.bind(&display, &b);
    apply(true, "redirect only the far endpoint");
    require(num(display, "shown") == 34.0 && display.getPropertyCell("shown") == right.getPropertyCell("reading"),
            "same Law now observes south");
    edges.clear();
    apply(false, "edge withdrawal refuses a new binding");
    require(num(display, "shown") == 34.0, "existing weak handle remains");
    link.bind(&display, &a);
    edges = {&link, &other, &replaced};
    apply(true, "only current edge participates");
    require(num(display, "shown") == 34.0, "supersession preserved");
    b.addToFormation(&twin);
    apply(false, "ambiguous member refuses");
    require(!twin.hasPropertyCell("reading"), "namesake untouched");
    edges = {&link};
    for (const auto& bad : {ActionNode::weakCell("shown", "@viaZone(measures).meter.absent"),
                            ActionNode::weakCell("missing", source), ActionNode::shareCell("shown", source),
                            ActionNode::weakCell("shown", "@viaZone().meter.reading")}) {
        Law malformed("invalid-observation");
        malformed.addAuthor(display);
        malformed.setActionModel(bad);
        require(malformed.applyTo(display) == Law::ApplicationResult::Applied &&
                !malformed.applicationLog().back().changedSomething(), "unsupported operand refuses");
    }
    require(!left.hasPropertyCell("absent") && !display.hasPropertyCell("missing") &&
            num(display, "shown") == 34.0, "failure preserves last observation");
    world.setRelationProvider(nullptr);
    world.clearActiveZones();
    std::cout << checks << " participant checks passed\n";
}

// Keep a Property on the Relation itself alongside a role-selected observation.
// Changing an endpoint and binding a cell are independently meaningful acts.
void exerciseMemberRoles() {
    Object display("receiver"), first("dial-a"), second("different-id"), outside("outside");
    display.setDynamicProperty("shown", -1.0);
    first.setDynamicProperty("reading", 12.0);
    second.setDynamicProperty("reading", 34.0);
    outside.setDynamicProperty("reading", 56.0);
    Zone station("station", "default");
    station.addToFormation({&first, &second});
    Relation route("measures", display, station, true);
    auto& world = Universe::instance();
    world.setActiveZones({&station});
    world.setProvider([&](std::vector<Singular*>& v) { v = {&station, &display, &first, &second}; });
    world.setRelationProvider([&](std::vector<Relation*>& v) { v = {&route}; });
    auto& graph = station.formation().relations();
    const std::string source = "@viaZone(measures).via.sends.reading";
    Law observe("observe-instrument", {&display});
    observe.setActionModel(ActionNode::fromJson(ActionNode::weakCell("shown", source).toJson()));
    auto apply = [&](bool expected, const std::string& label) {
        require(observe.applyTo(display) == Law::ApplicationResult::Applied, label + " applied");
        const auto& record = observe.applicationLog().back();
        require(!record.trace.nodes.empty() && record.changedSomething() == expected, label);
    };
    apply(false, "a member alone supplies no role");
    auto edge = std::make_shared<Relation>("sends", first, station, true);
    graph.add(edge);
    graph.add(std::make_shared<Relation>("sends", station, second, false));
    apply(false, "reverse and undirected inner edges do not qualify");
    edge->bind(&station, &outside);
    apply(false, "other endpoint must participate in this Formation");
    edge->bind(&station, &first);
    edge->forgetEndpoint(&first);
    apply(false, "a matching local name cannot repair a forgotten endpoint");
    edge->bind(&station, &first);
    second.setObjectID(first.getIdentifier());
    apply(false, "two local members with the saved name refuse");
    second.setObjectID("different-id");
    for (const auto& invalid : {ActionNode::shareCell("shown", source),
                                ActionNode::weakCell("shown", "@viaZone(measures).other.sends.reading"),
                                ActionNode::weakCell("shown", "@viaZone(measures).via.sends.missing")}) {
        Law rejected("invalid-role", {&display});
        rejected.setActionModel(invalid);
        require(rejected.applyTo(display) == Law::ApplicationResult::Applied &&
                !rejected.applicationLog().back().changedSomething(), "only one weak whole slot qualifies");
    }
    auto& policy = TransferPolicy::instance();
    for (auto op : {AccessOp::BorrowWeak, AccessOp::Write}) {
        PolicyRule deny;
        deny.op = op;
        deny.targetBearer = op == AccessOp::BorrowWeak ? &first : &display;
        deny.pathPattern = op == AccessOp::BorrowWeak ? "reading" : "shown";
        deny.allow = false;
        deny.governingLaw = &observe;
        policy.addPolicyRule(deny);
        apply(false, "policy governs the selected bearer");
        require(observe.applicationLog().back().trace.nodes.front().reason ==
                PropertyPath::PathResult::AccessDenied, "actual denial");
        policy.clearPolicyRules();
    }
    require(!display.hasPropertyCell("shown") && !first.hasPropertyCell("reading") &&
            !second.hasPropertyCell("reading") && !outside.hasPropertyCell("reading"),
            "no promotion on failure");
    apply(true, "first reading");
    edge->setDynamicProperty("sample", -1.0);
    Law sample("sample-reading", {&display});
    sample.setActionModel(ActionNode::weakCell("sample", "@station.dial-a.reading"));
    require(sample.applyTo(*edge) == Law::ApplicationResult::Applied &&
            edge->getPropertyCellMode("sample") == CellOwnershipMode::Weak &&
            edge->getPropertyCell("sample") == first.getPropertyCell("reading"),
            "a Relation can itself observe a cell");
    edge->bind(&station, &second);
    require(num(display, "shown") == 12.0, "retarget alone does not replace a binding");
    apply(true, "same compiled Law selects differently named instrument");
    require(PropertyPath::parse("reading").setValue(first, 17.0) == PropertyPath::PathResult::Ok &&
            num(*edge, "sample") == 17.0 && num(display, "shown") == 34.0 &&
            display.getPropertyCell("shown") == second.getPropertyCell("reading"),
            "Relation's own cell stays with first while the Law follows second");
    auto successor = std::make_shared<Relation>("sends", station, first, true);
    graph.add(successor);
    apply(false, "two current inner edges refuse");
    require(num(display, "shown") == 34.0, "failed selection preserves existing observation");
    // Withdrawal and expiry have different causes. Losing the last owner
    // must refuse a read, even with another candidate in this Formation.
    PropertyValue lost;
    require(second.unbindPropertyCell("reading") &&
            PropertyPath::parse("shown").getValue(display, lost) == PropertyPath::PathResult::ExpiredCell,
            "owner loss never fabricates a reading");
    apply(false, "ambiguous selection cannot rescue an expired observation");
    require(PropertyPath::parse("shown").getValue(display, lost) == PropertyPath::PathResult::ExpiredCell,
            "failure leaves the expired binding alone");
    graph.add(std::make_shared<Relation>("superseded-by", *edge, *successor, true));
    apply(true, "Relation between Relations establishes the current participant");
    require(num(display, "shown") == 17.0, "only current original observed");
    auto pending = std::make_shared<Relation>("sends", station.getIdentifier(), "unavailable", true);
    require(!station.formation().addRelation(pending), "unresolved rival waits");
    apply(false, "pending rival cannot establish uniqueness");
    world.setRelationProvider(nullptr);
    world.setProvider(nullptr);
    world.clearActiveZones();
    std::cout << checks << " participant checks including member roles passed\n";
}

void exerciseAtelierHome() {
    TestSupport::BootedEngineHarness app("Zach");
    setupApp(app);

    require(app.zones.switchTo(app.zones.findZoneIndex("SwatchHouse")), "enter SwatchHouse");
    ticks(app);
    auto& home = zone(app, "SwatchHouse");
    for (const auto& o : home.getOwnedObjects()) {
        require(o && o->getIdentifier().rfind("atelier-ink-", 0) != 0 &&
                o->getIdentifier() != "atelier-undo" &&
                o->getIdentifier() != "atelier-redo" &&
                o->getIdentifier() != "atelier-clear" &&
                o->getIdentifier() != "atelier-eraser",
                "SwatchHouse carries ZERO Pixel Atelier editor chrome objects");
    }

    auto& showBtn = object(home, "atelier-show-home");
    Core::EventBus::instance().publish(ECA::Event{"object-clicked", &showBtn, nullptr, std::time(nullptr)});
    ticks(app);

    auto* screen = Singularity::Screen::ScreenChannel::find(app.lawManager);
    require(screen && str(*screen, "output.colorPath") == "@SwatchHouse.atelier-exhibit.canvas",
            "Home displays artwork through @SwatchHouse.atelier-exhibit.canvas");

    auto& exhibit = object(home, "atelier-exhibit");
    auto& original = object(zone(app, "PixelAtelier"), "atelier-artwork");
    require(exhibit.getPropertyCellMode("canvas") == CellOwnershipMode::Weak &&
            original.getPropertyCell("canvas").valid() &&
            exhibit.getPropertyCell("canvas") == original.getPropertyCell("canvas"),
            "Home holds the original artwork's weak cell after boot");
    const auto canvasVal = read(exhibit, "canvas");
    const auto& vf = std::get<std::shared_ptr<OntoMath::VectorField>>(canvasVal);
    require(vf && vf->astDefinition.pieces.size() == 257,
            "artwork VectorField has strictly 256 grid cells + 1 backdrop (no AST chrome pieces)");

    const auto checkPx = [&](int x, int y, float er, float eg, float eb, const char* msg) {
        const auto c = evalField(canvasVal, 0.18 + 0.62 * (x + 0.5) / 16.0, 0.12 + 0.76 * (y + 0.5) / 16.0);
        require(near(c.r, er) && near(c.g, eg) && near(c.b, eb), msg);
    };
    checkPx(0, 0, 1.0f, 1.0f, 1.0f, "unpainted (0,0) white");
    checkPx(2, 3, 1.0f, 0.84f, 0.0f, "saved (2,3) gold visible at Home");
    checkPx(5, 4, 0.0f, 0.8f, 0.85f, "saved (5,4) teal visible at Home");
    checkPx(7, 6, 1.0f, 0.25f, 0.35f, "reopened edit (7,6) coral visible at Home");

    // Verify palette & toolbar regions in Home's VectorField contain ZERO editor chrome.
    const auto bgLeft = evalField(canvasVal, 0.08, 0.14);
    const auto bgRight = evalField(canvasVal, 0.89, 0.20);
    require(near(bgLeft.r, 0.055) && near(bgLeft.g, 0.068) && near(bgLeft.b, 0.11),
            "left palette region is plain backdrop (zero swatches at Home)");
    require(near(bgRight.r, 0.055) && near(bgRight.g, 0.068) && near(bgRight.b, 0.11),
            "right toolbar region is plain backdrop (zero buttons at Home)");

    // In memory only, after restart. Keep the saved Home Law and first hop.
    auto& workshop = zone(app, "PixelAtelier");
    auto* bind = app.lawManager.find("atelier-home-bind");
    std::shared_ptr<Relation> presentation;
    for (const auto& r : workshop.formation().relations().getAll()) {
        if (!r || r->type != "presents") continue;
        require(!presentation && r->directed && r->a() == &workshop && r->b() == &original,
                "the workshop's authored presentation resolved after restart");
        presentation = r;
    }
    require(bind && presentation, "saved Law and presentation available");
    require(str(*presentation, "authoring.person") == kAuthorId &&
            str(*presentation, "authoring.firstMover").find("01a1fc29-5539-7f12-bc32-783dde165cfc") !=
                std::string::npos, "the saved Relation carries its seed attribution");
    auto alternate = std::make_shared<Object>("other-painting");
    alternate->setDynamicProperty("canvas", std::make_shared<OntoMath::VectorField>(*vf));
    workshop.addObject(alternate);
    const auto originalCell = original.getPropertyCell("canvas");
    auto successor = std::make_shared<Relation>("presents", workshop, *alternate, true);
    auto& graph = workshop.formation().relations();
    graph.add(successor);
    graph.add(std::make_shared<Relation>("superseded-by", *presentation, *successor, true));
    require(bind->applyTo(exhibit) == Law::ApplicationResult::Applied &&
            exhibit.getPropertyCell("canvas") == alternate->getPropertyCell("canvas") &&
            exhibit.getPropertyCell("canvas").valid() && exhibit.getPropertyCell("canvas") != originalCell &&
            original.getPropertyCell("canvas") == originalCell && presentation->b() == &original &&
            !graph.isCurrent(*presentation), "same Home Law selects another original, preserving history");
    std::cout << checks << " Atelier Home artwork-only checks passed\n";
}

struct Scratch {
    std::string previous = SaveSystem::saveRoot();
    fs::path repo = fs::path(__FILE__).parent_path().parent_path().parent_path();
    fs::path path = fs::temp_directory_path() / ("earthcall-neighbors-" +
        std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    Scratch() {
        fs::create_directories(path);
        const std::string cmd = "python3 " + quote((repo / "scripts/author_home_neighbors.py").string()) +
            " --root " + quote(path.string()) + " --source " + quote((repo / "saves").string()) + " > /dev/null";
        require(std::system(cmd.c_str()) == 0, "author_home_neighbors.py succeeds into isolated root");
    }
    ~Scratch() {
        SaveSystem::setSaveRoot(previous);
        std::error_code ec;
        fs::remove_all(path, ec);
    }
};
} // namespace

int main(int argc, char** argv) {
    try {
        if (argc == 3) {
            const std::string mode = argv[1];
            const fs::path root = argv[2];
            SaveSystem::setSaveRoot(root.string());
            if (mode == "--participants") { exerciseParticipants(); exerciseMemberRoles(); }
            else if (mode == "--living") exerciseLivingInstrument();
            else if (mode == "--atelier-save") exerciseAtelierSave(root);
            else if (mode == "--atelier-reopen") exerciseAtelierReopen(root);
            else if (mode == "--atelier-home") exerciseAtelierHome();
            else throw std::runtime_error("Unknown mode: " + mode);
            return 0;
        }
        Scratch scratch;
        for (const auto* mode : {"--participants", "--living", "--atelier-save", "--atelier-reopen", "--atelier-home"}) {
            const std::string cmd = quote(fs::absolute(argv[0]).string()) + " " + mode + " " + quote(scratch.path.string());
            require(std::system(cmd.c_str()) == 0, std::string("neighbor phase passed: ") + mode);
        }
        std::cout << checks << " Pass 4A+4B Home neighbor checks passed\n";
        return 0;
    } catch (const std::exception& err) {
        std::cerr << "home_neighbors_test: " << err.what() << '\n';
        return 1;
    }
}
