// Authored Noise reaches every program that can carry it.
//
// OntoMath lowers Noise to a call to `cnoise3`. A shader builder that emits the
// call but not the definition produces a module the driver refuses, and that
// refusal aborts Earthcall. Until 2026-11-06 the definition sat in the prelude
// every builder shares; when it moved out to slim plain SDFs, only two builders
// were told. A Screen picture, a mesh Material response, a region selector and
// an environment response could each end the app.
//
// Each case is judged twice: the program defines what it calls, and the pixels
// it draws agree with OntoMath's own CPU evaluation of the same expression.
#include "support/webgpu_offscreen_frame.hpp"

#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Lexeme/Lexeme.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/OntoMath/Field.hpp"
#include "Singularity/Screen/RadianceSource.hpp"
#include "Singularity/Screen/ScreenChannel.hpp"
#include "Singularity/Screen/WebGPU/SdfWgsl.hpp"
#include "ZonesOfEarth/AuthorsOfLaw/Universe.hpp"

#include <glm/ext/matrix_clip_space.hpp>
#include <glm/ext/matrix_transform.hpp>
#include <cmath>
#include <string>

extern MaterialManager materials;

namespace {
using OntoMath::MathNode;
using OntoMath::Piecewise;
using OntoMath::ScalarForm;
using Op = MathNode::Op;
using Node = std::unique_ptr<MathNode>;
constexpr uint32_t W = 96, H = 72;
int failures = 0;

void check(bool ok, const std::string& what) {
    std::printf("%s: %s\n", ok ? "ok" : "FAIL", what.c_str());
    if (!ok) ++failures;
}
Node number(double v) {
    auto n = std::make_unique<MathNode>();
    n->op = Op::ScalarLeaf; n->scalarForm = ScalarForm::constant(v);
    return n;
}
Node named(const char* name) {
    auto n = std::make_unique<MathNode>();
    n->op = Op::ValueLeaf; n->variableName = name;
    return n;
}
template <class... Kids> Node node(Op op, Kids... kids) {
    auto n = std::make_unique<MathNode>();
    n->op = op; (n->children.push_back(std::move(kids)), ...);
    return n;
}
// Where a picture samples the noise: noise(p * scale + offset).
//
// Both places stay among the lattice corners x, y 0..3 and z 4..5, on purpose.
// Nineteen of Perlin's 289 corner gradients hang on an exact tie that the last
// bit of a seventh decides. glm::perlin multiplies by a rounded 1/7 and the
// shader is written x / 7, so a driver that divides as written flips those
// corners and disagrees with the CPU in about two lattice cells of five (seen on
// Linux lavapipe; see Garden_Radiance.md, the third renderer finding). These
// corners hold no such tie, so what is judged here is whether authored noise
// reaches the pixel, on any driver.
struct Place { double scale; glm::dvec3 offset; };
const Place kScreen{.03, {0, 0, 4.5}}, kCube{3, {1.5, 1.5, 3}};
Node noise(const Place& at) {
    return node(Op::Noise, node(Op::Add, node(Op::Scale, named("p"), number(at.scale)),
        node(Op::VectorConstruct, number(at.offset.x), number(at.offset.y), number(at.offset.z))));
}
// middle + reach * noise: stays inside the displayable range.
Node cloud(double middle, double reach, const Place& at) {
    return node(Op::Add, number(middle), node(Op::Scale, number(reach), noise(at)));
}
Piecewise whole(Node value) { return Piecewise::continuous(std::shared_ptr<MathNode>(std::move(value))); }
Piecewise cloudy(const Place& at) {
    return whole(node(Op::VectorConstruct, cloud(.5, .3, at), cloud(.4, -.3, at), number(.25)));
}
// Red where the noise is <= 0, blue elsewhere: only the REGION is noisy.
Piecewise regions(const Place& at) {
    Piecewise form = whole(node(Op::VectorConstruct, number(1), number(0), number(0)));
    form.pieces[0].whereLEZero = std::shared_ptr<MathNode>(noise(at));
    form.pieces.push_back(whole(node(Op::VectorConstruct, number(0), number(0), number(1))).pieces[0]);
    return form;
}
Piecewise plain() { return whole(node(Op::VectorConstruct, number(.2), number(.4), number(.6))); }

size_t count(const std::string& text, const char* word) {
    size_t n = 0;
    for (size_t at = text.find(word); at != std::string::npos; at = text.find(word, at + 1)) ++n;
    return n;
}
void defines(const std::string& what, const std::string& wgsl) {
    const size_t definitions = count(wgsl, "fn cnoise3(");
    check(count(wgsl, "cnoise3(") > definitions && definitions == 1, what + " defines the noise it calls, once");
}
std::shared_ptr<OntoMath::VectorField> colorField(Piecewise form) {
    auto f = std::make_shared<OntoMath::VectorField>();
    f->mode = OntoMath::VectorField::EvaluationMode::AST;
    f->astDefinition = std::move(form);
    return f;
}
// The largest channel error against the CPU's evaluation of the same form.
// `at` maps a pixel to the authored point and says whether to judge it; an
// `edge` names the noise whose zero divides two regions.
template <class At>
std::pair<int, int> compare(const std::vector<TestSupport::OffscreenFrame::Pixel>& pixels,
                            const Piecewise& form, const Place* edge, At at) {
    int worst = 0, judged = 0;
    for (uint32_t y = 0; y < H; ++y) for (uint32_t x = 0; x < W; ++x) {
        glm::vec3 p;
        if (!at(x, y, p)) continue;
        const std::map<std::string, PropertyValue> vars{
            {"p", p}, {"x", double(p.x)}, {"y", double(p.y)}, {"z", double(p.z)}};
        if (edge) {
            // A region's edge is one float wide; its two sides may round apart.
            const auto value = noise(*edge)->evaluate(vars);
            if (!value || std::abs(std::get<double>(*value)) < 2e-3) continue;
        }
        const auto value = form.evaluate(vars);
        if (!value || !std::holds_alternative<glm::vec3>(*value)) return {999, judged};
        const glm::vec3 rgb = std::get<glm::vec3>(*value);
        for (int c = 0; c < 3; ++c)
            worst = std::max(worst, std::abs(pixels[size_t(y) * W + x][c] -
                int(std::lround(std::clamp(rgb[c], 0.f, 1.f) * 255.f))));
        ++judged;
    }
    return {worst, judged};
}
int distinct(const std::vector<TestSupport::OffscreenFrame::Pixel>& pixels) {
    auto sorted = pixels;
    std::sort(sorted.begin(), sorted.end());
    return int(std::unique(sorted.begin(), sorted.end()) - sorted.begin());
}
} // namespace

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0); // a driver abort must not swallow the lines above it

    // ---- every builder, by text ------------------------------------------
    const Piecewise color = cloudy(kScreen), region = regions(kScreen), quiet = plain();
    const Piecewise veil = whole(cloud(.5, .3, kScreen));
    const auto sphere = geom::SdfNode::leaf(geom::SdfPrim::Sphere, glm::vec3(1.0f));
    defines("a Screen colour", sdfwgsl::compileScreenForm(color).wgsl);
    defines("a Screen opacity", sdfwgsl::compileScreenForm(quiet, &veil).wgsl);
    defines("a Screen region", sdfwgsl::compileScreenForm(region).wgsl);
    defines("a mesh response", sdfwgsl::compileSurfaceResponseModule(&color, nullptr, nullptr).wgsl);
    defines("a mesh response region", sdfwgsl::compileSurfaceResponseModule(&region, nullptr, nullptr).wgsl);
    defines("a mesh environment response", sdfwgsl::compileSurfaceResponseModule(nullptr, &color, nullptr).wgsl);
    defines("an SDF colour", sdfwgsl::compile(sphere, nullptr, &color).wgsl);
    defines("an SDF colour region", sdfwgsl::compile(sphere, nullptr, &region).wgsl);
    defines("an SDF environment response", sdfwgsl::compile(sphere, nullptr, nullptr, nullptr, nullptr, nullptr,
        nullptr, nullptr, sdfwgsl::DensityInputKind::None, nullptr, nullptr, nullptr, nullptr, nullptr,
        nullptr, nullptr, &color).wgsl);
    check(count(sdfwgsl::compileScreenForm(quiet).wgsl, "cnoise3") == 0 &&
          count(sdfwgsl::compileSurfaceResponseModule(&quiet, nullptr, nullptr).wgsl, "cnoise3") == 0 &&
          count(sdfwgsl::compile(sphere, nullptr, &quiet).wgsl, "cnoise3") == 0,
          "an expression without noise still carries none of it");

    // ---- the same expressions, as pixels -----------------------------------
    TestSupport::OffscreenFrame frame;
    if (!frame.init(W, H)) { std::printf("FAIL: no WebGPU device\n"); return 1; }
    WebGpuRenderer& renderer = frame.renderer;

    // Production road: a being bears the field, the Screen channel names it.
    Singularity::Screen::ScreenChannel channel;
    Singularity::Language::Lexeme bearer("noise picture", "lexeme.noise-picture");
    Universe::instance().setProvider([&](std::vector<Singular*>& beings) { beings = {&channel, &bearer}; });
    channel.setDynamicProperty("output.colorPath", std::string("@lexeme.noise-picture.color"));
    const auto screenPoint = [](uint32_t x, uint32_t y, glm::vec3& p) { p = {x + .5f, y + .5f, 0}; return true; };
    const auto picture = [&](const Piecewise& form) {
        bearer.setDynamicProperty("color", colorField(form));
        frame.begin({0, 1, 0, 1});
        check(channel.manifestOutput(renderer, W, H), "the Screen channel draws the picture");
        return frame.end();
    };
    auto pixels = picture(color);
    auto [worst, judged] = compare(pixels, color, nullptr, screenPoint);
    std::printf("    screen colour: worst channel error %d over %d pixels, %d colours\n", worst, judged, distinct(pixels));
    check(worst <= 1 && judged == int(W * H) && distinct(pixels) > 50, "a noisy Screen picture matches the CPU's mathematics");
    pixels = picture(region);
    std::tie(worst, judged) = compare(pixels, region, &kScreen, screenPoint);
    std::printf("    screen region: worst channel error %d over %d pixels, %d colours\n", worst, judged, distinct(pixels));
    check(worst == 0 && judged > int(W * H) * 9 / 10 && distinct(pixels) == 2, "a noisy Screen region matches the CPU's mathematics");
    Universe::instance().setProvider({});

    // An ordinary cube (a mesh) and a round Field, through Object::drawObject.
    const glm::vec3 eye(0, 0, 2);
    const float halfFov = glm::radians(45.f) * .5f;
    renderer.setCamera(glm::lookAt(eye, glm::vec3(0), glm::vec3(0, 1, 0)),
                       glm::perspectiveZO(2 * halfFov, float(W) / H, .1f, 100.f), eye);
    renderer.setLightingEnabled(true);
    renderer.setModel(glm::mat4(1));
    // Where the pixel's ray meets the cube's near face, z = +0.5.
    const auto cubePoint = [&](uint32_t x, uint32_t y, glm::vec3& p) {
        const float reach = 1.5f * std::tan(halfFov);
        p = {((x + .5f) / W * 2 - 1) * reach * W / H, (1 - (y + .5f) / H * 2) * reach, .5f};
        return std::abs(p.x) < .47f && std::abs(p.y) < .47f;
    };
    auto material = materials.create("webgpu_authored_noise");
    material->baseColor = glm::vec3(1);
    Object cube;
    cube.setMaterialId("material.webgpu_authored_noise");
    const auto surface = [&](Object& object, const Piecewise& direct, const Piecewise& environment) {
        material->responseExpr = std::make_shared<Piecewise>(direct);
        material->environmentResponseExpr = std::make_shared<Piecewise>(environment);
        material->bumpResponseRevision();
        material->bumpEnvironmentResponseRevision();
        frame.begin({0, 0, 0, 1});
        object.drawObject();
        return frame.end();
    };
    const Piecewise dark = whole(node(Op::VectorConstruct, number(0), number(0), number(0)));
    const Piecewise grain = cloudy(kCube), patches = regions(kCube);
    pixels = surface(cube, grain, dark);
    std::tie(worst, judged) = compare(pixels, grain, nullptr, cubePoint);
    std::printf("    mesh response: worst channel error %d over %d pixels, %d colours\n", worst, judged, distinct(pixels));
    check(worst <= 2 && judged > 1000 && distinct(pixels) > 50, "a noisy mesh response matches the CPU's mathematics");
    pixels = surface(cube, dark, grain);
    std::tie(worst, judged) = compare(pixels, grain, nullptr, cubePoint);
    std::printf("    mesh environment: worst channel error %d over %d pixels\n", worst, judged);
    check(worst <= 2 && judged > 1000, "a noisy mesh environment response matches the CPU's mathematics");
    pixels = surface(cube, patches, dark);
    std::tie(worst, judged) = compare(pixels, patches, &kCube, cubePoint);
    std::printf("    mesh region: worst channel error %d over %d pixels, %d colours\n", worst, judged, distinct(pixels));
    check(worst == 0 && judged > 1000, "a noisy mesh region matches the CPU's mathematics");

    // A light whose colour is noise, falling on the same cube. The light sits at the
    // origin, so its own coordinates are the cube's and the CPU answer is the grain.
    Rendering::RadianceSourceBinding cloudyLight;
    cloudyLight.producerId = "test.cloudy-light";
    cloudyLight.position = glm::vec3(0);
    cloudyLight.coefficients = glm::vec4(1, 0, 1, 0);
    cloudyLight.chromaExpr = &grain;
    cloudyLight.chromaRevision = 1;
    renderer.setRadianceSources({cloudyLight}, 1);
    const Piecewise mirror = whole(named(OntoMath::kIncidentRadianceVar));
    pixels = surface(cube, mirror, dark);
    std::tie(worst, judged) = compare(pixels, grain, nullptr, cubePoint);
    std::printf("    mesh under a noisy light: worst channel error %d over %d pixels, %d colours\n", worst, judged, distinct(pixels));
    check(worst <= 2 && judged > 1000 && distinct(pixels) > 50, "a noisy light on a mesh matches the CPU's mathematics");
    // The Material and the light both call noise; the shader may define it only once.
    pixels = surface(cube, mirror, grain);
    check(distinct(pixels) > 50, "a noisy Material under a noisy light draws");
    renderer.setRadianceSources({}, 0);

    Object ball;
    ball.setFieldShape(geom::SdfNode::leaf(geom::SdfPrim::Sphere, glm::vec3(.55f)), glm::vec3(1));
    ball.setMaterialId("material.webgpu_authored_noise");
    pixels = surface(ball, dark, grain);
    std::printf("    Field environment: %d colours\n", distinct(pixels));
    check(distinct(pixels) > 50, "a Field with only a noisy environment response draws");
    pixels = surface(ball, patches, dark);
    check(distinct(pixels) >= 3, "a Field with only a noisy region draws both of its regions");

    frame.shutdown();
    std::printf("authored noise: %d failures\n", failures);
    return failures ? 1 : 0;
}
