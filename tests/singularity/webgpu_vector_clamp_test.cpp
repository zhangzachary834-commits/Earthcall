// A Vector clamped between Scalar limits draws, and draws what OntoMath says.
//
// OntoMath's Clamp takes (Vector, Scalar, Scalar); WGSL's clamp takes three
// arguments of one type. The limits used to be passed straight through, so the
// driver refused the module and that refusal aborted Earthcall (2026-12-24).
//
// Judged as text (only the mismatched limits are splatted; every other Clamp
// keeps its old spelling) and as pixels against the CPU's own evaluation.
#include "support/webgpu_offscreen_frame.hpp"

#include "ConstructedBeing/Material/MaterialManager.hpp"
#include "ConstructedBeing/Singular/Lexeme/Lexeme.hpp"
#include "ConstructedBeing/Singular/Object/Geometry/Sdf.hpp"
#include "ConstructedBeing/Singular/Object/Object.hpp"
#include "Singularity/OntoMath/Field.hpp"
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
Node bind(const char* path) {
    auto n = std::make_unique<MathNode>();
    n->op = Op::Bind; n->propertyPath = path;
    return n;
}
template <class... Kids> Node node(Op op, Kids... kids) {
    auto n = std::make_unique<MathNode>();
    n->op = op; (n->children.push_back(std::move(kids)), ...);
    return n;
}
Node let(const char* name, Node value, Node body) {
    auto n = node(Op::Let, std::move(value), std::move(body));
    n->variableName = name;
    return n;
}
Node axis(const char* which, Node vector) {
    auto n = node(Op::Component, std::move(vector));
    n->stringArg = which;
    return n;
}
Node triple(double x, double y, double z) { return node(Op::VectorConstruct, number(x), number(y), number(z)); }
// Runs below 0 and above 1 across the picture, so both limits really hold.
Node ramp() {
    return node(Op::Add, triple(-.25, 1.2, .5),
        node(Op::VectorConstruct, node(Op::Scale, named("u"), number(1.5)),
             node(Op::Scale, named("v"), number(-1.4)), node(Op::Sub, named("u"), named("v"))));
}
Piecewise whole(Node value) { return Piecewise::continuous(std::shared_ptr<MathNode>(std::move(value))); }
size_t count(const std::string& text, const std::string& word) {
    size_t n = 0;
    for (size_t at = text.find(word); at != std::string::npos; at = text.find(word, at + 1)) ++n;
    return n;
}
// The text with every parameter read written "#": which slot a number lands in
// follows the C++ compiler's evaluation order, and is not what is judged here.
std::string spelled(std::string text) {
    for (size_t at = text.find("P.v["); at != std::string::npos; at = text.find("P.v[", at + 1)) {
        size_t end = at + 4;
        for (int depth = 1; depth && end < text.size(); ++end) depth += text[end] == '[' ? 1 : text[end] == ']' ? -1 : 0;
        text.replace(at, end - at, "#");
    }
    return text;
}
} // namespace

