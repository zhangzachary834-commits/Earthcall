// Test only: draw a saved field through the production Screen verb into a texture, no window.
//   living_ink_pixels field.json width height frames out.rgba t [t ...]
// Writes one raw RGBA image a time and reports what a frame costs. Living Ink itself has no C++.
// Claude Code / Claude Opus 5.6 / 2026-12-24
#include <chrono>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
static void require(bool ok, const std::string& what) { if (!ok) throw std::runtime_error(what); }
#include "home_swatch_offscreen.hpp"
#include "ConstructedBeing/Singular/Property/PropertyValueJson.hpp"
#include "Singularity/OntoMath/Field.hpp"

int main(int argc, char** argv) try {
    require(argc >= 7, "usage: field.json width height frames out.rgba t [t ...]");
    const uint32_t w = std::stoul(argv[2]), h = std::stoul(argv[3]);
    const int frames = std::stoi(argv[4]);
    std::ifstream in(argv[1]);
    const auto value = propertyValueFromJson(nlohmann::json::parse(in));
    const auto field = std::get<std::shared_ptr<OntoMath::VectorField>>(value);
    OffscreenTarget target;
    target.start();
    std::vector<uint8_t> pixels(size_t(w) * h * 4);
    std::ofstream out(argv[5], std::ios::binary);
    const auto draw = [&](double t) {
        std::string reason;
        target.applyBeginFrame(w, h, glm::vec4(1, 0, 1, 1));
        const bool ok = target.drawScreenForm(field->astDefinition, nullptr, w, h, &t, reason);
        target.endFrame();
        require(ok, "Screen refused: " + reason);
    };
    using Clock = std::chrono::steady_clock;
    const auto since = [](Clock::time_point a) { return std::chrono::duration<double, std::milli>(Clock::now() - a).count(); };
    auto start = Clock::now();
    draw(std::stod(argv[6]));
    target.readPixels(pixels.data(), w, h);
    std::cout << "first frame, shader compiled: " << since(start) << " ms\n";
    for (int i = 6; i < argc; ++i) {
        draw(std::stod(argv[i]));
        require(target.readPixels(pixels.data(), w, h), "readback");
        out.write(reinterpret_cast<const char*>(pixels.data()), std::streamsize(pixels.size()));
    }
    start = Clock::now();
    target.readPixels(pixels.data(), w, h);
    const double readback = since(start);
    start = Clock::now();
    for (int i = 0; i < frames; ++i) draw(std::stod(argv[6]) + i * 0.016);
    target.readPixels(pixels.data(), w, h);               // waits for the last frame
    if (frames) std::cout << "a frame at " << w << "x" << h << ": " << (since(start) - readback) / frames << " ms\n";
} catch (const std::exception& e) { std::cerr << "FAILED " << e.what() << std::endl; return 1; }
