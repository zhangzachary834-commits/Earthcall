// Isolated native WebGPU probe for Atelier v2 (Law Line 2D canvas editor).
// Antigravity / Gemini Helium / session 2d5c1371-3a61-42a8-a353-152d8a2614a0 / 2026-12-22.
// No inhabited save or identity key is modified.
#include "Singularity/Core/Engine.hpp"
#include "Person/Person.hpp"
#include "Singularity/Input/Keyboard/KeyboardHandler.hpp"
#include "Singularity/Input/Mouse/MouseHandler.hpp"
#include "Singularity/Input/Interaction/InteractionChannel.hpp"
#include "Singularity/Terminal/TerminalChannel.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/Screen/ScreenRecorder.hpp"
#include "Singularity/Storage/SaveSystem.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/MathBinding.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include "ZonesOfEarth/ZoneManager.hpp"
#include <GLFW/glfw3.h>
#include "../../third_party/stb/stb_image.h"
#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <thread>
#include <vector>

extern ZoneManager mgr;

static void require(bool value, const char* message) {
    if (!value) {
        std::cerr << "FAIL: " << message << '\n';
        std::exit(1);
    }
    std::cout << "PASS: " << message << '\n';
}

// Mirror of scripts/author_law_line_canvas_editor_v2.py coordinates.
static constexpr int N = 16;
static constexpr double CV_X0 = 0.22, CV_Y0 = 0.08, CV_W = 0.56, CV_H = 0.84;
static constexpr double CELL_W = CV_W / N, CELL_H = CV_H / N;

static std::pair<double, double> cellCenter(int x, int y) {
    return {CV_X0 + (x + 0.5) * CELL_W, CV_Y0 + (y + 0.5) * CELL_H};
}
static std::pair<double, double> swatchCenter(int i) {
    int col = i % 2, row = i / 2;
    double x0 = 0.047 + col * 0.066;
    double y0 = 0.258 + row * 0.072;
    return {x0 + 0.028, y0 + 0.024};
}