int main() {
    std::setvbuf(stdout, nullptr, _IONBF, 0); // a driver abort must not swallow the lines above it

    // ---- text ---------------------------------------------------------------
    const auto screen = [](Node color) { return sdfwgsl::compileScreenForm(whole(std::move(color))); };
    auto text = screen(node(Op::Clamp, named("p"), number(.2), number(.8)));
    check(text.ok && count(spelled(text.wgsl), "clamp(((p)), vec3<f32>((#)), vec3<f32>((#)))") == 1,
          "scalar limits on a vector are splatted");
    text = screen(node(Op::Clamp, named("p"), triple(0, 0, 0), number(1)));
    check(text.ok && count(spelled(text.wgsl), "clamp(((p)), (vec3<f32>((#), (#), (#))), vec3<f32>((#)))") == 1,
          "only the scalar one of two limits is splatted");
    text = screen(node(Op::Clamp, named("p"), triple(0, 0, 0), triple(1, 1, 1)));
    check(text.ok && count(spelled(text.wgsl), "clamp(((p)), (vec3<f32>((#), (#), (#))), (vec3<f32>((#), (#), (#))))") == 1,
          "an all-vector Clamp keeps its text");
    text = screen(node(Op::VectorConstruct, node(Op::Clamp, named("u"), number(.2), number(.8)), number(0), number(0)));
    check(text.ok && count(spelled(text.wgsl), "clamp(((screenPoint.x / screen.size.x)), ((#)), ((#)))") == 1,
          "an all-scalar Clamp keeps its text");

    // Names and bindings that carry vectors into a Material response.
    const sdfwgsl::BindingValues bindings{{"@a.tint", PropertyValue(glm::vec3(.2f, .5f, 1.4f))}};
    const auto response = [&](Node value) {
        const Piecewise form = whole(std::move(value));
        return sdfwgsl::compileSurfaceResponseModule(&form, nullptr, &bindings);
    };
    for (const char* name : {"n", "surfaceColor", "incidentRadiance"}) {
        const auto module = response(node(Op::Clamp, named(name), number(0), number(1)));
        check(module.ok && count(spelled(module.wgsl), ", vec3<f32>((#))") == 2, std::string(name) + " is clamped as a vector");
    }
    auto bound = response(node(Op::Clamp, bind("@a.tint"), number(0), number(1)));
    check(bound.ok && count(spelled(bound.wgsl), ", vec3<f32>((#))") == 2, "a vector Bind is clamped as a vector");

    // ---- pixels ---------------------------------------------------------------
    TestSupport::OffscreenFrame frame;
    if (!frame.init(W, H)) { std::printf("FAIL: no WebGPU device\n"); return 1; }
    WebGpuRenderer& renderer = frame.renderer;

    // Production road: a being bears the field, the Screen channel names it.
    Singularity::Screen::ScreenChannel channel;
    Singularity::Language::Lexeme bearer("clamp picture", "lexeme.clamp-picture");
    Universe::instance().setProvider([&](std::vector<Singular*>& beings) { beings = {&channel, &bearer}; });
    channel.setDynamicProperty("output.colorPath", std::string("@lexeme.clamp-picture.color"));
    const auto judge = [&](const std::string& what, Node color) {
        const Piecewise form = whole(std::move(color));
        auto field = std::make_shared<OntoMath::VectorField>();
        field->mode = OntoMath::VectorField::EvaluationMode::AST;
        field->astDefinition = form;
        bearer.setDynamicProperty("color", field);
        frame.begin({0, 1, 0, 1});
        const bool drawn = channel.manifestOutput(renderer, W, H);
        const auto pixels = frame.end();
        int worst = 0, judged = 0;
        for (uint32_t y = 0; y < H; ++y) for (uint32_t x = 0; x < W; ++x) {
            const glm::vec3 at(x + .5f, y + .5f, 0);
            const auto value = form.pieces[0].mathNode->evaluate({
                {"p", PropertyValue(at)}, {"x", PropertyValue(double(at.x))}, {"y", PropertyValue(double(at.y))},
                {"z", PropertyValue(0.0)}, {"u", PropertyValue(double(at.x) / W)}, {"v", PropertyValue(double(at.y) / H)},
                {"width", PropertyValue(double(W))}, {"height", PropertyValue(double(H))}}, nullptr);
            if (!value || !std::holds_alternative<glm::vec3>(*value)) continue;
            const glm::vec3 rgb = std::get<glm::vec3>(*value);
            for (int c = 0; c < 3; ++c)
                worst = std::max(worst, std::abs(pixels[size_t(y) * W + x][c] -
                    int(std::lround(std::clamp(rgb[c], 0.f, 1.f) * 255.f))));
            ++judged;
        }
        std::printf("    worst channel error %d over %d pixels\n", worst, judged);
        check(drawn && worst <= 1 && judged == int(W * H), what + " matches the CPU's mathematics");
    };
    // The limits sit inside 0..1: the framebuffer's own clamp cannot hide a wrong one.
    judge("Clamp(Vector, Scalar, Scalar)", node(Op::Clamp, ramp(), number(.2), number(.7)));
    judge("Clamp(Vector, Vector, Scalar)", node(Op::Clamp, ramp(), triple(.1, .3, .4), number(.7)));
    judge("Clamp(Vector, Scalar, Vector)", node(Op::Clamp, ramp(), number(.2), triple(.5, .7, .9)));
    judge("Clamp(Vector, Vector, Vector)", node(Op::Clamp, ramp(), triple(.1, .3, .4), triple(.5, .7, .9)));
    judge("Clamp of scalars", node(Op::VectorConstruct,
        node(Op::Clamp, axis("x", ramp()), number(.2), number(.7)), number(.5), number(.25)));
    judge("a varying scalar limit", node(Op::Clamp, ramp(), node(Op::Scale, named("v"), number(.4)), number(.7)));
    judge("a vector named by Let", let("c", ramp(), node(Op::Clamp, named("c"), number(.2), number(.7))));
    judge("a scalar Let shadowing a vector Let", let("c", ramp(), node(Op::Add,
        node(Op::Clamp, named("c"), number(.2), number(.7)),
        let("c", named("u"), node(Op::VectorConstruct,
            node(Op::Clamp, named("c"), number(.1), number(.3)), number(0), number(0))))));
    Universe::instance().setProvider({});

    // ---- the analytic gradient ------------------------------------------------
    // A rounded box, |p - clamp(p, -a, a)| - r, authored with one vector Clamp and
    // again with one scalar Clamp per axis. Same mathematics: same lit pixels.
    const glm::vec3 eye(.9f, .8f, 2);
    renderer.setCamera(glm::lookAt(eye, glm::vec3(0), glm::vec3(0, 1, 0)),
                       glm::perspectiveZO(glm::radians(45.f), float(W) / H, .1f, 100.f), eye);
    renderer.setLightingEnabled(true);
    renderer.setModel(glm::mat4(1));
    const auto rounded = [&](Node core) {
        geom::SdfNode shape;
        shape.op = geom::SdfOp::Leaf;
        shape.prim = geom::SdfPrim::Expr;
        shape.mathNode = std::shared_ptr<MathNode>(node(Op::Sub,
            node(Op::Length, node(Op::Sub, named("p"), std::move(core))), number(.2)));
        const auto program = sdfwgsl::compile(shape);
        check(program.ok && count(program.wgsl, "clpg") > 0, "the shape has an analytic gradient " + program.error);
        Object object;
        object.setFieldShape(shape, glm::vec3(.6f));
        frame.begin({0, 0, 0, 1});
        object.drawObject();
        return frame.end();
    };
    const auto one = [](const char* which, double lo, double hi) {
        return node(Op::Clamp, axis(which, named("p")), number(lo), number(hi));
    };
    const auto same = [&](const std::string& what, Node vector, Node scalars) {
        const auto a = rounded(std::move(vector)), b = rounded(std::move(scalars));
        int worst = 0, lit = 0;
        for (size_t i = 0; i < a.size(); ++i) {
            lit += b[i][0] + b[i][1] + b[i][2] > 0;
            for (int c = 0; c < 3; ++c) worst = std::max(worst, std::abs(a[i][c] - b[i][c]));
        }
        auto tones = b;
        std::sort(tones.begin(), tones.end());
        const int colours = int(std::unique(tones.begin(), tones.end()) - tones.begin());
        std::printf("    worst channel error %d, %d lit pixels, %d colours\n", worst, lit, colours);
        check(worst <= 1 && lit > 500 && colours > 10, what);
    };
    same("a vector Clamp with scalar limits shades like its three scalar Clamps",
         node(Op::Clamp, named("p"), number(-.3), number(.3)),
         node(Op::VectorConstruct, one("x", -.3, .3), one("y", -.3, .3), one("z", -.3, .3)));
    same("a vector Clamp with vector limits shades like its three scalar Clamps",
         node(Op::Clamp, named("p"), triple(-.3, -.1, -.2), triple(.3, .2, .1)),
         node(Op::VectorConstruct, one("x", -.3, .3), one("y", -.1, .2), one("z", -.2, .1)));

    frame.shutdown();
    std::printf("vector clamp: %d failures\n", failures);
    return failures ? 1 : 0;
}
