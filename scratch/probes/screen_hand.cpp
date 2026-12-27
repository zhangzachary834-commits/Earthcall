// Test only: a hand on the Screen, with no window. Loads a Zone from an isolated data folder, then follows
// lines on standard input, one frame at a time, through the engine's own pointer channel, Laws and Screen.
//   screen_hand DATA ZONE WIDTH HEIGHT
//     hand U V DOWN     one frame of 1/60 s with the pointer at U, V (0..1)
//     read PATH         print a property as JSON                 cost     mean and worst Law time of the frames since
//     heard             the notes since last asked: [time, hertz, loudness]      sounds FILE   all of them, mixed, 48 kHz float
//     deny NAME | allow   refuse every write to a Screen property of this name, or none
//     write PATH NUMBER   as another Law would
//     say LINE          type a line at the engine's Terminal, as the Zone's owner; its answers go to standard error
//     shot FILE         append the raw RGBA picture to FILE      save | go ZONE
// Claude Code / Claude Opus 5.6 / 2026-12-24
#include "support/test_harness.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/Terminal/TerminalChannel.hpp"
#include "Singularity/Audio/AudioChannel.hpp"
#include "Singularity/Audio/AudioSystem.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActiveZones.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include <iostream>
#include <sstream>
#include <stdexcept>
static void require(bool ok, const std::string& what) { if (!ok) throw std::runtime_error(what); }
#include "home_swatch_offscreen.hpp"

