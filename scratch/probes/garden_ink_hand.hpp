// Test only: a hand in the Garden Room, with a hidden window and no loudspeaker. Astra's host (garden_room_main.cpp)
// is compiled as it stands, with this in place of her walk: scripts/garden_living_ink_walk.py builds it so. Lines on
// standard input are followed one frame at a time, through the host's own routes, saves and Laws.
//     hand X Y DOWN     one frame of 1/60 s with the pointer at X, Y in her 1280 x 720 points
//     read PATH | zone | heard | cost | refusal     answer with JSON
//     remove ID          remove an owned Object from the active disposable Zone
//     write PATH NUMBER   set a number, to save waiting for it
//     deny ID PATTERN | weak ID PATTERN | allow     refuse writes to, or weak loans from, a being's Property; or nothing
//     ticks             16 offscreen frame times in ms, including device completion (garden_click_cost.py)
//     shot FILE         write the whole view, room and all, as raw RGBA     size
// Claude Code / Claude Opus 5.6 / 2026-12-24
#pragma once
#include "Singularity/Audio/AudioSystem.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/ActionModel.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include <glm/glm.hpp>
#include <sstream>
#include "home_swatch_offscreen.hpp"

// Before main, so that the engine's own window is made without being shown and the Mac's front app is left alone.
static const bool unseen = [] {
    glfwInitHint(GLFW_COCOA_MENUBAR, GLFW_FALSE);
    glfwInitHint(GLFW_COCOA_CHDIR_RESOURCES, GLFW_FALSE);
    if (!glfwInit()) return false;
    glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
    glfwWindowHint(GLFW_FOCUSED, GLFW_FALSE);
    return true;
}();

static void run(Session& session, const std::string&) {
    require(unseen && !glfwGetWindowAttrib(session.app.window(), GLFW_VISIBLE), "the window must not be seen");
    OffscreenTarget target;
    target.start();
    Json heard = Json::array();
    double now = 1000, total = 0, worst = 0;
    int frames = 0;
    registerAudioSinkChecked([&](Singular&, double hertz, double loud, const std::string&, std::string&) {
        heard.push_back({now, hertz, loud});
        return true;
    });
    auto* input = Singularity::Input::InteractionChannel::find(session.laws);
    std::string line, refused;
    bool was = false;
    const auto answer = [](const Json& j) { std::cout << "@@ " << j.dump() << std::endl; };
    while (std::getline(std::cin, line)) {
        std::istringstream in(line);
        std::string verb, word, more;
        in >> verb;
        if (verb == "hand") {
            float x, y; int down;
            in >> x >> y >> down;
            Singularity::Input::InteractionChannel::Sense s;
            s.windowWidth = 1280; s.windowHeight = 720;
            s.pointerX = x; s.pointerY = y;
            s.rayOrigin = {0, .9f, 6};
            s.rayDirection = glm::normalize(glm::vec3(x - 640, 360 - y, -870));
            s.left = down != 0;
            const bool released = was && !s.left;
            input->pointerLocked = false;
            if (s.left != was) input->noteMouseButton(was = s.left);
            std::vector<Object*> reachable;
            for (auto& obj : mgr.active().objects()) if (obj) reachable.push_back(obj.get());
            now += 1.0 / 60;
            Universe::instance().setClock(now, 1.0 / 60);
            const auto start = std::chrono::steady_clock::now();
            input->observePending(s, reachable);
            session.laws.tick();
            const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start).count();
            total += ms; worst = std::max(worst, ms); ++frames;
            try { session.finish(released); if (released) refused = session.lastRefusal; }
            catch (const std::exception& e) { refused = e.what(); }
        } else if (verb == "read") {
            in >> word;
            PropertyValue v;
            answer(lawGetValue(mgr.active(), PropertyPath::parse(word), v) ? propertyValueToJson(v) : Json());
        } else if (verb == "remove") {
            in >> word;
            answer(!word.empty() && mgr.active().removeObjectById(word));
        } else if (verb == "write") {
            double number;
            in >> word >> number;
            require(lawSetValue(mgr.active(), PropertyPath::parse(word), PropertyValue(number)) == PropertyPath::PathResult::Ok, "write " + word);
        } else if (verb == "zone") answer(mgr.active().getIdentifier());
        else if (verb == "refusal") { answer(refused); refused.clear(); }
        else if (verb == "heard") { answer(heard); heard = Json::array(); }
        else if (verb == "cost") { answer({total / std::max(1, frames), worst}); total = worst = 0; frames = 0; }
        else if (verb == "deny" || verb == "weak") {
            in >> word >> more;
            PolicyRule no;
            no.allow = false; no.op = verb == "deny" ? AccessOp::Write : AccessOp::BorrowWeak; no.pathPattern = more;
            no.targetBearer = word == "screen" ? Singularity::Screen::ScreenChannel::find(session.laws) : nullptr;
            for (auto& zone : mgr.zones()) if (zone) for (auto& obj : zone->getOwnedObjects())
                if (obj && obj->getIdentifier() == word) no.targetBearer = obj.get();
            require(no.targetBearer, "nobody is called " + word);
            TransferPolicy::instance().addPolicyRule(no);
        } else if (verb == "allow") TransferPolicy::instance().clearPolicyRules();
        else if (verb == "ticks") {
            // Test-only fence. Queued CPU submission can hide several frames of GPU work.
            std::vector<double> costs;
            for (int k = 0; k < 16; ++k) {
                const auto start = std::chrono::steady_clock::now();
                session.app.tick(.016f);
                wgpuDevicePoll(target.gpu.device, true, nullptr);
                costs.push_back(std::chrono::duration<double, std::milli>(
                    std::chrono::steady_clock::now() - start).count());
            }
            answer(costs);
        }
        else if (verb == "shot") {
            in >> word;
            session.app.tick(0.f);
            const uint32_t w = wgpuTextureGetWidth(target.texture), h = wgpuTextureGetHeight(target.texture);
            std::vector<uint8_t> pixels(size_t(w) * h * 4);
            require(target.readPixels(pixels.data(), w, h), "readback");
            std::ofstream(word, std::ios::binary).write(reinterpret_cast<const char*>(pixels.data()), std::streamsize(pixels.size()));
            answer({w, h});
        }
    }
}