int main(int argc, char** argv) {
    std::cout.setf(std::ios::unitbuf);
    require(argc == 2, "source repository argument supplied");
    const std::filesystem::path root = argv[1], saves = root / "saves";
    const auto stage = std::filesystem::current_path() / "saves";
    std::filesystem::create_directories(stage / "zones/LawLine");
    const auto native = saves / "zones/LawLine/zone.ecform";
    auto doc = SaveSystem::readSaveData(
        (std::filesystem::exists(native) ? native : saves / "zones/LawLine/zone.json").string());
    std::ofstream(stage / "zones/LawLine/zone.json") << doc.dump();
    for (const auto& ref : doc["lawRefs"]) {
        const auto id = ref.get<std::string>();
        std::filesystem::create_directories(stage / "laws" / id);
        std::filesystem::copy_file(saves / "laws" / id / "law.json", stage / "laws" / id / "law.json");
    }
    std::filesystem::create_directories(stage / "persons");
    std::ofstream(stage / "persons/Zach.json") << nlohmann::json{
        {"displayName", "Zach"},
        {"soulName", "Zach"},
        {"position", {0, 5, 3}},
        {"velocity", {0, 0, 0}},
        {"body", {{"shape", "humanoid"}, {"height", 1.8}}},
        {"injected_by", "Antigravity / Gemini Helium / isolated Atelier v2 probe"}
    }.dump();

    SaveSystem::setSaveRoot(stage.string());
    auto& engine = Core::Engine::instance();
    require(engine.init(1, argv), "production WebGPU Engine initializes");
    engine.getKeyboardHandler()->disable();
    engine.getMouseHandler()->disable();
    engine.getMainMenu().close();
    engine.ensureCursorUnlocked();
    glfwShowWindow(engine.window());
    glfwFocusWindow(engine.window());

    auto& laws = *engine.getLawManager();
    auto* terminal = Singularity::Terminal::TerminalChannel::find(laws);
    auto* screen = Singularity::Screen::ScreenChannel::find(laws);
    auto* recorder = Singularity::Screen::ScreenRecorder::find(laws);
    auto* interaction = Singularity::Input::InteractionChannel::find(laws);
    require(terminal && screen && recorder && interaction, "Engine exposes all production channels");

    const auto hearing = SaveSystem::readSaveData((stage / "laws/law-line-hear/law.json").string());
    const auto author = hearing["authors"][0].get<std::string>();
    if (author.rfind("did:earthcall:", 0) == 0)
        require(engine.getPerson()->setPersonId(Identity::SingularId::parse(author)),
                "fixture uses seed public author identifier");
    terminal->setPresenceCheckForTests([&](const Person& p) { return &p == engine.getPerson(); });
    require(mgr.switchTo(mgr.findZoneIndex("LawLine")), "native LawLine vocabulary loads in Engine");
    terminal->setSink([](const std::string& text) {
        if (text.find("Refused") != std::string::npos || text.find("Error") != std::string::npos ||
            text.find("FAIL") != std::string::npos || text.find("error") != std::string::npos)
            std::cout << "[term] " << text << '\n';
    });

    lawSetValue(*recorder, PropertyPath::parse("outputPath"), std::string("captures"));
    lawSetValue(*recorder, PropertyPath::parse("recordCursor"), false);

    auto tick = [&](float dt = 0.016f) {
        engine.tick(dt);
        std::this_thread::sleep_for(std::chrono::milliseconds(16));
    };

    // Load Atelier v2 single-line program.
    std::ifstream in(root / "examples/law_line_canvas_editor_v2.txt");
    std::string line;
    std::getline(in, line);
    const auto lawsBefore = laws.getAll().size();
    const auto t0 = std::chrono::steady_clock::now();
    terminal->inject(line);
    for (int i = 0; i < 6; ++i) tick();
    const auto t1 = std::chrono::steady_clock::now();
    const double compileMs = std::chrono::duration<double, std::milli>(t1 - t0).count();
    const auto addedLaws = laws.getAll().size() - lawsBefore;
    std::cout << "COMPILE: added=" << addedLaws << " laws in " << compileMs << " ms (" << line.size() << " bytes)\n";

    PropertyValue installed, drawn, refusal;
    lawGetValue(*engine.getPerson(), PropertyPath::parse("atelier2.installed"), installed);
    lawGetValue(*screen, PropertyPath::parse("output.drawn"), drawn);
    lawGetValue(*screen, PropertyPath::parse("output.lastRefusal"), refusal);
    if (std::holds_alternative<std::string>(refusal) && !std::get<std::string>(refusal).empty())
        std::cout << "Screen refusal: " << std::get<std::string>(refusal) << '\n';
    std::cout << "STATUS: installed=" << (installed == PropertyValue(true))
              << " drawn=" << (drawn == PropertyValue(true))
              << " hasCanvas=" << engine.getPerson()->hasDynamicProperty("atelier2.canvas") << '\n';
    require(installed == PropertyValue(true), "Atelier v2 installs via real Terminal/Metalaw path");
    require(drawn == PropertyValue(true), "Atelier v2 manifests on direct Screen channel");

    auto stripMy = [](const char* path) {
        std::string s(path);
        return s.rfind("my.", 0) == 0 ? s.substr(3) : s;
    };
    auto getBool = [&](const char* path) {
        PropertyValue v;
        if (!lawGetValue(*engine.getPerson(), PropertyPath::parse(stripMy(path)), v) || !std::holds_alternative<bool>(v))
            return false;
        return std::get<bool>(v);
    };
    auto getStr = [&](const char* path) {
        PropertyValue v;
        if (!lawGetValue(*engine.getPerson(), PropertyPath::parse(stripMy(path)), v) || !std::holds_alternative<std::string>(v))
            return std::string();
        return std::get<std::string>(v);
    };
    auto getNum = [&](const char* path) {
        PropertyValue v;
        double d = -999;
        if (lawGetValue(*engine.getPerson(), PropertyPath::parse(stripMy(path)), v))
            propertyValueToNumber(v, d);
        return d;
    };

    const auto point = [&](double u, double v, bool held) {
        Singularity::Input::InteractionChannel::Sense sense;
        sense.windowWidth = 1280;
        sense.windowHeight = 720;
        sense.pointerX = u * 1280.0;
        sense.pointerY = v * 720.0;
        sense.left = held;
        interaction->pointerLocked = false;
        interaction->observePending(sense, {});
        for (int i = 0; i < 3; ++i) laws.tick();
    };
    const auto click = [&](double u, double v) {
        point(u, v, false);
        point(u, v, true);
        point(u, v, false);
    };

    int firstCellIdx = -1;
    {
        PropertyValue canvasVal;
        require(lawGetValue(*engine.getPerson(), PropertyPath::parse("atelier2.canvas"), canvasVal),
                "canvas VectorField resolves");
        auto vf = std::get<std::shared_ptr<OntoMath::VectorField>>(canvasVal);
        // Cell pieces are the 256 contiguous pieces immediately before the 7 background pieces.
        firstCellIdx = static_cast<int>(vf->astDefinition.pieces.size()) - 7 - N * N;
        std::cout << "CANVAS: totalPieces=" << vf->astDefinition.pieces.size()
                  << " firstCellIdx=" << firstCellIdx << '\n';
    }

    auto readCellRgb = [&](int x, int y) -> glm::vec3 {
        PropertyValue canvasVal;
        lawGetValue(*engine.getPerson(), PropertyPath::parse("atelier2.canvas"), canvasVal);
        auto vf = std::get<std::shared_ptr<OntoMath::VectorField>>(canvasVal);
        auto [u, v] = cellCenter(x, y);
        auto out = vf->astDefinition.evaluate({{"u", u}, {"v", v}});
        require(out && std::holds_alternative<glm::vec3>(*out), "cell evaluates to vec3");
        return std::get<glm::vec3>(*out);
    };
    auto colorClose = [](const glm::vec3& a, const glm::vec3& b) {
        return glm::length(a - b) < 0.02f;
    };

    auto capture = [&](const char* name) {
        PropertyValue previous, path;
        lawGetValue(*recorder, PropertyPath::parse("lastSnapshotPath"), previous);
        for (int attempt = 0; attempt < 40; ++attempt) {
            lawSetValue(*recorder, PropertyPath::parse("snapshot"), true);
            tick();
            std::this_thread::sleep_for(std::chrono::milliseconds(30));
            lawGetValue(*recorder, PropertyPath::parse("lastSnapshotPath"), path);
            if (path != previous && std::holds_alternative<std::string>(path) &&
                std::filesystem::exists(std::get<std::string>(path)))
                break;
        }
        if (path == previous) {
            PropertyValue status, err, d, ref;
            lawGetValue(*recorder, PropertyPath::parse("status"), status);
            lawGetValue(*recorder, PropertyPath::parse("lastError"), err);
            lawGetValue(*screen, PropertyPath::parse("output.drawn"), d);
            lawGetValue(*screen, PropertyPath::parse("output.lastRefusal"), ref);
            std::cerr << "CAPTURE DEBUG (" << name << "): status=" << propertyValueToJson(status).dump()
                      << " err=" << propertyValueToJson(err).dump()
                      << " drawn=" << propertyValueToJson(d).dump()
                      << " ref=" << propertyValueToJson(ref).dump() << '\n';
        }
        require(path != previous, "capture belongs to a fresh completed frame");
        int w = 0, h = 0, c = 0;
        auto* bytes = stbi_load(std::get<std::string>(path).c_str(), &w, &h, &c, 4);
        require(bytes && w > 0 && h > 0, "capture PNG decodes cleanly");
        stbi_image_free(bytes);
        std::filesystem::copy_file(std::get<std::string>(path), std::string(name) + ".png",
                                   std::filesystem::copy_options::overwrite_existing);
        std::cout << "CAPTURE: " << name << ".png (" << w << "x" << h << ")\n";
    };

    const glm::vec3 WHITE(1, 1, 1);
    const glm::vec3 GOLD(1.0f, 0.82f, 0.12f);
    const glm::vec3 CORAL(0.95f, 0.27f, 0.36f);
    const glm::vec3 CYAN(0.04f, 0.78f, 0.82f);

    // 1. Blank state.
    require(colorClose(readCellRgb(0, 0), WHITE), "initial canvas cell (0,0) is white");
    require(!getBool("my.atelier2.canUndo1") && !getBool("my.atelier2.canRedo1"), "history starts empty");
    capture("v2-blank");

    // 2. Draw a cute smiley-heart / pixel art sprite on the left half, then Mirror!
    // Paint with Gold (default ink 6) at (3,3), (3,4), (4,5) -> then Coral (ink 4) at (2,2) -> Cyan (ink 9) at (5,6)
    click(cellCenter(3, 3).first, cellCenter(3, 3).second);
    require(colorClose(readCellRgb(3, 3), GOLD), "click paints cell (3,3) gold");
    require(getBool("my.atelier2.canUndo1") && !getBool("my.atelier2.canUndo2"), "1 undo step available after 1st edit");

    click(swatchCenter(4).first, swatchCenter(4).second); // Coral
    require(getNum("my.atelier2.activeInk") == 4, "activeInk updates to coral swatch 4");
    click(cellCenter(2, 2).first, cellCenter(2, 2).second);
    require(colorClose(readCellRgb(2, 2), CORAL), "click paints cell (2,2) coral");
    require(getBool("my.atelier2.canUndo1") && getBool("my.atelier2.canUndo2") && !getBool("my.atelier2.canUndo3"),
            "2 undo steps available after 2nd edit");

    click(swatchCenter(9).first, swatchCenter(9).second); // Cyan
    click(cellCenter(5, 6).first, cellCenter(5, 6).second);
    require(colorClose(readCellRgb(5, 6), CYAN), "click paints cell (5,6) cyan");
    require(getBool("my.atelier2.canUndo1") && getBool("my.atelier2.canUndo2") && getBool("my.atelier2.canUndo3"),
            "3 undo steps available after 3rd edit");

    // 3. Test 3-step Undo & 3-step Redo!
    click(0.853, 0.544); // UNDO #1
    require(colorClose(readCellRgb(5, 6), WHITE) && colorClose(readCellRgb(2, 2), CORAL), "undo #1 reverts cyan");
    click(0.853, 0.544); // UNDO #2
    require(colorClose(readCellRgb(2, 2), WHITE) && colorClose(readCellRgb(3, 3), GOLD), "undo #2 reverts coral");
    click(0.853, 0.544); // UNDO #3
    require(colorClose(readCellRgb(3, 3), WHITE), "undo #3 reverts gold");
    require(!getBool("my.atelier2.canUndo1") && getBool("my.atelier2.canRedo3"), "3 redo steps available after 3 undos");
    click(0.931, 0.544); // REDO #1
    click(0.931, 0.544); // REDO #2
    click(0.931, 0.544); // REDO #3
    require(colorClose(readCellRgb(3, 3), GOLD) && colorClose(readCellRgb(2, 2), CORAL) &&
                colorClose(readCellRgb(5, 6), CYAN),
            "3-step redo restores all 3 painted cells");

    // 4. Test Mirror Symmetry (SYM): reflects left half onto right half!
    std::cout << "STEP: drawing smiley left half...\n";
    auto tSym0 = std::chrono::steady_clock::now();
    // Also paint a small cute sparkle-dragon / smiley pixel art on left half first.
    click(swatchCenter(0).first, swatchCenter(0).second); // Obsidian ink
    std::cout << "STEP: picked obsidian ink\n";
    click(cellCenter(5, 5).first, cellCenter(5, 5).second); // eye
    click(cellCenter(4, 10).first, cellCenter(4, 10).second);
    click(cellCenter(5, 11).first, cellCenter(5, 11).second);
    click(cellCenter(6, 11).first, cellCenter(6, 11).second);
    click(cellCenter(7, 11).first, cellCenter(7, 11).second);
    click(swatchCenter(4).first, swatchCenter(4).second); // Coral blush
    click(cellCenter(3, 8).first, cellCenter(3, 8).second);
    click(swatchCenter(6).first, swatchCenter(6).second); // Gold crown
    click(cellCenter(5, 2).first, cellCenter(5, 2).second);
    click(cellCenter(6, 3).first, cellCenter(6, 3).second);
    click(cellCenter(7, 2).first, cellCenter(7, 2).second);
    click(swatchCenter(9).first, swatchCenter(9).second); // Cyan face
    click(cellCenter(3, 5).first, cellCenter(3, 5).second);
    click(cellCenter(3, 6).first, cellCenter(3, 6).second);
    click(cellCenter(3, 7).first, cellCenter(3, 7).second);
    click(cellCenter(4, 4).first, cellCenter(4, 4).second);
    click(cellCenter(7, 4).first, cellCenter(7, 4).second);
    std::cout << "STEP: clicking SYM after "
              << std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - tSym0).count()
              << " ms\n";

    click(0.853, 0.381); // SYM
    std::cout << "STEP: SYM finished at "
              << std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - tSym0).count()
              << " ms\n";
    require(colorClose(readCellRgb(15 - 2, 2), CORAL), "SYM mirrors coral cell (2,2) -> (13,2)");
    require(colorClose(readCellRgb(15 - 5, 5), glm::vec3(0.06f, 0.08f, 0.13f)), "SYM mirrors eye (5,5) -> (10,5)");
    capture("v2-sym");

    // 5. Test Eyedropper (PICK): sample Coral from (2,2) -> verify activeInk == -2 & tool == PEN & paint (0,0)!
    click(0.931, 0.166); // PICK
    require(getStr("my.atelier2.tool") == "PICK", "PICK button activates eyedropper mode");
    click(cellCenter(2, 2).first, cellCenter(2, 2).second);
    require(getStr("my.atelier2.tool") == "PEN", "PICK auto-returns to PEN after sampling");
    require(getNum("my.atelier2.activeInk") == -2, "PICK sets activeInk to custom sampled (-2)");
    click(cellCenter(0, 0).first, cellCenter(0, 0).second);
    require(colorClose(readCellRgb(0, 0), CORAL), "picked coral ink paints cell (0,0)");

    // 6. Test Press-origin latch: press on canvas cell (1,0), drag over CLEAR button -> MUST NOT clear!
    point(cellCenter(1, 0).first, cellCenter(1, 0).second, false);
    point(cellCenter(1, 0).first, cellCenter(1, 0).second, true);
    point(0.892, 0.643, true); // drag over CLEAR while held
    point(0.892, 0.643, false);
    require(colorClose(readCellRgb(2, 2), CORAL), "dragging over CLEAR does NOT clear artwork (latch holds)");

    // 7. Test Grid backdrop toggle (0 -> 1 -> 2 -> 0)
    click(0.110, 0.874); // GRID -> light
    require(getNum("my.atelier2.gridMode") == 1, "GRID switches to light grid mode (1)");
    capture("v2-light-grid");
    click(0.110, 0.874); // GRID -> none (white)
    require(getNum("my.atelier2.gridMode") == 2, "GRID switches to seamless white mode (2)");
    click(0.110, 0.874); // GRID -> dark
    require(getNum("my.atelier2.gridMode") == 0, "GRID cycles back to dark grid mode (0)");

    // 8. Test Rotate 90 CW, Flip H, Flip V (and Undo back!)
    click(0.931, 0.381); // ROT 90 CW: (0,0) -> (15,0)
    require(colorClose(readCellRgb(15, 0), CORAL), "ROT 90 CW maps (0,0) -> (15,0)");
    click(0.853, 0.544); // UNDO
    require(colorClose(readCellRgb(0, 0), CORAL), "UNDO reverts Rotate 90");

    click(0.853, 0.451); // FLIP H: (0,0) -> (15,0)
    require(colorClose(readCellRgb(15, 0), CORAL), "FLIP H maps (0,0) -> (15,0)");
    click(0.853, 0.544); // UNDO

    click(0.931, 0.451); // FLIP V: (0,0) -> (0,15)
    require(colorClose(readCellRgb(0, 15), CORAL), "FLIP V maps (0,0) -> (0,15)");
    click(0.853, 0.544); // UNDO

    // 9. Test Eraser
    click(0.892, 0.237); // ERASE
    require(getNum("my.atelier2.activeInk") == -1, "ERASE sets activeInk to -1");
    click(cellCenter(0, 0).first, cellCenter(0, 0).second);
    require(colorClose(readCellRgb(0, 0), WHITE), "ERASE clears cell (0,0) to white");

    // 10. Test Fill + Undo (note: FLIP V was undone above, so (2,2)/(13,2) are coral and (0,0) was erased to white).
    click(swatchCenter(9).first, swatchCenter(9).second); // Cyan
    click(0.892, 0.303); // FILL
    require(colorClose(readCellRgb(0, 0), CYAN) && colorClose(readCellRgb(15, 15), CYAN),
            "FILL washes all canvas cells cyan");
    click(0.853, 0.544); // UNDO
    auto u00 = readCellRgb(0, 0), u22 = readCellRgb(2, 2), u132 = readCellRgb(13, 2);
    require(colorClose(u22, CORAL) && colorClose(u132, CORAL) && colorClose(u00, WHITE),
            "UNDO reverts full-canvas FILL");

    // 11. Test PNG export, Close, and Reopen!
    PropertyValue beforeExport, afterExport;
    lawGetValue(*recorder, PropertyPath::parse("lastSnapshotPath"), beforeExport);
    click(0.892, 0.717); // PNG
    tick();
    lawGetValue(*recorder, PropertyPath::parse("lastSnapshotPath"), afterExport);
    require(afterExport != beforeExport && std::filesystem::exists(std::get<std::string>(afterExport)),
            "authored PNG tile exports a real native PNG");

    click(0.892, 0.871); // CLOSE
    tick();
    lawGetValue(*screen, PropertyPath::parse("output.drawn"), drawn);
    require(drawn == PropertyValue(false), "CLOSE withdraws direct output");

    lawSetValue(*engine.getPerson(), PropertyPath::parse("atelier2.enabled"), true);
    for (int i = 0; i < 3; ++i) tick();
    lawGetValue(*screen, PropertyPath::parse("output.drawn"), drawn);
    require(drawn == PropertyValue(true) && colorClose(readCellRgb(2, 2), CORAL),
            "reopening retains artwork and restores display");

    engine.shutdown();
    std::cout << "ATELIER_V2_PROBE PASS\n";
    return 0;
}