int main(int argc, char** argv) try {
    require(argc == 5, "usage: screen_hand DATA ZONE WIDTH HEIGHT");
    const uint32_t w = std::stoul(argv[3]), h = std::stoul(argv[4]);
    SaveSystem::setSaveRoot(argv[1]);
    TestSupport::BootedEngineHarness engine("Tester");
    Singularity::Screen::ScreenChannel::syncRegister(engine.lawManager);
    auto* screen = Singularity::Screen::ScreenChannel::find(engine.lawManager);
    auto* pointer = engine.interaction;
    // The tester stands in for the Zone's owner, by public identifier only, so that its Laws have their author.
    const auto owner = SaveSystem::readZoneIdentity(argv[2]).at("owner").get<std::string>();
    require(engine.player.setPersonId(Identity::SingularId::parse(owner)), "the owner's public identifier");
    pointer->setPointingPerson(&engine.player);
    pointer->pointerLocked = false;
    const auto enter = [&](const std::string& id) {
        require(engine.zones.switchTo(engine.zones.findZoneIndex(id)), "enter " + id);
    };
    engine.zones.bindLive();
    Singularity::Terminal::TerminalChannel::syncRegister(engine.lawManager);
    auto* terminal = Singularity::Terminal::TerminalChannel::find(engine.lawManager);
    terminal->setSink([](const std::string& answer) { std::cerr << "terminal: " << answer << std::endl; });
    terminal->setPresenceCheckForTests([&](const Person& p) { return &p == &engine.player; });
    OffscreenTarget target;
    target.start();
    using Clock = std::chrono::steady_clock;
    double now = 0, total = 0, worst = 0;
    int frames = 0;
    bool was = false;
    // In place of the loudspeaker: the engine's own reading and rendering of an authored voice, kept instead of played.
    nlohmann::json heard = nlohmann::json::array();
    std::vector<float> air;
    registerAudioSinkChecked([&](Singular& subject, double hertz, double loud, const std::string& timbre, std::string& reason) {
        OntoMath::Piecewise form; std::string variable; double reference = 1, seconds = 0;
        if (!Singularity::Audio::AudioChannel::resolveAuthoredForm(subject, timbre, form, variable, reference, seconds, reason)) {
            std::cerr << "refused a sound: " << reason << std::endl; return false;
        }
        Core::Audio::SoundingReport report;
        const auto wave = Core::Audio::renderForm(form, variable, seconds, 48000, {}, &report, hertz / reference);
        if (wave.empty() || report.undefinedSamples || report.clampedSamples) { std::cerr << "refused a sound: " << report.refusal << std::endl; return false; }
        const size_t from = size_t(now * 48000);
        if (air.size() < from + wave.size()) air.resize(from + wave.size());
        for (size_t i = 0; i < wave.size(); ++i) air[from + i] += float(loud) * wave[i];
        heard.push_back({now, hertz, loud, dynamic_cast<Object*>(&subject) != nullptr});
        return true;
    });
    enter(argv[2]);
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream in(line);
        std::string verb, word;
        in >> verb;
        if (verb == "hand") {
            Singularity::Input::InteractionChannel::Sense s;
            float u, v; int down;
            in >> u >> v >> down;
            s.windowWidth = int(w / 2); s.windowHeight = int(h / 2);      // a Retina window: points, not pixels
            s.pointerX = u * s.windowWidth; s.pointerY = v * s.windowHeight; s.left = down != 0;
            if (s.left != was) pointer->noteMouseButton(was = s.left);
            now += 1.0 / 60;
            Universe::instance().setClock(now, 1.0 / 60);
            const auto start = Clock::now();
            pointer->observePending(s, {});
            engine.lawManager.tick();
            const double ms = std::chrono::duration<double, std::milli>(Clock::now() - start).count();
            total += ms; worst = std::max(worst, ms); ++frames;
        } else if (verb == "cost") {
            std::cout << "@@ [" << total / std::max(1, frames) << ", " << worst << "]" << std::endl;
            total = worst = 0; frames = 0;
        } else if (verb == "read") {
            in >> word;
            PropertyValue v;
            const bool ok = lawGetValue(engine.zones.active(), PropertyPath::parse(word), v);
            std::cout << "@@ " << (ok ? propertyValueToJson(v).dump() : "null") << std::endl;
        } else if (verb == "shot") {
            in >> word;
            std::vector<uint8_t> pixels(size_t(w) * h * 4);
            target.applyBeginFrame(w, h, glm::vec4(1, 0, 1, 1));
            const bool drawn = screen->manifestOutput(target, w, h);
            target.endFrame();
            require(target.readPixels(pixels.data(), w, h), "readback");
            std::ofstream(word, std::ios::binary | std::ios::app).write(reinterpret_cast<const char*>(pixels.data()), std::streamsize(pixels.size()));
            std::cout << "@@ " << (drawn ? "true" : "false") << std::endl;
        } else if (verb == "heard") {
            std::cout << "@@ " << heard.dump() << std::endl;
            heard = nlohmann::json::array();
        } else if (verb == "sounds") {
            in >> word;
            std::ofstream(word, std::ios::binary).write(reinterpret_cast<const char*>(air.data()), std::streamsize(air.size() * 4));
            std::cout << "@@ " << air.size() << std::endl;
        } else if (verb == "save") {
            const bool saved = engine.zones.persistActiveZone();          // it speaks too, so ask before answering
            std::cout << "@@ " << (saved ? "true" : "false") << std::endl;
        } else if (verb == "say") {
            std::getline(in >> std::ws, word);
            terminal->inject(word);
            for (int i = 0; i < 3; ++i) { terminal->sense(engine.lawManager); engine.lawManager.tick(); terminal->act(engine.lawManager); }
        } else if (verb == "write") {
            double v; in >> word >> v;
            const auto done = lawSetValue(engine.zones.active(), PropertyPath::parse(word), PropertyValue(v));
            require(done == PropertyPath::PathResult::Ok || done == PropertyPath::PathResult::Unchanged, "write " + word);
        } else if (verb == "deny") {
            in >> word;
            PolicyRule no;
            no.allow = false; no.op = AccessOp::Write; no.targetBearer = screen; no.pathPattern = word;
            TransferPolicy::instance().addPolicyRule(no);
        } else if (verb == "allow") {
            TransferPolicy::instance().clearPolicyRules();
        } else if (verb == "go") {
            in >> word;
            enter(word);
        }
    }
    return 0;
} catch (const std::exception& e) { std::cerr << "FAILED " << e.what() << std::endl; return 1; }
